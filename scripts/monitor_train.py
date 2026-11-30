# Nova IA - lanceur de suivi d'entraînement
# Place ce fichier à la racine du projet nova-ia et lance: python monitor_train.py
import subprocess, sys, time, re, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRAIN = ROOT / "scripts" / "train.py"
if not TRAIN.exists():
    print(f"[ERREUR] Script introuvable: {TRAIN}")
    sys.exit(1)

# Essaie de lire le nombre d'étapes depuis la configuration.
total_steps = None
for cfg_path in (ROOT / "config" / "config.json", ROOT / "config" / "model.json", ROOT / "config" / "training.json"):
    if cfg_path.exists():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
            for key in ("max_steps", "steps", "train_steps", "training_steps"):
                if isinstance(cfg.get(key), int):
                    total_steps = cfg[key]
                    break
            if total_steps: break
        except Exception:
            pass

print("=" * 60)
print(" NOVA IA - SUIVI D'ENTRAÎNEMENT")
print("=" * 60)
print("Ce lanceur ne modifie pas le modèle ni les paramètres.")
if total_steps:
    print(f"Étapes cible détectées: {total_steps}")
else:
    print("Étapes cible non détectées dans config: progression en temps réel sans %.")
print("Ctrl+C pour interrompre (le script d'entraînement peut gérer ses sauvegardes).")
print("-" * 60, flush=True)

start = time.monotonic()
last_step = 0
step_times = []
pattern = re.compile(r'\b(\d+)\s+train\s*=\s*([0-9.eE+-]+)\s+val\s*=\s*([0-9.eE+-]+)', re.I)

try:
    proc = subprocess.Popen(
        [sys.executable, str(TRAIN)],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1
    )
    for line in proc.stdout:
        print(line, end="", flush=True)
        match = pattern.search(line)
        if match:
            step = int(match.group(1))
            now = time.monotonic()
            if last_step and step > last_step:
                step_times.append((now-start)/step if step else 0)
            last_step = step
            elapsed = now-start
            if total_steps:
                pct = min(100, step/total_steps*100)
                avg = elapsed/step if step else 0
                remaining = max(0, total_steps-step)*avg
                print(f"[SUIVI] {pct:.1f}% | {step}/{total_steps} | écoulé {elapsed/60:.1f} min | estimé restant {remaining/60:.1f} min", flush=True)
            else:
                print(f"[SUIVI] étape {step} | écoulé {elapsed/60:.1f} min", flush=True)
    code = proc.wait()
    elapsed = time.monotonic()-start
    print("-" * 60)
    print(f"Fin du processus. Code de sortie: {code} | Durée: {elapsed/60:.1f} min")
    sys.exit(code)
except KeyboardInterrupt:
    print("\n[INFO] Interruption demandée. Arrêt du lanceur...")
    try:
        proc.terminate()
    except Exception:
        pass
    sys.exit(130)
