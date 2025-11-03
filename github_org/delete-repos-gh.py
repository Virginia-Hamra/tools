import re
import subprocess
import json

# gh auth login
# gh repo list Genesis-Empresarial-Demo --json name -q '.[].name'

# Define your GitHub organization and pattern
GITHUB_ORG = "Genesis-Empresarial-Demo"  # Replace with your organization name
PATTERN = r"^Interface\."  # Pattern to match repos starting with "Interface."

def get_repos():
    """Fetch the list of repositories in the organization using the GitHub CLI."""
    try:
        # Run the GitHub CLI command and capture the output
        result = subprocess.run(
            ["gh", "repo", "list", GITHUB_ORG, "--json", "name", "-q", ".[].name"],
            capture_output=True,
            text=True,
            check=True
        )

        # Split the output into a list of repository names
        repos = result.stdout.strip().split('\n')

        return repos
    except subprocess.CalledProcessError as e:
        print("Error fetching repositories:", e)
        return []

def delete_repo(repo_name):
    """Delete a repository using GitHub CLI."""
    try:
        # Confirm deletion with the `--yes` flag
        subprocess.run(
            ["gh", "repo", "delete", f"{GITHUB_ORG}/{repo_name}", "--yes"],
            check=True
        )
        print(f"Successfully deleted repository: {repo_name}")
    except subprocess.CalledProcessError as e:
        print(f"Failed to delete repository: {repo_name}. Error: {e}")

def main():
    # Fetch the list of repositories
    repos = get_repos()

    # Loop through each repository and check if it matches the pattern
    for repo in repos:
        if re.match(PATTERN, repo):  # Check if the repository matches the pattern
            print(f"Preparing to delete repository: {repo}")
            delete_repo(repo)  # Delete the matching repository

if __name__ == "__main__":
    main()
