# This script connects to GitLab's API, collects all repositories in a group (including subgroups), reads each repository's .gitlab-ci.yml file, counts how many times one CI file includes another (include directive), and finally saves everything in an Excel file.


import requests
import yaml
import os
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from datetime import datetime

# Accede a las variables de entorno
GITLAB_TOKEN = os.getenv('GL_TOKEN')
BASE_URL = "https://gitlab.com/api/v4/"
headers = {"Private-Token": GITLAB_TOKEN}

def get_all_repositories(group_id):
    # Función recursiva para obtener todos los repositorios dentro de un grupo y sus subgrupos
    repos = []
    # Obtiene los repositorios del grupo actual
    response = requests.get(f"{BASE_URL}groups/{group_id}/projects", headers=headers)
    if response.status_code == 200:
        repos.extend(response.json())
    else:
        print(f"Error al obtener los repositorios del grupo {group_id}: {response.status_code}, Mensaje: {response.text}")

    # Obtiene los subgrupos del grupo actual y recorre cada uno de ellos
    subgroups_response = requests.get(f"{BASE_URL}groups/{group_id}/subgroups", headers=headers)
    if subgroups_response.status_code == 200:
        subgroups = subgroups_response.json()
        for subgroup in subgroups:
            repos.extend(get_all_repositories(subgroup['id']))  # Llama recursivamente para obtener los repositorios de los subgrupos
    else:
        print(f"Error al obtener subgrupos del grupo {group_id}: {subgroups_response.status_code}, Mensaje: {subgroups_response.text}")
    return repos

def fetch_ci_file(repo_id, filepath=".gitlab-ci.yml"):
    response = requests.get(f"{BASE_URL}projects/{repo_id}/repository/files/{filepath}/raw", headers=headers)
    if response.status_code == 200:
        return yaml.safe_load(response.text)
    else:
        print(f"Error al obtener el archivo CI para el repositorio {repo_id}: {response.status_code}, Mensaje: {response.text}")
        return None

def recursive_include_count(repo_id, ci_data, seen_paths=None):
    if seen_paths is None:
        seen_paths = set()  # Evita ciclos infinitos
    include_paths = []
    include_count = 0

    def process_includes(data):
        nonlocal include_count
        includes = data.get('include', [])
        if not isinstance(includes, list):
            includes = [includes]  # Asegúrate de que siempre sea una lista
        for include in includes:
            include_path = include.get('local') or include  # Tomar el path del `include`
            if include_path and include_path not in seen_paths:
                seen_paths.add(include_path)  # Evitar ciclos infinitos
                include_paths.append(include_path)
                include_count += 1
                # Intenta cargar el archivo `include`
                included_data = fetch_ci_file(repo_id, include_path)
                if included_data:
                    process_includes(included_data)  # Recurre si hay más includes

    process_includes(ci_data)
    return include_count, include_paths

def save_to_excel(data):
    filename = "repositorios_gitlab.xlsx"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Añade la columna "Fecha y Hora" a cada registro
    for entry in data:
        entry["Fecha y Hora"] = timestamp

    # Crea un DataFrame con los datos
    df = pd.DataFrame(data)

    # Guarda el archivo
    df.to_excel(filename, index=False)

    # Ajusta el ancho de las columnas en el archivo Excel
    wb = load_workbook(filename)
    ws = wb.active

    for col in ws.columns:
        max_length = 0
        column = col[0].column
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        adjusted_width = (max_length + 2)
        ws.column_dimensions[get_column_letter(column)].width = adjusted_width

    wb.save(filename)
    wb.close()
    print(f"Datos guardados y ancho de columnas ajustado en '{filename}'")

# Script principal
GROUP_ID = "96998793"  # Reemplaza este valor con el ID del grupo raíz
repos = get_all_repositories(GROUP_ID)
repo_data = []

if not repos:
    print("No se encontraron repositorios.")
else:
    for repo in repos:
        ci_data = fetch_ci_file(repo['id'])
        if ci_data:
            include_count, include_paths = recursive_include_count(repo['id'], ci_data)
            repo_data.append({
                "Repositorio": repo['name'],
                "Project ID": repo['id'],
                "Nombre del Proyecto": repo['name_with_namespace'],
                "URL": repo['web_url'],
                "Cantidad de Includes": include_count,
                "Paths de Includes": " -> ".join(include_paths)
            })

# Guarda los datos en el archivo Excel con la columna "Fecha y Hora"
if repo_data:
    save_to_excel(repo_data)