import requests

# Replace with your values
# Terraform Cloud API settings
API_TOKEN = ""
ORG_NAME = ""
WORKSPACE_ID = "ws-aEsiGZiLdgBiWqdu"  # Replace with your workspace ID
STATE_VERSION_ID = "sv-XZGzebV464Ywnqum"
API_BASE_URL = "https://app.terraform.io/api/v2"

# Headers for authentication
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/vnd.api+json",
}

# Get workspace state details
def get_workspace_state_details(workspace_id, state_version_id):
    url = f"{API_BASE_URL}/workspaces/{workspace_id}/state-versions/{state_version_id}"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()

# Main script
if __name__ == "__main__":
    try:
        state_details = get_workspace_state_details(WORKSPACE_ID, STATE_VERSION_ID)
        print("State Version Details:")
        print(state_details)

    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")