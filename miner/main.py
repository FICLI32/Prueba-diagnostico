import os
import shutil
import json
import time
import re
import requests
from git import Repo
import javalang
import ast 

DATA_FILE = '../data/words.json'
TEMP_REPO_DIR = '../temp_repo'
GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN', '')

frecuent_words = {}

def get_top_repositories(language, limit=5):
    headers = {'Accept': 'application/vnd.github.v3+json'}
    if GITHUB_TOKEN:
        headers['Authorization'] = f'token {GITHUB_TOKEN}'

    url = f'https://api.github.com/search/repositories?q=language:{language}&sort=stars&order=desc&per_page={limit}'

    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return [item['clone_url'] for item in response.json().get('items', [])]
    else:
        print(f"Error al obtener repositorios: {response.status_code}")
        return []

def words_extractor (name):

    #Separar camel case con espacios antes de mayusculas
    camel_case = re.sub(r'([a-z])([A-Z])', r'\1 \2', name)
    #Reemplazar guiones bajos por espacios y convertir a minusculas
    clean_name = camel_case.replace('_', ' ').lower()
    #Dividir en palabras y obtener lista de palabras
    return clean_name.split()

def update_json_data():

    #Asegurar existencia del directorio para el archivo JSON
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    #Ordenar por frequiencia de palabras
    sorted_data = dict(sorted(frecuent_words.items(), key=lambda item: item[1], reverse=True))

    with open(DATA_FILE, 'w') as f:
        json.dump(sorted_data, f, indent=2)

def process_python_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            file_content = f.read()

        tree = ast.parse(file_content)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                words = words_extractor(node.name)
                for word in words:
                    if word and not word.isdigit(): #Evitar palabras vacías y numeros
                        frecuent_words[word] = frecuent_words.get(word, 0) + 1
    except Exception:
        pass

def process_java_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            file_content = f.read()
        
        tree = javalang.parse.parse(file_content)
        for path, node in tree.filter(javalang.tree.MethodDeclaration):
            words = words_extractor(node.name)
            for word in words:
                if word and not word.isdigit(): #Evitar palabras vacías y numeros 
                    frecuent_words[word] = frecuent_words.get(word, 0) + 1
    except Exception:
        pass

#Clona repositorio, lo procesa y lo elimina
def mine_repository(repo_url):

    if os.path.exists(TEMP_REPO_DIR):
        shutil.rmtree(TEMP_REPO_DIR)

    try:
        Repo.clone_from(repo_url, TEMP_REPO_DIR, depth=1)

        for root, _, files in os.walk(TEMP_REPO_DIR):
            for file in files:
                file_path = os.path.join(root, file)
                if file.endswith('.py'):
                    process_python_file(file_path)
                elif file.endswith('.java'):
                    process_java_file(file_path)
        
        update_json_data()
        print(f"Palabras únicas extraídas hasta ahora: {len(frecuent_words)}")

    except Exception as e:
        print(f"Error al clonar o procesar el repositorio: {e}")
    finally:
        if os.path.exists(TEMP_REPO_DIR):
            shutil.rmtree(TEMP_REPO_DIR)

def main():
    print('Iniciando...')
    
    #obtener repositorios populares de Python y Java
    python_repos = get_top_repositories('Python', limit=5)
    java_repos = get_top_repositories('Java', limit=5)
    all_repos = python_repos + java_repos

    #iterar sobre cada repositorio y extraer palabras
    for repo_url in all_repos:
        mine_repository(repo_url)
        time.sleep(2)

    print('Proceso completado.')

if __name__ == "__main__":
    main()

