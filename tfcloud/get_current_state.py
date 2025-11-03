import requests

# Replace with your values
# Terraform Cloud API settings
API_TOKEN = ""
ORG_NAME = ""
WORKSPACE_NAME = "terraform-app-"  # Replace with your workspace name
API_BASE_URL = "https://app.terraform.io/api/v2"
# Headers for authentication
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/vnd.api+json",
}

# Get workspace ID
def get_workspace_id(org_name, workspace_name):
    url = f"{API_BASE_URL}/organizations/{org_name}/workspaces/{workspace_name}"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()["data"]["id"]

# Get workspace state
def get_workspace_state(workspace_id):
    url = f"{API_BASE_URL}/workspaces/{workspace_id}/current-state-version"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()

# Main script
if __name__ == "__main__":
    try:
        workspace_id = get_workspace_id(ORG_NAME, WORKSPACE_NAME)
        print(f"Workspace ID: {workspace_id}")

        state_info = get_workspace_state(workspace_id)
        print(f"Workspace State Version: {state_info['data']['id']}")

    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")