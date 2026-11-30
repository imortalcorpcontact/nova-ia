"""Nova IA console + COMMAND-9, compatible avec le Transformer du projet."""
import json, os
from pathlib import Path
import torch
from command9 import Command9Listener
from model.transformer import NovaTransformer
from tokenizer.byte_tokenizer import ByteTokenizer
ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/'config/config.json').read_text(encoding='utf-8'))
MODES={1:('CHAT','Réponds naturellement et clairement.'),2:('RECHERCHE','Aide à rechercher. Ne prétends pas accéder au web si aucun outil web n’est connecté.'),3:('MEMOIRE','Mode notes locales.'),4:('IMAGE','Mode image: moteur non encore intégré.'),5:('CODE','Assistant de programmation.'),6:('VOIX','Mode vocal: moteur non encore intégré.'),7:('ANALYSE','Analyse méthodiquement.'),8:('OUTILS','Présente les outils locaux disponibles.'),9:('PERSONNALISE','Réponds à la demande personnalisée de l’utilisateur.')}
class Backend:
 def __init__(self):
  self.model=None; self.device='cuda' if torch.cuda.is_available() else 'cpu'; self.path=ROOT/CFG['checkpoint_dir']/'latest.pt'
  if self.path.exists():
   try:
    s=torch.load(self.path,map_location=self.device,weights_only=False); c=s.get('config',CFG)
    self.model=NovaTransformer(c['vocab_size'],c['block_size'],c['n_layer'],c['n_head'],c['n_embd'],c['dropout']).to(self.device); self.model.load_state_dict(s['model']); self.model.eval(); self.config=c; print('[IA] Checkpoint chargé:',self.path)
   except Exception as e: print('[IA] Chargement impossible:',e)
  else: print('[IA] Aucun checkpoint entraîné trouvé. COMMAND-9 fonctionne, mais réponses IA désactivées tant que le modèle n’est pas entraîné.')
 def answer(self,prompt,instruction):
  if self.model is None: return '[MOTEUR NON ENTRAÎNÉ] Ajoute un corpus et entraîne Nova IA avant la génération.'
  tok=ByteTokenizer(); ids=tok.encode('Instruction: '+instruction+'\nUtilisateur: '+prompt+'\nNova:') or [32]
  x=torch.tensor([ids],dtype=torch.long,device=self.device)
  with torch.no_grad(): y=self.model.generate(x,160,temperature=.8,top_k=40)
  return tok.decode(y[0].tolist()[len(ids):]).strip()
class NovaApp:
 def __init__(self):
  self.backend=Backend(); self.mode=1; self.notesfile=ROOT/'nova_memory.json'; self.notes=self.load_notes(); self.listener=None
 def load_notes(self):
  try:return json.loads(self.notesfile.read_text(encoding='utf-8')) if self.notesfile.exists() else []
  except:return []
 def save_notes(self):self.notesfile.write_text(json.dumps(self.notes,ensure_ascii=False,indent=2),encoding='utf-8')
 def button(self,n):
  if n in MODES:
   self.mode=n; print(f'\n[COMMAND-9] Mode {n} : {MODES[n][0]}')
   if n==8: print('Commandes: /mode 1..9, /quit; mémoire locale (3); génération (1,2,5,7,9)')
  else: print('[COMMAND-9] Bouton invalide:',n)
 def handle(self,text):
  t=text.strip(); low=t.lower()
  if not t:return
  if self.mode==3:
   if low.startswith(('mémorise:','memorise:','retenir:')):
    note=t.split(':',1)[1].strip()
    if note:self.notes.append(note); self.save_notes(); print('[Nova] Note enregistrée.')
   elif low in ('rappelle','rappelle-moi','mes notes','mémoire','memoire'):
    print('\n'.join(f'{i}. {v}' for i,v in enumerate(self.notes,1)) if self.notes else 'Aucune note.')
   else: print('Écris « mémorise: texte » ou « rappelle ».')
   return
  if self.mode in (4,6): print(MODES[self.mode][1]); return
  if self.mode==8: print('Nova IA: modes 1 à 9 via boutons ou /mode. Notes: mode 3.'); return
  print('\n[NOVA IA]',self.backend.answer(t,MODES[self.mode][1]))
 def run(self):
  print('=== NOVA IA + COMMAND-9 ===\n1 Chat | 2 Recherche assistée | 3 Mémoire | 4 Image | 5 Code | 6 Voix | 7 Analyse | 8 Outils | 9 Perso')
  try:self.listener=Command9Listener(self.button); self.listener.start()
  except Exception as e:print('[COMMAND-9] Non connecté:',e,'— clavier toujours utilisable.')
  try:
   while True:
    try:t=input(f'[{MODES[self.mode][0]}] Vous: ')
    except EOFError:break
    if t.strip().lower() in ('/quit','/exit'):break
    if t.startswith('/mode '):
     try:self.button(int(t.split()[1]))
     except:print('Syntaxe: /mode 1 à 9')
     continue
    self.handle(t)
  except KeyboardInterrupt:pass
  finally:
   if self.listener:self.listener.stop()
   print('Nova IA arrêtée.')
if __name__=='__main__':NovaApp().run()
