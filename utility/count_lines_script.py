import requests
import os

# Set the base URL for GitHub API
BASE_URL = "https://api.github.com/"
headers = {"Authorization": f"token {os.getenv('GITHUB_TOKEN')}"}

def count_lines(text):
    """Cuenta las líneas de un texto dado."""
    return len(text.splitlines()) if text else 0

def fetch_ci_file(repo_id, filepath):
    """Recupera el contenido de un archivo dentro del repositorio."""
    response = requests.get(f"{BASE_URL}repos/{repo_id}/contents/{filepath}", headers=headers)
    if response.status_code == 200:
        return response.text
    else:
        print(f"Failed to fetch file {filepath} from {repo_id}")  # Debugging output
        return None

def get_repo_files(repo_id):
    """Get all script files from the repository."""
    response = requests.get(f"{BASE_URL}repos/{repo_id}/git/trees/master?recursive=1", headers=headers)
    if response.status_code == 200:
        files = response.json()['tree']
        # Filter for script files (you can adjust this list based on your needs)
        script_files = [file['path'] for file in files if file['path'].endswith(('.py', '.sh', '.js'))]
        return script_files
    else:
        print(f"Failed to fetch file tree for {repo_id}: {response.status_code}")  # Debugging output
        return []

def count_script_lines(script_names, repo_id):
    """Count lines of script files in the repository."""
    total_lines = 0
    for script_name in script_names:
        print(f"Processing file: {script_name}")  # Debugging output
        script_text = fetch_ci_file(repo_id, script_name)
        if script_text:
            lines = count_lines(script_text)
            print(f"Lines in {script_name}: {lines}")  # Debugging output
            total_lines += lines
        else:
            print(f"Failed to fetch content for {script_name}")  # Debugging output
    return total_lines

def count_lines_in_org_repos(org_name):
    """Counts lines in script files across all repositories in a GitHub organization."""
    # Get list of repos in the organization
    repos = requests.get(f"{BASE_URL}orgs/{org_name}/repos", headers=headers).json()

    total_lines = 0
    for repo in repos:
        repo_id = repo['full_name']
        print(f"Processing repository: {repo_id}")

        # Get script files in the repository
        script_files = get_repo_files(repo_id)

        # If script files are found, count the lines
        if script_files:
            total_lines += count_script_lines(script_files, repo_id)
        else:
            print(f"No script files found in {repo_id}")  # Debugging output

    return total_lines

if __name__ == "__main__":
    org_name = "Genesis-Empresarial-Demo"  # Set your organization name
    total_lines = count_lines_in_org_repos(org_name)
    print(f"Total lines of scripts in all repositories in {org_name}: {total_lines}")
