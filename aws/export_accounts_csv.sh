#!/bin/bash

# Archivo de salida
OUTPUT_FILE="aws_accounts_report.csv"
echo "OU_Name,Account_Name,Account_ID,Email" > "$OUTPUT_FILE"

# Obtener ID de la raíz (root)
ROOT_ID=$(aws organizations list-roots --query 'Roots[0].Id' --output text)

# Función recursiva para recorrer OUs
function list_ous_and_accounts() {
    local parent_id=$1
    local parent_name=$2

    # Obtener las cuentas bajo este parent (puede ser root o OU)
    aws organizations list-accounts-for-parent --parent-id "$parent_id" --output json | \
        jq -r --arg OU "$parent_name" '.Accounts[] | [$OU, .Name, .Id, .Email] | @csv' >> "$OUTPUT_FILE"

    # Recorrer sub-OUs
    local ou_list=$(aws organizations list-organizational-units-for-parent --parent-id "$parent_id" --output json)
    echo "$ou_list" | jq -c '.OrganizationalUnits[]' | while read -r ou; do
        ou_id=$(echo "$ou" | jq -r '.Id')
        ou_name=$(echo "$ou" | jq -r '.Name')
        list_ous_and_accounts "$ou_id" "$ou_name"
    done
}

# Iniciar desde la raíz
list_ous_and_accounts "$ROOT_ID" "ROOT"

echo "Reporte generado: $OUTPUT_FILE"