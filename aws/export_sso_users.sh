#!/bin/bash

# --- Configuration ---
# chmod +x export_sso_users.sh
# Replace with your Identity Center Instance ID
# You can find this in the AWS IAM Identity Center console under 'Settings'
# or by running: aws sso-admin list-instances --query 'Instances[0].IdentityStoreId' --output text
IDENTITY_STORE_ID="d-9067ba413e" 

OUTPUT_FILE="identity_center_users_$(date +%Y%m%d_%H%M%S).csv"

# --- Script Logic ---

echo "Fetching users from AWS IAM Identity Center (Identity Store ID: $IDENTITY_STORE_ID)..."

# Initialize CSV header
echo "User Name,Given Name,Family Name,Email Address,User ID" > "$OUTPUT_FILE"

# List all users and iterate through them
# Using --starting-token and a loop for pagination in case of many users
NEXT_TOKEN=""
while true; do
    COMMAND="aws identitystore list-users --identity-store-id \"$IDENTITY_STORE_ID\""
    if [ -n "$NEXT_TOKEN" ]; then
        COMMAND+=" --next-token \"$NEXT_TOKEN\""
    fi

    # Execute the command and capture JSON output
    RESPONSE=$(eval "$COMMAND")

    # Extract user details using jq and append to CSV
    echo "$RESPONSE" | jq -r '.Users[] | select(.Emails != null and .Emails[0].Value != null) | [ .UserName, .Name.GivenName, .Name.FamilyName, .Emails[0].Value, .UserId ] | @csv' >> "$OUTPUT_FILE"

    # Check for NextToken for pagination
    NEXT_TOKEN=$(echo "$RESPONSE" | jq -r '.NextToken // empty')
    if [ -z "$NEXT_TOKEN" ] || [ "$NEXT_TOKEN" == "null" ]; then
        break # No more pages, exit loop
    fi
    echo "Fetching next page..."
done

echo "User data exported successfully to: $OUTPUT_FILE"
echo "You can open this .csv file in Excel."