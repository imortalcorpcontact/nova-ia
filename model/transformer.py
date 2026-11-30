"""Transformer causal compact, implémenté avec PyTorch."""
import torch
from torch import nn
from torch.nn import functional as F

class CausalSelfAttention(nn.Module):
    def __init__(self, n_embd, n_head, block_size, dropout):
        super().__init__()
        self.attn = nn.MultiheadAttention(n_embd, n_head, dropout=dropout, batch_first=True)
        self.register_buffer("mask", torch.triu(torch.ones(block_size, block_size), diagonal=1).bool())
    def forward(self, x):
        t = x.size(1)
        y, _ = self.attn(x, x, x, attn_mask=self.mask[:t,:t], need_weights=False)
        return y

class Block(nn.Module):
    def __init__(self, n_embd, n_head, block_size, dropout):
        super().__init__()
        self.ln1 = nn.LayerNorm(n_embd)
        self.attn = CausalSelfAttention(n_embd,n_head,block_size,dropout)
        self.ln2 = nn.LayerNorm(n_embd)
        self.mlp = nn.Sequential(nn.Linear(n_embd,4*n_embd), nn.GELU(),
                                 nn.Linear(4*n_embd,n_embd), nn.Dropout(dropout))
        self.drop = nn.Dropout(dropout)
    def forward(self,x):
        x = x + self.drop(self.attn(self.ln1(x)))
        x = x + self.mlp(self.ln2(x))
        return x

class NovaTransformer(nn.Module):
    def __init__(self, vocab_size=256, block_size=256, n_layer=4, n_head=4, n_embd=256, dropout=0.1):
        super().__init__()
        self.block_size=block_size
        self.token_emb=nn.Embedding(vocab_size,n_embd)
        self.pos_emb=nn.Embedding(block_size,n_embd)
        self.blocks=nn.Sequential(*[Block(n_embd,n_head,block_size,dropout) for _ in range(n_layer)])
        self.ln_f=nn.LayerNorm(n_embd)
        self.head=nn.Linear(n_embd,vocab_size,bias=False)
        self.head.weight=self.token_emb.weight
        self.apply(self._init_weights)
    def _init_weights(self,m):
        if isinstance(m,nn.Linear):
            nn.init.normal_(m.weight,mean=0.0,std=0.02)
            if m.bias is not None: nn.init.zeros_(m.bias)
        elif isinstance(m,nn.Embedding):
            nn.init.normal_(m.weight,mean=0.0,std=0.02)
    def forward(self, idx, targets=None):
        b,t=idx.shape
        if t>self.block_size: raise ValueError("Séquence plus longue que block_size")
        x=self.token_emb(idx)+self.pos_emb(torch.arange(t,device=idx.device))
        x=self.ln_f(self.blocks(x))
        logits=self.head(x)
        loss=None
        if targets is not None:
            loss=F.cross_entropy(logits.reshape(-1,logits.size(-1)),targets.reshape(-1))
        return logits,loss
    @torch.no_grad()
    def generate(self,idx,max_new_tokens,temperature=1.0,top_k=None):
        for _ in range(max_new_tokens):
            idx_cond=idx[:,-self.block_size:]
            logits,_=self(idx_cond)
            logits=logits[:,-1,:]/max(temperature,1e-5)
            if top_k:
                values,_=torch.topk(logits,min(top_k,logits.size(-1)))
                logits[logits<values[:,-1,None]]=float("-inf")
            probs=F.softmax(logits,dim=-1)
            next_token=torch.multinomial(probs,num_samples=1)
            idx=torch.cat((idx,next_token),dim=1)
        return idx
