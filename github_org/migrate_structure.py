import os
import shutil
import re
import subprocess
import requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import logging
from dotenv import load_dotenv
from threading import Lock

file_lock = Lock()

# Specify the path to the .env file
load_dotenv(Path("C:\\Users\\Virginia\\Documents\\zotec-migration\\.env"))

# Constants for the working environment
WORKING_DIR = r"C:\Users\Virginia\Documents\zotec-migration\xml-migration"
GITHUB_ORG = "Genesis-Empresarial-Demo"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
ORIGINAL_REPO = "https://github.com/Genesis-Empresarial-Demo/InterfaceXMLFiltering.git"

# Ensure the working directory exists
Path(WORKING_DIR).mkdir(exist_ok=True)
print(f"Working directory created or already exists: {WORKING_DIR}")

# Set up logging
logging.basicConfig(
    filename=os.path.join(WORKING_DIR, "progress.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Clone the original repository
clone_dir = os.path.join(WORKING_DIR, "filter-repo")
if not os.path.isdir(clone_dir):
    subprocess.run(["git", "clone", ORIGINAL_REPO, clone_dir])
else:
    print(f"Original repository already cloned at {clone_dir}")

# List all XML files at root level in repository (NON-RECURSIVE we don't need the subdirectories)
xml_files = [str(path) for path in Path(clone_dir).glob("*.xml")]

# Initialize a dictionary to group files by base name
grouped_files = {}

# Group files
for file_path in xml_files:
    file_name = os.path.basename(file_path)

    # Check for non-standard characters in filename
    if not re.match(r"^[A-Za-z0-9._-]+$", file_name):
        print(f"Warning: Non-standard characters detected in {file_name}")

    # Extract base name (alphanumeric only) and remove "Hybrid" suffix if present
    base_name_match = re.match(r"^[A-Za-z0-9]+", file_name)
    base_name = base_name_match.group(0) if base_name_match else "UnknownBaseName"
    repo_base_name = re.sub(r"Hybrid$", "", base_name, flags=re.IGNORECASE)

    # Initialize entries in grouped_files if not already present
    if repo_base_name not in grouped_files:
        grouped_files[repo_base_name] = {'HybridFiles': [], 'OtherFiles': []}

    # Categorize the file
    if re.search(r"(?i)hybrid", file_name):
        grouped_files[repo_base_name]['HybridFiles'].append(file_path)
    else:
        grouped_files[repo_base_name]['OtherFiles'].append(file_path)


def process_group(base_name):
    repo_dir = os.path.join(WORKING_DIR, base_name)
    paths_to_keep = grouped_files[base_name]['HybridFiles'] + grouped_files[base_name]['OtherFiles']

    # Create a paths.txt file specific to the current base_name group
    paths_file = os.path.join(WORKING_DIR, f"{base_name}_paths.txt")

    # Skip if already processed
    if base_name in processed_groups:
        print(f"Skipping {base_name}, already processed.")
        return

    try:
        # Convert paths to be relative to clone_dir
        relative_paths_to_keep = [os.path.relpath(path, clone_dir) for path in paths_to_keep]

        # Write relative paths to file for use git filter-repo command properly (paths must be relative to the repo)
        with open(paths_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(relative_paths_to_keep))

        # Clone and filter the repository
        subprocess.run(["git", "clone", clone_dir, repo_dir])
        subprocess.run(["git", "filter-repo", "--paths-from-file", paths_file, "--force"], cwd=repo_dir)

        # Move XML files to the repository
        for xml_file in paths_to_keep:
            shutil.move(xml_file, os.path.join(repo_dir, os.path.basename(xml_file)))

        # Create GitHub repo if it doesn’t already exist
        repo_name = f"Interface.{base_name}"
        repo_url = f"https://github.com/{GITHUB_ORG}/{repo_name}.git"
        repo_creation = {
            "name": repo_name,
            "visibility": "internal"
        }

        response = requests.post(
            f"https://api.github.com/orgs/{GITHUB_ORG}/repos",
            headers={"Authorization": f"token {GITHUB_TOKEN}"},
            json=repo_creation
        )

        if response.status_code == 201:
            print(f"Repository {repo_name} created successfully.")
        elif response.status_code == 422:  # Repository already exists
            print(f"Repository {repo_name} already exists, overwriting content.")

            # Fetch and reset the existing repository
            subprocess.run(["git", "init"], cwd=repo_dir)
            subprocess.run(["git", "remote", "add", "origin", repo_url], cwd=repo_dir)
            subprocess.run(["git", "fetch", "origin"], cwd=repo_dir)
            subprocess.run(["git", "reset", "--hard", "origin/main"], cwd=repo_dir)
        else:
            print(f"Failed to create repository {repo_name}. Error: {response.json()}")
            return

        # Initialize git, commit, and push to GitHub
        subprocess.run(["git", "init"], cwd=repo_dir)
        subprocess.run(["git", "checkout", "-b", "main"], cwd=repo_dir)
        with open(os.path.join(repo_dir, ".gitignore"), "w") as f:
            f.write("*.log\n")
        with open(os.path.join(repo_dir, "README.md"), "w") as f:
            f.write(f"# Repository for {base_name} and associated files")
        subprocess.run(["git", "add", "."], cwd=repo_dir)
        subprocess.run(["git", "commit", "-m", f"Initial migration of {base_name} and associated files"], cwd=repo_dir)
        subprocess.run(["git", "remote", "add", "origin", repo_url], cwd=repo_dir)

        # Force push changes to the remote repository
        push_result = subprocess.run(["git", "push", "--force", "-u", "origin", "main"], cwd=repo_dir)
        if push_result.returncode == 0:
            print(f"Completed processing and pushed for {base_name}.")
        else:
            print(f"Failed to push for {base_name}, check for conflicts or permission issues.")

        # Log successful processing
        logging.info(f"Processed {base_name}")

    except Exception as e:
        logging.error(f"Error processing {base_name}: {e}")
        print(f"Error processing {base_name}: {e}")

    finally:
        # Clean up
        if os.path.exists(paths_file):
            os.remove(paths_file)

# Read previously processed groups
processed_groups = set()
log_path = os.path.join(WORKING_DIR, "progress.log")

if os.path.exists(log_path):
    with open(log_path, "r") as log_file:
        for line in log_file:
            match = re.search(r"Processed (.+)", line)
            if match:
                processed_groups.add(match.group(1))

# Execute all jobs in parallel
with ThreadPoolExecutor(max_workers=6) as executor:
    futures = [executor.submit(process_group, base_name) for base_name in grouped_files.keys() if base_name not in processed_groups]
    for future in futures:
        future.result()  # Block until each job completes
