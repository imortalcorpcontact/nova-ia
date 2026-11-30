import subprocess, sys, time, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRAIN = ROOT / "scripts" / "train.py"

if not TRAIN.exists():
    print("[ERREUR] scripts/train.py introuvable.")
    sys.exit(1)

print("=" * 50)
print(" NOVA IA - SUIVI D'ENTRAINEMENT")
print("=" * 50)
print("Affichage en direct | Ctrl+C pour interrompre")
print("-" * 50, flush=True)

start = time.monotonic()
pattern = re.compile(r'\b(\d+)\s+train\s*=\s*([0-9.eE+-]+)\s+val\s*=\s*([0-9.eE+-]+)', re.I)

proc = subprocess.Popen(
    [sys.executable, "-u", str(TRAIN)],
    cwd=str(ROOT),
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding="utf-8",
    errors="replace",
    bufsize=1
)

try:
    for line in proc.stdout:
        print(line, end="", flush=True)
        match = pattern.search(line)
        if match:
            step = int(match.group(1))
            elapsed = time.monotonic() - start
            print(f"[SUIVI] Etape {step} | Temps ecoule : {elapsed/60:.1f} min", flush=True)

    code = proc.wait()
    elapsed = time.monotonic() - start
    print("-" * 50)
    print(f"Processus termine | Code : {code} | Duree : {elapsed/60:.1f} min")
    sys.exit(code)

except KeyboardInterrupt:
    print("\nInterruption demandee.")
    proc.terminate()
    proc.wait()
    sys.exit(130)
