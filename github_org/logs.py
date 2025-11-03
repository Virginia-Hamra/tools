import requests

ORG_NAME = "CROSSGH"
GITHUB_TOKEN = "ghp_"  # Your PAT
PER_PAGE = 100

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

# Audit log endpoint (GitHub Enterprise only)
audit_url = f"https://api.github.com/orgs/{ORG_NAME}/audit-log"

params = {
    "per_page": PER_PAGE,
    "page": 1
}

print(f"🔍 Obteniendo logs de auditoría de la organización '{ORG_NAME}'...\n")

while True:
    response = requests.get(audit_url, headers=HEADERS, params=params)

    if response.status_code != 200:
        print(f"❌ Error al obtener logs: {response.status_code}")
        print(response.text)
        break

    events = response.json()
    if not events:
        print("✅ No hay más eventos.")
        break

    for event in events:
        actor = event.get("actor", "desconocido")
        action = event.get("action", "desconocida")
        repo = event.get("repo", "")
        created_at = event.get("@timestamp", "")
        print(f"[{created_at}] {actor} → {action} ({repo})")

    params["page"] += 1