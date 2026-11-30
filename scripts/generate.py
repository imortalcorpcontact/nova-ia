import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
"""GÃ©nÃ©ration textuelle Ã  partir du dernier checkpoint."""
import argparse,json
from pathlib import Path
import torch
from model.transformer import NovaTransformer
from tokenizer.byte_tokenizer import ByteTokenizer
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(); p.add_argument("--prompt",default=""); p.add_argument("--tokens",type=int,default=200); p.add_argument("--temperature",type=float,default=.8); p.add_argument("--top-k",type=int,default=40); a=p.parse_args()
    cfg=json.loads((ROOT/"config/config.json").read_text(encoding="utf-8")); device="cuda" if torch.cuda.is_available() else "cpu"
    ckpt=ROOT/cfg["checkpoint_dir"]/"latest.pt"
    if not ckpt.exists(): raise SystemExit("Checkpoint absent : lancez d'abord scripts/train.py.")
    state=torch.load(ckpt,map_location=device,weights_only=False); c=state["config"]
    model=NovaTransformer(c["vocab_size"],c["block_size"],c["n_layer"],c["n_head"],c["n_embd"],c["dropout"]).to(device); model.load_state_dict(state["model"]); model.eval()
    tok=ByteTokenizer(); ids=tok.encode(a.prompt) or [32]; x=torch.tensor([ids],dtype=torch.long,device=device)
    y=model.generate(x,a.tokens,a.temperature,a.top_k); print(tok.decode(y[0].tolist()))
if __name__=="__main__":main()

