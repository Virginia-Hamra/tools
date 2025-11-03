import re
import subprocess
import concurrent.futures

# Define the GitHub organization and pattern
GITHUB_ORG = "Genesis-Empresarial-Demo"
PATTERN = re.compile(r"^Interface\.")

def fetch_repositories(org):
    """Fetch all repositories in the organization."""
    try:
        result = subprocess.run(
            ["gh", "repo", "list", org, "--limit", "9999", "--json", "name", "-q", ".[].name"],
            check=True,
            text=True,
            capture_output=True,
        )
        return result.stdout.splitlines()
    except subprocess.CalledProcessError as e:
        print(f"Error fetching repositories: {e}")
        return []

def delete_repository(repo_name):
    """Delete a repository using the GitHub CLI."""
    try:
        result = subprocess.run(
            ["gh", "repo", "delete", f"{GITHUB_ORG}/{repo_name}", "--yes"],
            check=True,
            text=True,
            capture_output=True,
        )
        print(f"Successfully deleted repository: {repo_name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Failed to delete repository: {repo_name}. Error: {e}")
        return False

def main():
    # Fetch the list of repositories
    repos = fetch_repositories(GITHUB_ORG)
    if not repos:
        print("No repositories found or failed to fetch repositories.")
        return

    # Filter repositories matching the pattern
    matching_repos = [repo for repo in repos if PATTERN.match(repo)]
    print(f"Found {len(matching_repos)} repositories matching the pattern.")

    # Delete repositories in parallel
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = {executor.submit(delete_repository, repo): repo for repo in matching_repos}
        for future in concurrent.futures.as_completed(futures):
            repo = futures[future]
            try:
                future.result()
            except Exception as e:
                print(f"Error processing repository {repo}: {e}")

if __name__ == "__main__":
    main()
