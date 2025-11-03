
import gzip
import json
from datetime import datetime, timedelta
import csv

LOG_FILE = "/Users/virginiahamra/Documents/code/sura/scripts/mongo/MONGODB.log.gz"

def parse_timestamp(ts_str):
    # ts_str example: "2025-07-18T15:17:41.260+00:00"
    # Aseguramos que datetime lo lea bien
    return datetime.fromisoformat(ts_str.replace("Z", "+00:00"))

connections = []
authentications = []

with gzip.open(LOG_FILE, "rt", encoding="utf-8") as f:
    for line in f:
        try:
            entry = json.loads(line)
        except Exception:
            continue

        # Timestamp
        ts_str = entry.get("t", {}).get("$date")
        if not ts_str:
            continue
        timestamp = parse_timestamp(ts_str)

        msg = entry.get("msg", "")
        c = entry.get("c", "")
        s = entry.get("s", "")
        attr = entry.get("attr", {})

        # Detectar conexiones aceptadas
        if "Connection accepted" in msg:
            remote = attr.get("remote", "")
            if remote:
                if ":" in remote:
                    ip, port = remote.split(":")
                else:
                    ip, port = remote, ""
                connections.append({
                    "timestamp": timestamp,
                    "ip": ip,
                    "port": port
                })

        # Detectar autenticaciones exitosas
        elif "Successfully authenticated" in msg:
            client = attr.get("client", "")
            user = attr.get("user", "")
            db = attr.get("db", "")
            if client:
                if ":" in client:
                    ip, port = client.split(":")
                else:
                    ip, port = client, ""
                authentications.append({
                    "timestamp": timestamp,
                    "ip": ip,
                    "port": port,
                    "user": user,
                    "db": db
                })

print(f"🔎 {len(connections)} conexiones encontradas")
print(f"🔒 {len(authentications)} autenticaciones encontradas")

# Unir conexiones y autenticaciones por IP y tiempo cercano (±3s)
merged = []
tolerance = timedelta(seconds=3)

for conn in connections:
    for auth in authentications:
        # Coincidir IP y tiempo
        if (conn["ip"] == auth["ip"] and
            abs((conn["timestamp"] - auth["timestamp"]).total_seconds()) <= tolerance.total_seconds()):
            merged.append({
                "timestamp": conn["timestamp"].isoformat(),
                "ip": conn["ip"],
                "port": conn["port"],
                "user": auth["user"],
                "db": auth["db"]
            })
            break  # solo la primera coincidencia

# Exportar CSVs para debug y resultado combinado
with open("debug_connections.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["timestamp", "ip", "port"])
    writer.writeheader()
    writer.writerows(connections)

with open("debug_authentications.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["timestamp", "ip", "port", "user", "db"])
    writer.writeheader()
    writer.writerows(authentications)

with open("atlas_connection_user_merged.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["timestamp", "ip", "port", "user", "db"])
    writer.writeheader()
    writer.writerows(merged)

print("📄 CSVs generados: debug_connections.csv, debug_authentications.csv, atlas_connection_user_merged.csv")

if not merged:
    print("⚠️ No se encontraron coincidencias entre conexiones y autenticaciones dentro de la tolerancia.")