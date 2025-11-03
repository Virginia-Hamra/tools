#!/bin/bash

# nano export_aws_accounts.sh
# chmod +x export_aws_accounts.sh
# ./export_aws_accounts.sh

OUTPUT_FILE="aws_organization_accounts_$(date +%Y%m%d_%H%M%S).csv"

echo "Fetching AWS organization accounts and their associated emails..."

# Initialize CSV header
echo "Account Name,Account Email,Account ID,Status" > "$OUTPUT_FILE"

# List all accounts in the organization and iterate through them
# Using --starting-token and a loop for pagination
NEXT_TOKEN=""
while true; do
    COMMAND="aws organizations list-accounts"
    if [ -n "$NEXT_TOKEN" ]; then
        COMMAND+=" --next-token \"$NEXT_TOKEN\""
    fi

    # Execute the command and capture JSON output
    RESPONSE=$(eval "$COMMAND")

    # Extract account details using jq and append to CSV
    echo "$RESPONSE" | jq -r '.Accounts[] | [ .Name, .Email, .Id, .Status ] | @csv' >> "$OUTPUT_FILE"

    # Check for NextToken for pagination
    NEXT_TOKEN=$(echo "$RESPONSE" | jq -r '.NextToken // empty')
    if [ -z "$NEXT_TOKEN" ] || [ "$NEXT_TOKEN" == "null" ]; then
        break # No more pages, exit loop
    fi
    echo "Fetching next page..."
done

echo "AWS Organization account data exported successfully to: $OUTPUT_FILE"
echo "You can open this .csv file in Excel."