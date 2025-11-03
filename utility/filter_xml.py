import subprocess
import requests
import os

# Step 1: Clone Full Mixed Repo
origin_repo = "https://github.com/Zotec-Interface-Development/InterfaceModels.git"
origin_repo_dir = "InterfaceModels"

# Clone the repository
subprocess.run(["git", "clone", origin_repo], check=True)

# Change to the cloned repository's directory
os.chdir(origin_repo_dir)

# Step 2: Create Target Full XML Repository
REPO_NAME = "InterfaceModelsXML"
GITHUB_ORG = "Zotec-Interface-Development"
GITHUB_TOKEN = "your_github_token_here"

# Create the repository using GitHub API
repo_creation = {
    "name": REPO_NAME,
    "visibility": "internal"
}

headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Content-Type": "application/json"
}

response = requests.post(
    f"https://api.github.com/orgs/{GITHUB_ORG}/repos",
    json=repo_creation,
    headers=headers
)

if response.status_code == 201:
    print(f"Repository '{REPO_NAME}' created successfully.")
else:
    print(f"Failed to create repository: {response.json()}")

# Step 3: Filter to Keep Only XML Files
subprocess.run(["git", "filter-repo", "--path-glob", "*.xml"], check=True)

# Clean up Git history
subprocess.run(["git", "reflog", "expire", "--expire=now", "--all"], check=True)
subprocess.run(["git", "gc", "--prune=now", "--aggressive"], check=True)

# Add Remote and Push Changes
repo_url = f"https://github.com/{GITHUB_ORG}/{REPO_NAME}.git"

subprocess.run(["git", "remote", "add", "origin", repo_url], check=True)
subprocess.run(["git", "push", "--set-upstream", "origin", "main"], check=True)

print("Repository migration complete.")
