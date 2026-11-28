import os
import json
import yaml
from pathlib import Path

# Chargement de la configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Chemins
SCRIPTS_DIR = Path(__file__).parent.parent
DATA_DIR = SCRIPTS_DIR / config['data']['input_folder']
OUTPUT_FILE = SCRIPTS_DIR / config['data']['output_file']

def prepare_data():
    print(f"Lecture des données depuis {SCRIPTS_DIR}...")
    
    # On suppose que dataset.jsonl est à la racine de Nova IA
    dataset_path = SCRIPTS_DIR / "dataset.jsonl"
    
    if not dataset_path.exists():
        print(f"Erreur : {dataset_path} n'existe pas.")
        return

    clean_lines = []
    with open(dataset_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
                # Adapte 'content' si ta clé est différente
                text = record.get('content', '') 
                if text:
                    clean_lines.append(text)
            except json.JSONDecodeError:
                continue

    # Écriture dans le dossier data_bruts
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output_path = DATA_DIR / config['data']['output_file']
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for line in clean_lines:
            f.write(line + '\n')
            
    print(f"Données propres sauvegardées dans {output_path}")
    print(f"Nombre de lignes traitées : {len(clean_lines)}")

if __name__ == "__main__":
    prepare_data()