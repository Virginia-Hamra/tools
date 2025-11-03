import os

# Input and output file paths
authors_file = "mapped_authors.txt"  # it takes the mapped_authors.txt manually formated in the same directory

def validate_and_format_authors(file_path):
    try:
        # Load and process the authors file
        cleaned_authors = []
        with open(file_path, "r", encoding="utf-8") as file:
            for line in file:
                # Skip empty lines
                if not line.strip():
                    continue

                # Check and validate the format "key = name <email>"
                if "=" in line:
                    key, value = line.strip().split("=", 1)
                    key = key.strip()
                    value = value.strip()

                    # Ensure the value is in the format "name <email>"
                    if "<" in value and ">" in value:
                        name, email = value.split("<", 1)
                        name = name.strip()
                        email = email.strip(">").strip()

                        # Ensure email is not empty
                        if not email:
                            email = "unknown@unknown.com"

                        # Reconstruct the formatted entry
                        cleaned_authors.append(f"{key} = {name} <{email}>")
                    else:
                        # Handle invalid formats by assigning a default value
                        cleaned_authors.append(f"{key} = {value} <unknown@unknown.com>")
                else:
                    print(f"Skipping invalid line: {line.strip()}")
                    continue

        # Overwrite the file with cleaned entries
        with open(file_path, "w", encoding="utf-8") as file:
            file.write("\n".join(cleaned_authors))

        print(f"Authors file has been validated and updated: {file_path}")

    except Exception as e:
        print(f"An error occurred while validating the authors file: {e}")

# Call the function
if __name__ == "__main__":
    if os.path.exists(authors_file):
        validate_and_format_authors(authors_file)
    else:
        print(f"Error: {authors_file} not found. Please provide the file in the script's directory.")
