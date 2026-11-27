"""
Simple fine-tuning on campus FAQ - no datasets library.
Stage 2 fine-tuning from Cornell checkpoint.
"""

import json
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, get_linear_schedule_with_warmup
from torch.optim import AdamW
from peft import PeftModel, LoraConfig, get_peft_model
from torch.utils.data import DataLoader, Dataset
import os
from tqdm import tqdm
import time

print("="*70)
print("CAMPUS FAQ FINE-TUNING (Stage 2 - Simple)")
print("="*70)

# Configuration
BASE_MODEL = "microsoft/DialoGPT-small"
CORNELL_CHECKPOINT = "models/cornell_lora_v3/best_checkpoint"
OUTPUT_DIR = "models/campus_lora_stage2"
TRAIN_FILE = "datasets/campus_faq_train.json"
VAL_FILE = "datasets/campus_faq_val.json"

EPOCHS = 10
BATCH_SIZE = 2
GRAD_ACCUM = 4
LR = 2e-4
MAX_LENGTH = 128

# GPU check
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Device: {device}")
if device == "cuda":
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")

# Load data
print(f"\nLoading data...")
with open(TRAIN_FILE, "r", encoding="utf-8") as f:
    train_data = json.load(f)
with open(VAL_FILE, "r", encoding="utf-8") as f:
    val_data = json.load(f)

print(f"Training: {len(train_data)} examples")
print(f"Validation: {len(val_data)} examples")

# Load models
print(f"\nLoading models...")
tokenizer = AutoTokenizer.from_pretrained(CORNELL_CHECKPOINT)
tokenizer.pad_token = tokenizer.eos_token

base_model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    device_map="auto" if device == "cuda" else None,
    torch_dtype=torch.float16 if device == "cuda" else torch.float32,
    low_cpu_mem_usage=True
)

# Load Cornell LoRA and merge
print(f"Loading Cornell LoRA...")
model = PeftModel.from_pretrained(base_model, CORNELL_CHECKPOINT)
print(f"Merging Cornell weights...")
model = model.merge_and_unload()

# Add new LoRA for campus
print(f"Adding campus LoRA...")
campus_lora_config = LoraConfig(
    r=4,
    lora_alpha=8,
    target_modules=["c_attn", "c_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, campus_lora_config)
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
all_params = sum(p.numel() for p in model.parameters())
print(f"Trainable: {trainable_params:,} / {all_params:,} ({trainable_params/all_params*100:.4f}%)")

# Dataset class
class CampusFAQDataset(Dataset):
    def __init__(self, data, tokenizer, max_length):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        # Format: Q<eos>A<eos>
        text = f"{item['question']}{self.tokenizer.eos_token}{item['answer']}{self.tokenizer.eos_token}"
        
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            truncation=True,
            padding="max_length",
            return_tensors="pt"
        )
        
        input_ids = encoding["input_ids"].squeeze()
        attention_mask = encoding["attention_mask"].squeeze()
        labels = input_ids.clone()
        
        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }

# Create datasets and dataloaders
train_dataset = CampusFAQDataset(train_data, tokenizer, MAX_LENGTH)
val_dataset = CampusFAQDataset(val_data, tokenizer, MAX_LENGTH)

train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE)

# Optimizer and scheduler
optimizer = AdamW(model.parameters(), lr=LR)
total_steps = len(train_loader) // GRAD_ACCUM * EPOCHS
scheduler = get_linear_schedule_with_warmup(
    optimizer,
    num_warmup_steps=10,
    num_training_steps=total_steps
)

# Training loop
print(f"\n{'='*70}")
print(f"TRAINING")
print(f"{'='*70}")
print(f"Epochs: {EPOCHS}")
print(f"Batch size: {BATCH_SIZE} (effective: {BATCH_SIZE * GRAD_ACCUM})")
print(f"Learning rate: {LR}")
print(f"Steps per epoch: {len(train_loader)}")
print(f"Total steps: {total_steps}")
print(f"{'='*70}\n")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(f"{OUTPUT_DIR}/metrics", exist_ok=True)

best_val_loss = float('inf')
training_history = []

model.train()

for epoch in range(EPOCHS):
    epoch_start = time.time()
    train_loss = 0
    optimizer.zero_grad()
    
    pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{EPOCHS}")
    for step, batch in enumerate(pbar):
        input_ids = batch["input_ids"].to(device)
        attention_mask = batch["attention_mask"].to(device)
        labels = batch["labels"].to(device)
        
        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels
        )
        
        loss = outputs.loss / GRAD_ACCUM
        loss.backward()
        
        train_loss += loss.item() * GRAD_ACCUM
        
        if (step + 1) % GRAD_ACCUM == 0:
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
        
        pbar.set_postfix({"loss": f"{loss.item() * GRAD_ACCUM:.4f}"})
    
    avg_train_loss = train_loss / len(train_loader)
    
    # Validation
    model.eval()
    val_loss = 0
    with torch.no_grad():
        for batch in val_loader:
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)
            
            outputs = model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                labels=labels
            )
            
            val_loss += outputs.loss.item()
    
    avg_val_loss = val_loss / len(val_loader)
    model.train()
    
    epoch_time = time.time() - epoch_start
    
    print(f"\nEpoch {epoch+1}/{EPOCHS}:")
    print(f"  Train Loss: {avg_train_loss:.4f}")
    print(f"  Val Loss: {avg_val_loss:.4f}")
    print(f"  Time: {epoch_time:.2f}s")
    
    training_history.append({
        "epoch": epoch + 1,
        "train_loss": avg_train_loss,
        "val_loss": avg_val_loss,
        "time": epoch_time
    })
    
    # Save best model
    if avg_val_loss < best_val_loss:
        best_val_loss = avg_val_loss
        best_checkpoint_dir = f"{OUTPUT_DIR}/best_checkpoint"
        os.makedirs(best_checkpoint_dir, exist_ok=True)
        model.save_pretrained(best_checkpoint_dir)
        tokenizer.save_pretrained(best_checkpoint_dir)
        print(f"  ✅ Saved best model (val_loss: {best_val_loss:.4f})")

# Save training history
with open(f"{OUTPUT_DIR}/training_history.json", "w") as f:
    json.dump(training_history, f, indent=2)

print(f"\n{'='*70}")
print(f"TRAINING COMPLETE!")
print(f"{'='*70}")
print(f"Best Val Loss: {best_val_loss:.4f}")
print(f"Checkpoint: {OUTPUT_DIR}/best_checkpoint")
print(f"Training history: {OUTPUT_DIR}/training_history.json")
