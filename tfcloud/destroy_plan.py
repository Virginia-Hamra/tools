import requests
import time
import json

# Terraform Cloud API settings
API_TOKEN = ""
ORG_NAME = ""
WORKSPACE_NAME = "terraform-network-use1"  # Replace with your workspace name
API_BASE_URL = "https://app.terraform.io/api/v2"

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

# Step 2: Trigger a destroy plan (run)
def create_destroy_plan_run(workspace_id):
    url = f"{API_BASE_URL}/runs"
    payload = {
        "data": {
            "attributes": {
                "is-destroy": True,
                "message": "Generating destroy plan via API",
            },
            "type": "runs",
            "relationships": {
                "workspace": {
                    "data": {
                        "type": "workspaces",
                        "id": workspace_id,
                    }
                },
            },
        }
    }
    response = requests.post(url, json=payload, headers=HEADERS)
    response.raise_for_status()
    return response.json()["data"]["id"]

# Step 3: Wait for the destroy plan to be generated
def wait_for_plan(run_id):
    url = f"{API_BASE_URL}/runs/{run_id}"
    while True:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        run_status = response.json()["data"]["attributes"]["status"]
        if run_status in ["planned", "errored", "canceled"]:
            return response.json()
        time.sleep(5)

# Step 4: Retrieve the plan details
def get_plan_details(plan_id):
    url = f"{API_BASE_URL}/plans/{plan_id}"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()

# Step 5: Export the plan details to a JSON file
def export_plan_to_json(plan_details, filename="destroy_plan.json"):
    with open(filename, "w") as json_file:
        json.dump(plan_details, json_file, indent=4)
    print(f"Plan details exported to {filename}")

# Main script
if __name__ == "__main__":
    try:
        # Get workspace ID
        workspace_id = get_workspace_id(ORG_NAME, WORKSPACE_NAME)
        print(f"Workspace ID: {workspace_id}")

        # Trigger a destroy plan run
        run_id = create_destroy_plan_run(workspace_id)
        print(f"Run ID: {run_id}")

        # Wait for the plan to be generated
        run_details = wait_for_plan(run_id)
        plan_id = run_details["data"]["relationships"]["plan"]["data"]["id"]
        print(f"Plan ID: {plan_id}")

        # Fetch the destroy plan details
        plan_details = get_plan_details(plan_id)
        print("Destroy Plan Details:")
        print(plan_details)

        # Export the plan details to a JSON file
        export_plan_to_json(plan_details)

    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")