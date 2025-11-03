import json
import pandas as pd

# Path to your terraform.tfstate file ACCOUNT:
tfstate_file_path = '/Users/virginiahamra/Downloads/backuptfstates-account/dev/default.tfstate'

# Read the Terraform state file (it is in JSON format)
with open(tfstate_file_path, 'r') as file:
    tfstate_data = json.load(file)

# Initialize a list to hold resource data
resource_list = []

# Loop through each resource in the tfstate file
for resource in tfstate_data.get('resources', []):
    resource_type = resource.get('type')
    resource_name = resource.get('name')

    # If the resource has instances, extract instance information
    for instance in resource.get('instances', []):
        resource_instance = {
            'Resource Type': resource_type,
            'Resource Name': resource_name,
            'Instance ID': instance.get('id', 'N/A'),
            'Instance Attributes': instance.get('attributes', {})
        }
        resource_list.append(resource_instance)

# Create a DataFrame from the resource list
df = pd.DataFrame(resource_list)

# Export DataFrame to Excel
output_excel_file = 'terraform_state_output.xlsx'
df.to_excel(output_excel_file, index=False, engine='openpyxl')

print(f"Terraform state has been successfully exported to {output_excel_file}")