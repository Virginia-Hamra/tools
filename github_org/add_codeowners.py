# Use this script to add a CODEOWNERS file with specific content and .github folder to all repositories in an organization that start with a specific prefix.
import os
from github import Github
import concurrent.futures
from tqdm import tqdm
import time

PROGRESS_FILE = 'processed_repos.txt'  # File to track processed repositories

def load_processed_repos():
    """Load previously processed repos from the progress file."""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, 'r') as f:
            return set(line.strip() for line in f)
    return set()

def save_processed_repo(repo_name):
    """Save a processed repository name to the progress file."""
    with open(PROGRESS_FILE, 'a') as f:
        f.write(repo_name + '\n')

def create_github_folder_and_codeowners(repo):
    try:
        # Create .github directory and add CODEOWNERS file
        repo.create_file(
            path=".github/CODEOWNERS",
            message="Add CODEOWNERS file",
            content="* @Genesis-Empresarial-Demo/Interface-Reviewers"
        )
        print(f"Added CODEOWNERS to {repo.full_name}")
        save_processed_repo(repo.name)  # Save repo as processed
    except Exception as e:
        print(f"Failed to update {repo.full_name}: {e}")
    return repo.full_name  # Return repo name for progress tracking

def process_repositories(org, repos_to_process):
    # Define a ThreadPoolExecutor with a maximum of 10 threads for parallel processing
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = []
        for repo in repos_to_process:
            futures.append(executor.submit(create_github_folder_and_codeowners, repo))

        # Show progress using tqdm
        for future in tqdm(concurrent.futures.as_completed(futures), total=len(futures), desc="Processing Repos"):
            future.result()  # Ensures exceptions are propagated if any
            time.sleep(1)  # Optional: to avoid hitting API rate limits too fast

if __name__ == "__main__":
    # Replace with your GitHub access token
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
    ORGANIZATION = "Genesis-Empresarial-Demo"
    #ORGANIZATION = "Zotec-Interface-Development"
    g = Github(GITHUB_TOKEN)
    org = g.get_organization(ORGANIZATION)

    # Load already processed repos
    processed_repos = load_processed_repos()

    repos_to_process = []

    # Handle pagination for repositories
    repos = org.get_repos()
    page_number = 0
    while True:
        repos_page = repos.get_page(page_number)
        for repo in repos_page:
            if repo.name.startswith("Interface.") and repo.name not in processed_repos:
                repos_to_process.append(repo)

        # Check if we have more pages
        if len(repos_page) == 0:
            break
        page_number += 1

    print(f"Found {len(repos_to_process)} repositories to process.")

    # Call the function to process repositories in parallel
    process_repositories(org, repos_to_process)

    print("Done!")
