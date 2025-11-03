import requests
import time

# Terraform Cloud API settings (HCL)
API_TOKEN = ""
ORG_NAME = "SURA-CL"
WORKSPACE_NAME = "terraform-app-hooly-dev"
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

    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")