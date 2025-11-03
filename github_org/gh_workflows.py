import requests
import re
import base64
import csv
import time  # To handle rate limiting

# --- Configuration ---
GITHUB_USER_OR_ORG = "CROSSGH"  # Set this to your GitHub user or organization
GITHUB_TOKEN = "ghp_"

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

# --- Constants ---
REUSABLE_WORKFLOW_PATTERN = re.compile(r'uses:\s*([^/]+/[^/]+/.github/workflows/[^@]+@.+)')
# This regex looks for 'uses:' followed by the owner/repo/.github/workflows/workflow-name@ref

# --- Helper Functions ---

def handle_rate_limit(response):
    """
    Handles GitHub API rate limiting by waiting if the limit is reached.
    Returns True if rate limit was hit and script should retry, False otherwise.
    """
    if response.status_code == 403 and 'X-RateLimit-Remaining' in response.headers and response.headers['X-RateLimit-Remaining'] == '0':
        reset_timestamp = int(response.headers.get('X-RateLimit-Reset', 0))
        wait_time = reset_timestamp - time.time()
        if wait_time > 0:
            print(f"⚠️ GitHub API rate limit reached. Waiting for {int(wait_time)} seconds...")
            time.sleep(wait_time + 5)  # Add a buffer
            return True
    return False

def get_all_repos(user_or_org):
    """
    Fetches all repositories for a given user or organization.
    """
    repos = []
    page = 1
    while True:
        # Use /orgs/ for organizations, /users/ for personal accounts
        url = f"https://api.github.com/orgs/{user_or_org}/repos?per_page=100&page={page}"
        response = requests.get(url, headers=HEADERS)

        if handle_rate_limit(response):
            continue # Retry the same page after waiting

        if response.status_code != 200:
            print(f"❌ Failed to fetch repos (HTTP {response.status_code}): {response.text}")
            break
        try:
            page_data = response.json()
            if not page_data:
                break  # No more repositories
            repos.extend(page_data)
            page += 1
        except requests.exceptions.JSONDecodeError as e:
            print(f"❌ Failed to decode JSON for repos page {page}: {e}")
            break
    return repos

def find_workflow_files_in_repo(repo_name):
    """
    Finds all .yml or .yaml workflow files in the '.github/workflows' directory of a repository.
    Handles default branch and rate limits.
    """
    workflow_files = []
    # Get repository information to find the default branch
    repo_info_url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}"
    repo_info_response = requests.get(repo_info_url, headers=HEADERS)

    default_branch = "main"  # Default if API call fails
    if repo_info_response.status_code == 200:
        try:
            repo_info = repo_info_response.json()
            default_branch = repo_info.get('default_branch', 'main')
        except requests.exceptions.JSONDecodeError as e:
            print(f"❌ Failed to decode JSON for repo info of {repo_name}: {e}")
    else:
        print(f"❌ Error fetching repo info for {repo_name}: HTTP {repo_info_response.status_code}")

    # Get the tree of the default branch to find workflow files
    files_url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}/git/trees/{default_branch}?recursive=1"
    response = requests.get(files_url, headers=HEADERS)

    if response.status_code == 200:
        if handle_rate_limit(response):
            return "RATE_LIMITED"  # Indicate need to retry
        try:
            tree_data = response.json().get('tree', [])
            for item in tree_data:
                # Check for files in .github/workflows ending with .yml or .yaml
                if item['type'] == 'blob' and item['path'].startswith('.github/workflows/') and \
                   (item['path'].endswith('.yml') or item['path'].endswith('.yaml')):
                    workflow_files.append(item)
        except requests.exceptions.JSONDecodeError as e:
            print(f"❌ Failed to decode JSON for repo {repo_name} file tree: {e}")
    else:
        print(f"❌ Error accessing repo {repo_name} tree (branch: {default_branch}): HTTP {response.status_code}")
    return workflow_files

