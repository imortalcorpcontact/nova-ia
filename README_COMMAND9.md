# Nova IA avec COMMAND-9

- `main.py` : interface console, modes 1 à 9 et mémoire locale.
- `command9.py` : lecture USB série du Pico.
- `scripts/commande-9/pico_main.py` : firmware MicroPython du Pico.

Installer: `pip install -r requirements.txt`

Copier pico_main.py sur le Raspberry Pi Pico sous `main.py`, avec boutons GP0 à GP8 reliés à GND.
Lancer Nova depuis la racine: `python main.py`.
Si détection automatique échoue, PowerShell: `$env:COMMAND9_PORT="COM3"` (adapter COM).
Mode clavier: `/mode 1` à `/mode 9`, quitter: `/quit`.
Le mode 3 gère les notes avec `mémorise: ...` et `rappelle`.
Le modèle doit être entraîné et le checkpoint `checkpoints/latest.pt` présent pour produire des réponses.
Modes 4 et 6 sont des points d'entrée non implémentés. Le mode 2 n'effectue pas de recherche Internet.
