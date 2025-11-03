import requests
import yaml
import os
import re
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from datetime import datetime

# Accede a las variables de entorno
GITLAB_TOKEN = os.getenv('GL_TOKEN')
BASE_URL = "https://gitlab.com/api/v4/"
headers = {"Private-Token": GITLAB_TOKEN}

def get_all_repositories(group_id):
    repos = []
    response = requests.get(f"{BASE_URL}groups/{group_id}/projects", headers=headers)
    if response.status_code == 200:
        repos.extend(response.json())
    else:
        print(f"Error al obtener los repositorios del grupo {group_id}: {response.status_code}, Mensaje: {response.text}")

    subgroups_response = requests.get(f"{BASE_URL}groups/{group_id}/subgroups", headers=headers)
    if subgroups_response.status_code == 200:
        subgroups = subgroups_response.json()
        for subgroup in subgroups:
            repos.extend(get_all_repositories(subgroup['id']))
    else:
        print(f"Error al obtener subgrupos del grupo {group_id}: {subgroups_response.status_code}, Mensaje: {subgroups_response.text}")
    return repos

def fetch_ci_file(repo_id, filepath):
    response = requests.get(f"{BASE_URL}projects/{repo_id}/repository/files/{filepath}/raw", headers=headers)
    if response.status_code == 200:
        return response.text
    else:
        return None

def get_ci_configuration_path(repo_id):
    response = requests.get(f"{BASE_URL}projects/{repo_id}", headers=headers)
    if response.status_code == 200:
        project_data = response.json()
        return project_data.get('ci_config_path', None)
    else:
        print(f"Error al obtener la configuración del repositorio {repo_id}: {response.status_code}, Mensaje: {response.text}")
        return None

def count_lines(text):
    return len(text.splitlines()) if text else 0

def listar_scripts_en_ci(contenido_ci):
    """Extrae y lista todos los nombres de archivos .py, .js, o .sh mencionados en el archivo .gitlab-ci.yml."""
    # This regex matches any script name ending in .py, .js, or .sh within a YAML list or dictionary value
    scripts = re.findall(r'[\s:-]+([\w./-]+?\.(?:py|js|sh))', contenido_ci)
    return [script.strip() for script in scripts]


def count_script_lines(script_names, repo_id):
    """Cuenta las líneas de cada archivo de script y devuelve un diccionario con los nombres y conteo de líneas."""
    script_lines = {}
    total_lines = 0
    for script_name in script_names:
        script_text = fetch_ci_file(repo_id, script_name)
        if script_text:
            lines = count_lines(script_text)
            script_lines[script_name] = lines
            total_lines += lines
    return script_lines, total_lines

def save_to_excel(data):
    filename = "repositorios_gitlab.xlsx"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for entry in data:
        entry["Fecha y Hora"] = timestamp

    df = pd.DataFrame(data)
    df.to_excel(filename, index=False)

    wb = load_workbook(filename)
    ws = wb.active

    for col in ws.columns:
        max_length = 0
        column = col[0].column
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
            cell.alignment = cell.alignment.copy(horizontal="center")
        adjusted_width = (max_length + 2)
        ws.column_dimensions[get_column_letter(column)].width = adjusted_width

    wb.save(filename)
    wb.close()
    print(f"Datos guardados y ancho de columnas ajustado en '{filename}'")

# Script principal
GROUP_ID = "96998793"
repos = get_all_repositories(GROUP_ID)
repo_data = []

if not repos:
    print("No se encontraron repositorios.")
else:
    for repo in repos:
        ci_data_text = fetch_ci_file(repo['id'], ".gitlab-ci.yml")
        ci_config_path = get_ci_configuration_path(repo['id'])

        main_file_lines = count_lines(ci_data_text) if ci_data_text else 0

        script_names = listar_scripts_en_ci(ci_data_text) if ci_data_text else []
        script_line_counts, total_script_lines = count_script_lines(script_names, repo['id']) if script_names else ({}, 0)

        repo_data.append({
            "Repositorio": repo['name'],
            "Project ID": repo['id'],
            "Nombre del Proyecto": repo['name_with_namespace'],
            "URL": repo['web_url'],
            "Path Configuración CI/CD": ci_config_path or "No Configurado",
            "Líneas del archivo principal": main_file_lines,
            "Scripts mencionados": ", ".join(script_names),
            "Líneas por Script": ", ".join(f"{name}: {lines}" for name, lines in script_line_counts.items()),
            "Total líneas de Scripts": total_script_lines,
            "Total líneas CI (Principal + Scripts)": main_file_lines + total_script_lines,
        })

if repo_data:
    save_to_excel(repo_data)
