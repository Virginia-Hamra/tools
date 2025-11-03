#!/bin/bash

# nano export_aws_accounts_excel.sh
# chmod +x export_aws_accounts_excel.sh
# ./export_aws_accounts_excel.sh


set -e

OUTPUT_JSON="/tmp/aws_accounts.json"
OUTPUT_XLSX="aws_accounts.xlsx"

# Install dependencies if needed
pip install --user pandas openpyxl >/dev/null 2>&1

# Initialize temporary file for account list
TMP_FILE="/tmp/accounts_list.tsv"
echo -e "OU_Path\tAccount_Name\tAccount_ID\tEmail" > "$TMP_FILE"

# Recursive function to list accounts under OUs
function list_accounts_recursive() {
  local parent_id="$1"
  local path_prefix="$2"

  # List immediate child OUs
  aws organizations list-organizational-units-for-parent --parent-id "$parent_id" --output json | \
    jq -c '.OrganizationalUnits[]' | while read -r ou; do
      ou_id=$(echo "$ou" | jq -r '.Id')
      ou_name=$(echo "$ou" | jq -r '.Name')
      full_path="${path_prefix}/${ou_name}"

      # List accounts in this OU
      aws organizations list-accounts-for-parent --parent-id "$ou_id" --output json | \
        jq -c '.Accounts[]' | while read -r account; do
          name=$(echo "$account" | jq -r '.Name')
          id=$(echo "$account" | jq -r '.Id')
          email=$(echo "$account" | jq -r '.Email')
          echo -e "${full_path}\t${name}\t${id}\t${email}" >> "$TMP_FILE"
        done

      # Recurse into sub-OUs
      list_accounts_recursive "$ou_id" "$full_path"
  done
}

# Start from ROOT
root_id=$(aws organizations list-roots --output json | jq -r '.Roots[0].Id')
list_accounts_recursive "$root_id" "Root"

# List accounts directly under ROOT
aws organizations list-accounts-for-parent --parent-id "$root_id" --output json | \
  jq -c '.Accounts[]' | while read -r account; do
    name=$(echo "$account" | jq -r '.Name')
    id=$(echo "$account" | jq -r '.Id')
    email=$(echo "$account" | jq -r '.Email')
    echo -e "Root\t${name}\t${id}\t${email}" >> "$TMP_FILE"
  done

# Convert TSV to Excel with proper formatting
python3 - <<EOF
import pandas as pd

df = pd.read_csv("$TMP_FILE", sep="\t")
df["Account_ID"] = df["Account_ID"].astype(str)  # avoid scientific notation
df.to_excel("$OUTPUT_XLSX", index=False)
EOF

echo "Excel file created: $OUTPUT_XLSX"