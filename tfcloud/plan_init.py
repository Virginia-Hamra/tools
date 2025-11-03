import requests
import json

# Terraform Cloud API settings
API_TOKEN = ""
ORG_NAME = ""
WORKSPACE_NAME = "terraform-app-qa"  # Replace with your workspace name
API_BASE_URL = "https://app.terraform.io/api/v2"


# Headers for authentication
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/vnd.api+json",
}

# Step 1: Get the workspace ID
def get_workspace_id(org_name, workspace_name):
    url = f"{API_BASE_URL}/organizations/{org_name}/workspaces/{workspace_name}"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()["data"]["id"]

# Step 2: Set INIT_COMMAND variable in Terraform Cloud
def set_init_command(workspace_id):
    url = f"{API_BASE_URL}/workspaces/{workspace_id}/vars"

    payload = {
        "data": {
            "type": "vars",
            "attributes": {
                "key": "INIT_COMMAND",
                "value": "terraform init -reconfigure",
                "category": "env",  # Set as environment variable
                "hcl": False,
                "sensitive": False
            }
        }
    }

    response = requests.post(url, headers=HEADERS, json=payload)

    if response.status_code == 201:
        print("Successfully set INIT_COMMAND variable.")
    else:
        print(f"Failed to set variable: {response.text}")

# Step 3: Trigger a new Terraform plan
def trigger_new_plan(workspace_id):
    url = f"{API_BASE_URL}/runs"
    payload = {
        "data": {
            "attributes": {
                "is_destroy": False,
                "message": "Triggered via API with terraform init -reconfigure",
            },
            "type": "runs",
            "relationships": {
                "workspace": {
                    "data": {"type": "workspaces", "id": workspace_id}
                }
            }
        }
    }
    response = requests.post(url, headers=HEADERS, json=payload)
    response.raise_for_status()
    return response.json()["data"]["id"]

# Step 4: Retrieve the plan details
def get_plan_details(run_id):
    url = f"{API_BASE_URL}/runs/{run_id}"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()

# Step 5: Check if the plan contains import requests
def contains_import_requests(plan_details):
    return any(
        change.get("type") == "import"
        for change in plan_details.get("resource_changes", [])
    )

# Step 6: Trigger a plan if import requests are present
def trigger_plan_if_needed(plan_details):
    if contains_import_requests(plan_details):
        print("Plan contains import requests. Proceeding with trigger.")
        export_plan_to_json(plan_details)
    else:
        print("No import requests found in the plan. Skipping trigger.")

# Step 7: Export the plan details to a JSON file
def export_plan_to_json(plan_details, filename="plan_details.json"):
    with open(filename, "w") as json_file:
        json.dump(plan_details, json_file, indent=4)
    print(f"Plan details exported to {filename}")

# Main script
if __name__ == "__main__":
    try:
        workspace_id = get_workspace_id(ORG_NAME, WORKSPACE_NAME)
        print(f"Workspace ID: {workspace_id}")

        set_init_command(workspace_id)  # Set INIT_COMMAND to force reinitialization

        run_id = trigger_new_plan(workspace_id)
        print(f"New plan triggered with Run ID: {run_id}")

        plan_details = get_plan_details(run_id)
        trigger_plan_if_needed(plan_details)
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")