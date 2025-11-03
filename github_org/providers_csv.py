import requests
import re
import base64
import csv
import time  # To handle rate limiting

GITHUB_USER_OR_ORG = "CROSSGH"  # Set this
GITHUB_TOKEN = "ghp_"  # Your PAT
HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}


# More robust regex patterns to capture required providers and versions for multi-line definitions
REQUIRED_PROVIDERS_PATTERN = re.compile(r'required_providers\s*{\s*([^}]+)\s*}', re.DOTALL)
PROVIDER_NAME_PATTERN = re.compile(r'([a-zA-Z0-9_-]+)\s*=\s*{', re.MULTILINE)
PROVIDER_SOURCE_PATTERN = re.compile(r'source\s*=\s*"([^"]+)"', re.MULTILINE)
PROVIDER_VERSION_PATTERN = re.compile(r'version\s*=\s*"([^"]+)"', re.MULTILINE)

# Function to handle API rate limiting
def handle_rate_limit(response):
    if response.status_code == 403 and 'X-RateLimit-Remaining' in response.headers and response.headers['X-RateLimit-Remaining'] == '0':
        reset_timestamp = int(response.headers.get('X-RateLimit-Reset', 0))
        wait_time = reset_timestamp - time.time()
        if wait_time > 0:
            print(f"⚠️ GitHub API rate limit reached. Waiting for {int(wait_time)} seconds...")
            time.sleep(wait_time + 5)  # Add a buffer
            return True
    return False

# Function to get all repositories with rate limit handling
def get_all_repos(user_or_org):
    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/orgs/{user_or_org}/repos?per_page=100&page={page}"  # Use /users/ for personal account
        response = requests.get(url, headers=HEADERS)
        if response.status_code != 200:
            print(f"❌ Failed to fetch repos (HTTP {response.status_code}): {response.text}")
            break
        if handle_rate_limit(response):
            continue
        try:
            page_data = response.json()
            if not page_data:
                break
            repos.extend(page_data)
            page += 1
        except requests.exceptions.JSONDecodeError as e:
            print(f"❌ Failed to decode JSON for repos page {page}: {e}")
            break
    return repos

# Function to find provider.tf or providers.tf files in the repo, handling default branch and rate limits
def find_terraform_files_in_repo(repo_name):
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

    files_url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}/git/trees/{default_branch}?recursive=1"
    response = requests.get(files_url, headers=HEADERS)
    terraform_files = []
    if response.status_code == 200:
        if handle_rate_limit(response):
            return None  # Indicate need to retry
        try:
            tree_data = response.json().get('tree', [])
            for item in tree_data:
                if item['type'] == 'blob' and re.match(r'providers?\.tf$', item['path']):
                    terraform_files.append(item)
        except requests.exceptions.JSONDecodeError as e:
            print(f"❌ Failed to decode JSON for repo {repo_name} file tree: {e}")
    else:
        print(f"❌ Error accessing repo {repo_name} tree (branch: {default_branch}): HTTP {response.status_code}")
    return terraform_files

# Function to extract required provider names and versions from Terraform file content
def extract_required_providers(tf_file_content):
    matches = []
    provider_blocks = re.findall(REQUIRED_PROVIDERS_PATTERN, tf_file_content)
    if provider_blocks:
        for block in provider_blocks:
            provider_names = PROVIDER_NAME_PATTERN.findall(block)
            for name in provider_names:
                source_match = PROVIDER_SOURCE_PATTERN.search(block)
                version_match = PROVIDER_VERSION_PATTERN.search(block)
                if source_match and version_match:
                    source = source_match.group(1)
                    version = version_match.group(1)
                    # We only want to capture providers from the standard "hashicorp/" namespace
                    if source.startswith("hashicorp/"):
                        matches.append((name, version))
    return matches

# Function to get required providers from file blob URL with rate limit handling
def get_required_providers_from_file(repo_name, blob_url):
    headers = {'Authorization': f'token {GITHUB_TOKEN}'}
    response = requests.get(blob_url, headers=headers)

    if response.status_code == 200:
        if handle_rate_limit(response):
            return "RATE_LIMITED"
        try:
            blob_data = response.json()
            content_base64 = blob_data.get('content')
            if content_base64:
                file_content = base64.b64decode(content_base64).decode('utf-8')
                providers = extract_required_providers(file_content)
                if not providers:
                    return [] # Indicate no *required* providers found in this file
                return providers
            else:
                print(f"⚠️ Could not find content for file in {repo_name} from {blob_url}")
                return []  # Indicate no providers found due to empty content
        except requests.exceptions.JSONDecodeError as e:
            print(f"❌ Failed to decode JSON for file content in {repo_name} from {blob_url}: {e}")
            return []  # Indicate no providers found due to error
    else:
        print(f"❌ Error fetching file content from {blob_url} in repo {repo_name}: HTTP {response.status_code}")
        return []  # Indicate no providers found due to error

# Function to scan the repository for required provider versions and store results
def scan_repo_for_required_providers(repo_name, results):
    terraform_files = find_terraform_files_in_repo(repo_name)
    if terraform_files is None:
        results.append([repo_name, "N/A", "Error accessing file tree", "N/A"])
        return

    if not terraform_files:
        results.append([repo_name, "No Terraform files found", "N/A", "N/A"])
        return

    for file in terraform_files:
        blob_url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}/git/blobs/{file['sha']}"
        required_providers = get_required_providers_from_file(repo_name, blob_url)

        if required_providers == "RATE_LIMITED":
            return "RATE_LIMITED" # Signal to main function to retry

        if required_providers:
            for provider, version in required_providers:
                results.append([repo_name, file['path'], provider, version])
        elif required_providers == []:
            results.append([repo_name, file['path'], "No required providers block found", "N/A"])

    return None

# Main function to start scanning and generate CSV
def main():
    print(f"🔁 Scanning GitHub repos for `required_providers` and versions...\n")
    repos = get_all_repos(GITHUB_USER_OR_ORG)
    print(f"📦 Total repos found: {len(repos)}\n")

    results = []
    results.append(["Repository", "File Path", "Provider", "Version"])  # CSV header

    for repo in repos:
        print(f"📂 Scanning repo: {repo['name']}")
        scan_result = scan_repo_for_required_providers(repo["name"], results)
        if scan_result == "RATE_LIMITED":
            print(f"⚠️ Rate limit encountered while scanning {repo['name']}. Retrying in a few seconds...")
            time.sleep(10) # Wait before retrying
            scan_result = scan_repo_for_required_providers(repo["name"], results) # Retry
            if scan_result == "RATE_LIMITED":
                print(f"❌ Rate limit still active for {repo['name']}. Skipping for now.")
            else:
                print(f"✅ Successfully retried scanning {repo['name']}.")
        print('-' * 40)

    # Ensure all 88 repos are represented in the CSV
    all_repo_names = [repo['name'] for repo in repos]
    processed_repos = set(row[0] for row in results[1:]) # Exclude header

    for repo_name in all_repo_names:
        if repo_name not in processed_repos:
            results.append([repo_name, "N/A", "Repository processed, no relevant data found", "N/A"])

    # Write results to CSV file
    csv_filename = "terraform_providers.csv"
    with open(csv_filename, 'w', newline='') as csvfile:
        csv_writer = csv.writer(csvfile)
        csv_writer.writerows(results)

    print(f"\n✅ Results saved to {csv_filename}")

if __name__ == "__main__":
    main()