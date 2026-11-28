from datasets import load_dataset

print("Chargement de oscar (partie française) ...")
# 'unshuffled_deduplicated_fr' est la version française nettoyée
dataset = load_dataset("oscar", "unshuffled_deduplicated_fr")

# Voir un exemple
print(dataset["train"][0]["text"][:200])

# Sauvegarder
dataset.save_to_disk("oscar_fr_dataset")