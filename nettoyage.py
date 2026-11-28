# nettoyage.py
import json

input_file = "C:\\Users\\paul\\Desktop\\Nova IA\\data_bruts\\cleaned_data.jsonl"
output_file = "C:\\Users\\paul\\Desktop\\Nova IA\\data_bruts\\cleaned_data_clean.jsonl"

print(f"Lecture de : {input_file}")
print(f"Écriture de : {output_file}")

count = 0
errors = 0

with open(input_file, "r", encoding="utf-8") as f_in, \
     open(output_file, "w", encoding="utf-8") as f_out:
    for i, line in enumerate(f_in):
        line = line.strip()
        if not line:
            continue
        
        # On crée un objet JSON valide à partir du texte brut
        try:
            data = {"content": line}
            f_out.write(json.dumps(data, ensure_ascii=False) + "\n")
            count += 1
        except Exception as e:
            errors += 1
            if errors <= 5:
                print(f"Erreur ligne {i+1} : {line[:50]}...")

print(f"\nTerminé. {count} lignes valides, {errors} erreurs.")
print(f"Fichier propre : {output_file}")