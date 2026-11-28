from transformers import AutoTokenizer, GPT2LMHeadModel
import torch
import os

# 1. Charger le tokenizer depuis le checkpoint
checkpoint_path = "./results/checkpoint-6"
tokenizer = AutoTokenizer.from_pretrained(checkpoint_path)

# 2. Charger le modèle complet (GPT2LMHeadModel)
full_model = GPT2LMHeadModel.from_pretrained(checkpoint_path)

# 3. Charger les poids depuis model.safetensors
weight_file = os.path.join(checkpoint_path, "model.safetensors")

if os.path.exists(weight_file):
    from safetensors.torch import load_file
    trained_state_dict = load_file(weight_file)
    
    # Charger les poids directement dans le modèle complet
    full_model.load_state_dict(trained_state_dict, strict=False)
    print("Poids chargés avec succès.")
else:
    raise FileNotFoundError(f"Aucun fichier de poids trouvé dans {checkpoint_path}")

# Définir le token de padding
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

def generate_text(prompt, max_length=100, temperature=0.9, top_p=0.95, repetition_penalty=1.15):
    inputs = tokenizer(prompt, return_tensors="pt")
    
    outputs = full_model.generate(
        **inputs,
        max_length=max_length,
        do_sample=True,
        temperature=temperature,
        top_p=top_p,
        repetition_penalty=repetition_penalty,
        pad_token_id=tokenizer.eos_token_id,
        num_return_sequences=1,
        no_repeat_ngram_size=3,
        min_length=20,  # Force une longueur minimale pour éviter les phrases trop courtes
        max_new_tokens=50  # Limite le nombre de nouveaux tokens générés
    )
    
    generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return generated_text

# Exemple d'utilisation avec différents prompts
prompts = [
    "Le chat est",
    "Un jour,",
    "Dans la forêt,",
    "La pluie tombe"
]

for prompt in prompts:
    print(f"\nPrompt: {prompt}")
    print(generate_text(prompt))
    print("-" * 50)