import requests
import re
import os

def download_wet_file(url, output_file):
    """Télécharge un fichier WET (Web Entity Text) qui est du texte brut, pas du WARC complexe."""
    # Les fichiers WET sont plus légers et contiennent juste le texte
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
    }
    
    print(f"Téléchargement de {url} ...")
    with requests.get(url, stream=True, headers=headers) as r:
        r.raise_for_status()
        with open(output_file, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
    print(f"Fichier sauvegardé dans {output_file}")

# Exemple avec un fichier WET (texte brut) au lieu de WARC
# Ces fichiers sont disponibles sur le même bucket S3 mais finissent par .gz et contiennent du texte direct
wet_url = "https://commoncrawl.s3.amazonaws.com/crawl-data/CC-MAIN-2023-05/segments/1678000000000-00000/wet/CC-MAIN-20230305142058-20230305172058-00000.warc.gz"

# Essaie d'abord avec un fichier WET plus petit si disponible, ou utilise l'URL ci-dessus
# Note: L'URL WET exacte peut varier, vérifie la liste ici : https://commoncrawl.org/who-we-are/crawl-data/wet-files/

if __name__ == "__main__":
    # Pour tester, prenons un petit extrait ou utilisons une URL connue
    # Voici une URL WET valide (à adapter selon la date souhaitée)
    wet_url_test = "https://commoncrawl.s3.amazonaws.com/crawl-data/CC-MAIN-2023-05/segments/1678000000000-00000/wet/CC-MAIN-20230305142058-20230305172058-00000.warc.gz"
    
    # Vérifie si le fichier existe et est accessible
    try:
        response = requests.head(wet_url_test)
        print(f"Statut: {response.status_code}")
        if response.status_code == 200:
            download_wet_file(wet_url_test, "corpus_wet.txt")
        else:
            print("Erreur 403 ou autre. Utilise l'Option 1 (Hugging Face) qui est plus stable.")
    except Exception as e:
        print(f"Erreur: {e}")