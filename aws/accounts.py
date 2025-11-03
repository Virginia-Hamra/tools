import boto3
from datetime import datetime, timedelta

# Lista de cuentas a revisar
accounts = [
    {"name": "OrangeWolf", "id": "151889661655", "email": "orangewolf@email.com"},
    {"name": "GrayWolf", "id": "947669978183", "email": "graywolf@email.com"}
]

# Nombre del role a asumir en cada cuenta (debe estar creado en cada cuenta)
ROLE_NAME = "OrganizationAccountAccessRole"

# Función para asumir rol en una cuenta
def assume_role(account_id):
    sts = boto3.client("sts")
    role_arn = f"arn:aws:iam::{account_id}:role/{ROLE_NAME}"
    try:
        response = sts.assume_role(
            RoleArn=role_arn,
            RoleSessionName="AuditSession"
        )
        creds = response["Credentials"]
        return boto3.Session(
            aws_access_key_id=creds["AccessKeyId"],
            aws_secret_access_key=creds["SecretAccessKey"],
            aws_session_token=creds["SessionToken"]
        )
    except Exception as e:
        print(f"❌ No se pudo asumir rol en cuenta {account_id}: {e}")
        return None

# Función para verificar actividad en CloudTrail
def check_cloudtrail_activity(session):
    try:
        ct = session.client("cloudtrail")
        now = datetime.utcnow()
        past = now - timedelta(days=30)
        events = ct.lookup_events(
            StartTime=past,
            EndTime=now,
            MaxResults=1
        )
        return len(events["Events"]) > 0
    except Exception:
        return False

# Función para revisar si hay instancias EC2 activas
def check_ec2_instances(session):
    try:
        ec2 = session.client("ec2")
        response = ec2.describe_instances(Filters=[{'Name': 'instance-state-name', 'Values': ['running']}])
        instances = [i for r in response["Reservations"] for i in r["Instances"]]
        return len(instances)
    except Exception:
        return 0

# Ejecutar revisión
for acc in accounts:
    print(f"🔍 Revisando cuenta {acc['name']} ({acc['id']})")

    session = assume_role(acc["id"])
    if not session:
        continue

    has_activity = check_cloudtrail_activity(session)
    running_ec2 = check_ec2_instances(session)

    print(f"  ➤ Actividad en últimos 30 días: {'Sí' if has_activity else 'No'}")
    print(f"  ➤ EC2 activos: {running_ec2}")
    print("-" * 60)