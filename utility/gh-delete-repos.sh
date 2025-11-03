#!/bin/bash
#THIS DELETES ALL Interface. repos

# Define your GitHub organization
GITHUB_ORG="Genesis-Empresarial-Demo"

#GITHUB_ORG="Zotec-Interface-Development"
PATTERN="^Interface\."

# Fetch the list of repos in the organization
repos=$(gh repo list "$GITHUB_ORG" --json name -q '.[].name')

# Loop through each repository and check if it matches the pattern
for repo in $repos; do
  if [[ $repo =~ $PATTERN ]]; then
    echo "Preparing to delete repository: $repo"

    # Delete the repository using the gh CLI
    if gh repo delete "$GITHUB_ORG/$repo" --yes; then
        echo "Successfully deleted repository: $repo"
    else
        echo "Failed to delete repository: $repo"
    fi
  fi
done


# winpty gh auth login

#################################

# pagination

GITHUB_ORG="Zotec-Interface-Development"
PATTERN="^Interface\."

# Fetch all repositories in the organization (no pagination issues)
repos=$(gh repo list "$GITHUB_ORG" --limit 9999 --json name -q '.[].name')

# Loop through each repository
echo "$repos" | while IFS= read -r repo; do
  if [[ $repo =~ $PATTERN ]]; then
    echo "Preparing to delete repository: $repo"

    # Delete the repository using the gh CLI
    if gh repo delete "$GITHUB_ORG/$repo" --yes; then
      echo "Successfully deleted repository: $repo"
    else
      echo "Failed to delete repository: $repo"
    fi
  fi
done