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

# Step 2: Trigger a new Terraform plan
def trigger_new_plan(workspace_id):
    url = f"{API_BASE_URL}/runs"
    payload = {
        "data": {
            "attributes": {
                "is_destroy": False,
                "message": "Triggered via API",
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

# Step 3: Retrieve the plan details
def get_plan_details(run_id):
    url = f"{API_BASE_URL}/runs/{run_id}"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()

# Step 4: Check if the plan contains import requests
def contains_import_requests(plan_details):
    return any(
        change.get("type") == "import"
        for change in plan_details.get("resource_changes", [])
    )

# Step 5: Trigger a plan if import requests are present
def trigger_plan_if_needed(plan_details):
    if contains_import_requests(plan_details):
        print("Plan contains import requests. Proceeding with trigger.")
        export_plan_to_json(plan_details)
    else:
        print("No import requests found in the plan. Skipping trigger.")

# Step 6: Export the plan details to a JSON file
def export_plan_to_json(plan_details, filename="plan_details.json"):
    with open(filename, "w") as json_file:
        json.dump(plan_details, json_file, indent=4)
    print(f"Plan details exported to {filename}")

# Main script
if __name__ == "__main__":
    try:
        workspace_id = get_workspace_id(ORG_NAME, WORKSPACE_NAME)
        print(f"Workspace ID: {workspace_id}")

        run_id = trigger_new_plan(workspace_id)
        print(f"New plan triggered with Run ID: {run_id}")

        plan_details = get_plan_details(run_id)
        trigger_plan_if_needed(plan_details)
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")