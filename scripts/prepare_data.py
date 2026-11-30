"""Convertit fichiers TXT/JSONL en train.bin et val.bin (bytes)."""
import json, pathlib, random, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW=ROOT/"data"/"raw"; OUT=ROOT/"data"/"processed"
FIELDS=("text","content","instruction","response","answer","réponse")
def extract(obj):
    if isinstance(obj,str): return obj
    if isinstance(obj,dict):
        chunks=[str(obj[k]) for k in FIELDS if k in obj and obj[k] is not None]
        return "\n".join(chunks)
    return ""
def main():
    RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
    texts=[]
    for p in RAW.iterdir():
        if p.is_file():
            if p.suffix.lower()==".txt":
                texts.append(p.read_text(encoding="utf-8",errors="replace"))
            elif p.suffix.lower()==".jsonl":
                for line in p.read_text(encoding="utf-8",errors="replace").splitlines():
                    try: t=extract(json.loads(line))
                    except json.JSONDecodeError: continue
                    if t.strip(): texts.append(t)
    corpus="\n\n".join(t.strip() for t in texts if t.strip())
    if len(corpus)<100:
        sys.exit("Corpus trop court ou absent. Ajoutez des fichiers TXT/JSONL dans data/raw.")
    data=corpus.encode("utf-8")
    split=int(len(data)*0.95)
    (OUT/"train.bin").write_bytes(data[:split])
    (OUT/"val.bin").write_bytes(data[split:])
    (OUT/"corpus_stats.json").write_text(json.dumps({"documents":len(texts),"bytes":len(data),"train_bytes":split,"val_bytes":len(data)-split},indent=2),encoding="utf-8")
    print(f"Corpus préparé : {len(data):,} octets; train {split:,}; validation {len(data)-split:,}")
if __name__=="__main__": main()
