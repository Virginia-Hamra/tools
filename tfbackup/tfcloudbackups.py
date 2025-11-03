# export TFC_TOKEN="nWsmV88gvSXRGA.atlasv1.SSOzGnv5u90bpD9FLh6oL00B5erbBzgJDgobjWI4JrpQwryIQWrlTNovDyhyRN2Cl9E"

# curl -s --header "Authorization: Bearer $TFC_TOKEN" \
#      --header "Content-Type: application/vnd.api+json" \
#      "https://app.terraform.io/api/v2/organizations/SURA-CL/workspaces"

import requests
import os
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 🔹 Configuration
TFC_TOKEN = ""
ORG_NAME = ""  # Change to your Terraform Cloud organization
WORKSPACE_PREFIX = "terraform-app-"  # Prefix to filter workspaces
BACKUP_DIR = "terraform_backups"


HEADERS = {
    "Authorization": f"Bearer {TFC_TOKEN}",
    "Content-Type": "application/vnd.api+json"
}

# Ensure backup directory exists
os.makedirs(BACKUP_DIR, exist_ok=True)


def list_workspaces():
    """Fetch all workspaces in the organization with the given prefix."""
    url = f"https://app.terraform.io/api/v2/organizations/{ORG_NAME}/workspaces"
    workspaces = []
    page = 1

    while url:
        response = requests.get(url, headers=HEADERS, verify=False)  # 🔹 Fix: Added verify=False
        if response.status_code != 200:
            print(f"❌ Failed to fetch workspaces: {response.status_code} - {response.text}")
            return []

        data = response.json()
        for ws in data.get("data", []):
            ws_name = ws["attributes"]["name"]
            if ws_name.startswith(WORKSPACE_PREFIX):
                workspaces.append({
                    "id": ws["id"],
                    "name": ws_name
                })

        # Handle pagination
        url = data.get("links", {}).get("next", None)
        page += 1

    print(f"✅ Found {len(workspaces)} workspaces matching '{WORKSPACE_PREFIX}'")
    return workspaces


def backup_workspace_config(workspace):
    """Save workspace UI settings and configuration to JSON."""
    workspace_id = workspace["id"]
    workspace_name = workspace["name"]
    url = f"https://app.terraform.io/api/v2/workspaces/{workspace_id}"

    response = requests.get(url, headers=HEADERS, verify=False)  # 🔹 Fix: Added verify=False
    if response.status_code != 200:
        print(f"❌ Failed to fetch workspace config: {workspace_name}")
        return

    config_data = response.json()
    filename = os.path.join(BACKUP_DIR, f"{workspace_name}_config.json")

    with open(filename, "w") as f:
        json.dump(config_data, f, indent=4)

    print(f"✅ Config saved: {filename}")


def download_state(workspace):
    """Download the latest Terraform state for the workspace."""
    workspace_id = workspace["id"]
    workspace_name = workspace["name"]
    state_url = f"https://app.terraform.io/api/v2/workspaces/{workspace_id}/current-state-version"

    print(f"🔍 Fetching state for {workspace_name}...")
    response = requests.get(state_url, headers=HEADERS, verify=False)  # 🔹 Fix: Added verify=False

    if response.status_code != 200:
        print(f"❌ Failed to fetch state metadata for {workspace_name}: {response.status_code}")
        print(f"Response: {response.text}")
        return

    state_data = response.json().get("data", {})
    download_url = state_data.get("attributes", {}).get("hosted-state-download-url")

    if not download_url:
        print(f"⚠️ No downloadable state found for {workspace_name}. Full response:")
        print(json.dumps(state_data, indent=4))
        return

    print(f"✅ State URL retrieved for {workspace_name}: {download_url}")

    state_response = requests.get(download_url, headers=HEADERS, verify=False)  # 🔹 Fix: Added verify=False

    if state_response.status_code == 200:
        filename = os.path.join(BACKUP_DIR, f"{workspace_name}.tfstate")
        with open(filename, "wb") as f:
            f.write(state_response.content)
        print(f"✅ State saved: {filename}")
    else:
        print(f"❌ Failed to download state for {workspace_name}: {state_response.status_code}")
        print(f"Response: {state_response.text}")


def main():
    workspaces = list_workspaces()
    if not workspaces:
        print("⚠️ No workspaces found.")
        return

    for workspace in workspaces:
        print(f"\n📌 Backing up: {workspace['name']}")
        backup_workspace_config(workspace)
        download_state(workspace)


if __name__ == "__main__":
    main()