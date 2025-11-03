import requests

TFC_TOKEN = ""
WORKSPACE_ID = "ws-hik4icWmgyZFuCex"

HEADERS = {
    "Authorization": f"Bearer {TFC_TOKEN}",
    "Content-Type": "application/vnd.api+json"
}

print("🔍 DEBUG: Authorization Header:")
print(HEADERS["Authorization"])  # Print the token to ensure it's correct

state_url = f"https://app.terraform.io/api/v2/workspaces/{WORKSPACE_ID}/current-state-version"

response = requests.get(state_url, headers=HEADERS, verify=False)

print(f"Status Code: {response.status_code}")
print(f"Response JSON: {response.json()}")

# curl -v --header "Authorization: Bearer $TFC_TOKEN" \
#      --header "Content-Type: application/vnd.api+json" \
#      "https://app.terraform.io/api/v2/workspaces/ws-hik4icWmgyZFuCe1/current-state-version"
