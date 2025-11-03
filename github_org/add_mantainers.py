from github import Github
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

# GitHub token and organization details
GITHUB_TOKEN = "ghp_"
GITHUB_ORG = "Genesis-Empresarial-Demo"
TEAM_SLUG = 'interface-reviewers'
PERMISSION = 'maintain'

# File to log the status of processed repositories
LOG_FILE = 'process_log.json'

# Initialize GitHub client
g = Github(GITHUB_TOKEN)

# Read the log file
def read_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            return json.load(f)
    return {}

# Write to the log file
def write_log(log_data):
    with open(LOG_FILE, 'w') as f:
        json.dump(log_data, f, indent=4)

# Process a single repository
def process_repo(repo):
    try:
        if process_log.get(repo.name) == 'success':
            return f"Skipped {repo.name} (already processed)"

        # Add team to repository and update permissions
        team.add_to_repos(repo)
        team.update_team_repository(repo, permission=PERMISSION)

        # Log success and update log file
        process_log[repo.name] = 'success'
        write_log(process_log)
        return f"Successfully updated {repo.name}"
    except Exception as e:
        # Log failure and update log file
        process_log[repo.name] = 'failed'
        write_log(process_log)
        return f"Failed to update {repo.name}: {e}"

# Main Execution
org = g.get_organization(GITHUB_ORG)
team = org.get_team_by_slug(TEAM_SLUG)
print(f"Team ID: {team.id}")

repos_to_update = [
    repo for repo in org.get_repos() if repo.name.startswith('Interface.')
]
print(f"Found {len(repos_to_update)} repositories to update.")

# Read the existing log data
process_log = read_log()

# Using ThreadPoolExecutor for concurrent processing of repositories
with ThreadPoolExecutor(max_workers=6) as executor:
    future_to_repo = {executor.submit(process_repo, repo): repo for repo in repos_to_update}
    for future in as_completed(future_to_repo):
        print(future.result())
