# Nova IA — base de départ

Projet local de modèle de langage minimal, à partir de zéro.

## Structure
- `data/raw/` : corpus source (TXT ou JSONL)
- `data/processed/` : données tokenisées produites
- `tokenizer/` : tokenizer byte UTF-8 (vocabulaire fixe de 256 tokens)
- `model/` : Transformer causal
- `scripts/` : préparation, entraînement, génération
- `config/config.json` : paramètres
- `tests/` : tests unitaires

## Démarrage (PowerShell)
1. Déposer les textes dans `data/raw/` (TXT ou JSONL avec champs texte, instruction, réponse).
2. Installer les dépendances dans l'environnement de Python : `pip install -r requirements.txt`
3. Préparer le corpus : `python scripts/prepare_data.py`
4. Entraîner : `python scripts/train.py`
5. Générer : `python scripts/generate.py --prompt "Bonjour"`

Le projet n'effectue aucun téléchargement de corpus et n'utilise aucun service externe.


## COMMAND-9
Intégration des neuf boutons et modes : voir `README_COMMAND9.md`. Lancer `python main.py`.
