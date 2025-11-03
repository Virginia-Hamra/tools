import requests
import re
import base64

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

# Function to get all repositories
def get_all_repos(user_or_org):
    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/orgs/{user_or_org}/repos?per_page=100&page={page}"  # Use /users/ for personal account
        response = requests.get(url, headers=HEADERS)
        if response.status_code != 200:
            print(f"❌ Failed to fetch repos (HTTP {response.status_code}): {response.text}")
            break
        try:
            page_data = response.json()
            if not page_data:
                break
            repos.extend(page_data)
            page += 1
        except requests.exceptions.JSONDecodeError as e:
            print(f"Failed to decode JSON for repos page {page}: {e}")
            break
    return repos

# Function to find provider.tf or providers.tf files in the repo
def find_terraform_files_in_repo(repo_name):
    files_url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}/git/trees/main?recursive=1"  # Get all files recursively
    response = requests.get(files_url, headers=HEADERS)
    terraform_files = []
    if response.status_code == 200:
        try:
            tree_data = response.json().get('tree', [])
            for item in tree_data:
                if item['type'] == 'blob' and re.match(r'providers?\.tf$', item['path']):
                    terraform_files.append(item)
        except requests.exceptions.JSONDecodeError as e:
            print(f"Failed to decode JSON for repo {repo_name} file tree: {e}")
    else:
        print(f"Error accessing repo {repo_name} tree: HTTP {response.status_code}")
    return terraform_files

# Function to get required providers from file blob URL
def get_required_providers_from_file(repo_name, blob_url):
    headers = {'Authorization': f'token {GITHUB_TOKEN}'}
    response = requests.get(blob_url, headers=headers)

    if response.status_code == 200:
        try:
            blob_data = response.json()
            content_base64 = blob_data.get('content')
            if content_base64:
                file_content = base64.b64decode(content_base64).decode('utf-8')
                return extract_required_providers(file_content)
            else:
                print(f"Could not find content for file in {repo_name} from {blob_url}")
                return None
        except requests.exceptions.JSONDecodeError as e:
            print(f"Failed to decode JSON for file content in {repo_name} from {blob_url}: {e}")
            return None
    else:
        print(f"Error fetching file content from {blob_url} in repo {repo_name}: HTTP {response.status_code}")
        return None

# Function to scan the repository for required provider versions
def scan_repo_for_required_providers(repo_name):
    terraform_files = find_terraform_files_in_repo(repo_name)
    if terraform_files:
        for file in terraform_files:
            print(f"  🔍 Found Terraform file: {file['path']}")
            blob_url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}/git/blobs/{file['sha']}"
            required_providers = get_required_providers_from_file(repo_name, blob_url)
            if required_providers:
                for provider, version in required_providers:
                    print(f"Provider {provider} version {version}")
            else:
                print(f"No provider versions found in {file['path']}")
    else:
        print(f"  No Terraform files found in {repo_name}.")

# Main function to start scanning
def main():
    print(f"Scanning GitHub repos for `required_providers` and versions...\n")
    repos = get_all_repos(GITHUB_USER_OR_ORG)
    print(f"Total repos found: {len(repos)}\n")

    for repo in repos:
        print(f"Scanning repo: {repo['name']}")
        scan_repo_for_required_providers(repo["name"])
        print('-' * 40)

if __name__ == "__main__":
    main()