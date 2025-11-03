import requests
import re

GITHUB_USER_OR_ORG = "CROSSGH"  # Set this
GITHUB_TOKEN = "ghp_"  # Your PAT
HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}


# Patterns to detect secret references like secrets.PAT, secrets.gh_token, etc.
SECRET_PATTERN = re.compile(r"(?i)secrets\.(pat|token|gh_token|github_token)")

def get_all_repos(user_or_org):
    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/orgs/{user_or_org}/repos?per_page=100&page={page}"  # Use /users/ for personal account
        response = requests.get(url, headers=HEADERS)
        if response.status_code != 200:
            print(f"❌ Failed to fetch repos (HTTP {response.status_code}): {response.text}")
            break
        page_data = response.json()
        if not page_data:
            break
        repos.extend(page_data)
        page += 1
    return repos

def get_default_branch(repo_name):
    url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        return response.json().get("default_branch", "main")
    return "main"

def scan_workflows_for_secret_usage(repo_name):
    default_branch = get_default_branch(repo_name)
    workflows_url = f"https://api.github.com/repos/{GITHUB_USER_OR_ORG}/{repo_name}/contents/.github/workflows?ref={default_branch}"
    response = requests.get(workflows_url, headers=HEADERS)

    if response.status_code == 404:
        print(f"🔸 No workflows in {repo_name} or path missing.")
        return
    elif response.status_code == 403:
        print(f"🔒 Access denied to {repo_name}.")
        return
    elif response.status_code != 200:
        print(f"❌ Error {response.status_code} fetching workflows for {repo_name}: {response.text}")
        return

    for file in response.json():
        if file["name"].endswith((".yml", ".yaml")):
            print(f"  🔍 Found workflow: {file['name']}")
            raw_url = file["download_url"]
            try:
                raw_content = requests.get(raw_url).text
                if SECRET_PATTERN.search(raw_content):
                    print(f"⚠️ Found PAT-related secret usage in {repo_name}/{file['name']}")
            except Exception as e:
                print(f"⚠️ Failed to read workflow file from {raw_url}: {e}")

def main():
    print(f"🔁 Scanning GitHub repos for workflows using `secrets.PAT`-like tokens...\n")
    repos = get_all_repos(GITHUB_USER_OR_ORG)
    print(f"📦 Total repos found: {len(repos)}\n")

    for repo in repos:
        print(f"📂 Scanning repo: {repo['name']}")
        scan_workflows_for_secret_usage(repo["name"])
        print()

if __name__ == "__main__":
    main()