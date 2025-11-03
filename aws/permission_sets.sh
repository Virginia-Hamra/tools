#!/bin/bash

# Obtener ARNs necesarios
instance_arn=$(aws sso-admin list-instances --query "Instances[0].InstanceArn" --output text)

# Obtener todos los permission sets
permission_sets=$(aws sso-admin list-permission-sets \
  --instance-arn "$instance_arn" \
  --query 'PermissionSets[*]' \
  --output text)

echo -e "PermissionSetName\tAccountId\tAccountName"

# Obtener nombres de cuentas en un diccionario
declare -A accounts_map
while read -r id name; do
  accounts_map["$id"]="$name"
done < <(aws organizations list-accounts \
  --query 'Accounts[*].[Id,Name]' \
  --output text)

# Para cada permission set
for pset_arn in $permission_sets; do
  # Obtener el nombre legible del permission set
  pset_name=$(aws sso-admin describe-permission-set \
    --instance-arn "$instance_arn" \
    --permission-set-arn "$pset_arn" \
    --query 'PermissionSet.Name' \
    --output text)

  # Obtener las cuentas donde está asignado ese permission set
  accounts=$(aws sso-admin list-accounts-for-provisioned-permission-set \
    --instance-arn "$instance_arn" \
    --permission-set-arn "$pset_arn" \
    --query 'AccountIds' \
    --output text)

  # Imprimir relación
  for account_id in $accounts; do
    account_name=${accounts_map[$account_id]}
    echo -e "$pset_name\t$account_id\t$account_name"
  done
done