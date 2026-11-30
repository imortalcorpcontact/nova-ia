import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
"""EntraÃ®nement avec validation, checkpoints et reprise."""
import json, math, random, time
from pathlib import Path
import torch
from model.transformer import NovaTransformer
ROOT=Path(__file__).resolve().parents[1]
def main():
    cfg=json.loads((ROOT/"config/config.json").read_text(encoding="utf-8"))
    random.seed(cfg["seed"]); torch.manual_seed(cfg["seed"])
    device=("cuda" if torch.cuda.is_available() else "cpu") if cfg["device"]=="auto" else cfg["device"]
    train_data=torch.frombuffer((ROOT/cfg["data_file"]).read_bytes(),dtype=torch.uint8).long()
    val_data=torch.frombuffer((ROOT/cfg["val_file"]).read_bytes(),dtype=torch.uint8).long()
    if len(train_data)<=cfg["block_size"] or len(val_data)<=cfg["block_size"]: raise ValueError("Corpus train/validation trop petit.")
    model=NovaTransformer(cfg["vocab_size"],cfg["block_size"],cfg["n_layer"],cfg["n_head"],cfg["n_embd"],cfg["dropout"]).to(device)
    optimizer=torch.optim.AdamW(model.parameters(),lr=cfg["learning_rate"],weight_decay=cfg["weight_decay"])
    ckptdir=ROOT/cfg["checkpoint_dir"]; ckptdir.mkdir(exist_ok=True)
    log=ROOT/cfg["log_file"]; log.parent.mkdir(exist_ok=True)
    latest=ckptdir/"latest.pt"; step=0
    if latest.exists():
        state=torch.load(latest,map_location=device,weights_only=False)
        model.load_state_dict(state["model"]); optimizer.load_state_dict(state["optimizer"]); step=state["step"]
        print("Reprise Ã  l'Ã©tape",step)
    def batch(split):
        data=train_data if split=="train" else val_data
        starts=torch.randint(len(data)-cfg["block_size"],(cfg["batch_size"],))
        x=torch.stack([data[i:i+cfg["block_size"]] for i in starts])
        y=torch.stack([data[i+1:i+cfg["block_size"]+1] for i in starts])
        return x.to(device),y.to(device)
    @torch.no_grad()
    def estimate():
        model.eval(); results={}
        for s in ("train","val"):
            vals=[]
            for _ in range(cfg["eval_batches"]):
                x,y=batch(s); _,loss=model(x,y); vals.append(loss.item())
            results[s]=sum(vals)/len(vals)
        model.train(); return results
    model.train()
    while step<cfg["max_steps"]:
        x,y=batch("train"); _,loss=model(x,y)
        optimizer.zero_grad(set_to_none=True); loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.0)
        optimizer.step(); step+=1
        if step%cfg["eval_interval"]==0 or step==1:
            metrics=estimate(); msg=f"{step} train={metrics['train']:.4f} val={metrics['val']:.4f}"
            print(msg); log.open("a",encoding="utf-8").write(msg+"\n")
        if step%cfg["save_interval"]==0 or step==cfg["max_steps"]:
            state={"step":step,"model":model.state_dict(),"optimizer":optimizer.state_dict(),"config":cfg}
            torch.save(state,latest); torch.save(state,ckptdir/f"step_{step}.pt")
    print("EntraÃ®nement terminÃ©.")
if __name__=="__main__": main()