def get_file_content(repo_name, blob_url):
    """
    Fetches the content of a file given its blob URL.
    """
    response = requests.get(blob_url, headers=HEADERS)

    if response.status_code == 200:
        if handle_rate_limit(response):
            return "RATE_LIMITED"
        try:
            blob_data = response.json()
            content_base64 = blob_data.get('content')
            if content_base64:
                return base64.b64decode(content_base64).decode('utf-8')
            else:
                print(f"⚠️ Could not find content for file in {repo_name} from {blob_url}")
                return None
        except requests.exceptions.JSONDecodeError as e:
            print(f"❌ Failed to decode JSON for file content in {repo_name} from {blob_url}: {e}")
            return None
    else:
        print(f"❌ Error fetching file content from {blob_url} in repo {repo_name}: HTTP {response.status_code}")
        return None

def extract_reusable_workflows(workflow_content):
    """
    Extracts all reusable workflow references from the content of a workflow file.
    """
    return REUSABLE_WORKFLOW_PATTERN.findall(workflow_content)

# --- Main Logic ---

def main():
    print(f"🔁 Scanning GitHub repos in '{GITHUB_USER_OR_ORG}' for reusable workflow references...\n")
    repos = get_all_repos(GITHUB_USER_OR_ORG)
    print(f"📦 Total repos found: {len(repos)}\n")

    results = []
    # CSV header
    results.append(["Repository Name", "Workflow File Path", "Referenced Reusable Workflow"])

    for repo in repos:
        repo_name = repo['name']
        print(f"📂 Scanning repo: {repo_name}")

        workflow_files = find_workflow_files_in_repo(repo_name)

        if workflow_files == "RATE_LIMITED":
            print(f"⚠️ Rate limit encountered while finding workflow files in {repo_name}. Retrying...")
            time.sleep(10) # Wait before retrying
            workflow_files = find_workflow_files_in_repo(repo_name)
            if workflow_files == "RATE_LIMITED":
                print(f"❌ Rate limit still active for {repo_name}. Skipping for now.")
                results.append([repo_name, "N/A", "Rate limit prevented scan"])
                continue # Skip to the next repo

        if not workflow_files:
            print(f"  No workflow files found in {repo_name}.")
            # We don't add an entry if no workflows are found, as the user is interested in references.
            print('-' * 40)
            continue

        found_references_in_repo = False
        for file in workflow_files:
            blob_url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}/git/blobs/{file['sha']}"
            workflow_content = get_file_content(repo_name, blob_url)

            if workflow_content == "RATE_LIMITED":
                print(f"⚠️ Rate limit encountered while getting file content for {file['path']} in {repo_name}. Retrying...")
                time.sleep(10) # Wait before retrying
                workflow_content = get_file_content(repo_name, blob_url)
                if workflow_content == "RATE_LIMITED":
                    print(f"❌ Rate limit still active for {file['path']} in {repo_name}. Skipping this file.")
                    continue # Skip to the next file

            if workflow_content:
                reusable_workflows = extract_reusable_workflows(workflow_content)
                if reusable_workflows:
                    found_references_in_repo = True
                    for rw in reusable_workflows:
                        results.append([repo_name, file['path'], rw])
                else:
                    print(f"  No reusable workflow references found in {file['path']}")
            else:
                print(f"  Could not retrieve content for {file['path']}")

        if not found_references_in_repo:
            print(f"  No reusable workflow references found in any workflow file in {repo_name}.")
            # Only add an entry if no references were found in the repo, not just no workflows at all
            results.append([repo_name, "No references found", "N/A"])
        print('-' * 40)

    # Write results to CSV file
    csv_filename = "reusable_workflow_references.csv"
    with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
        csv_writer = csv.writer(csvfile)
        csv_writer.writerows(results)

    print(f"\n✅ Scan complete. Results saved to {csv_filename}")

if __name__ == "__main__":
    main()