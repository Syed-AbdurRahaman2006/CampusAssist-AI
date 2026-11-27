"""Fine-tune DialoGPT-small with LoRA on SMU FAQ dataset - Manual training loop."""
import json
import time
import os
import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from tqdm import tqdm

print("=" * 80)
print("SMU FAQ LORA FINE-TUNING (Manual Training)")
print("=" * 80)

# Check device
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"\nDevice: {device}")

if device == "cuda":
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"CUDA Version: {torch.version.cuda}")
    mem_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"Total GPU Memory: {mem_gb:.2f} GB")
else:
    print("⚠️ WARNING: CUDA not available, using CPU (will be MUCH slower)")
    print("Training on CPU may take several hours. Consider using a GPU environment.")

# Configuration
BASE_MODEL = "microsoft/DialoGPT-small"
OUTPUT_DIR = "models/smu_faq_lora"
TRAIN_DATA = "datasets/smu_faq/processed/train.json"
VAL_DATA = "datasets/smu_faq/processed/val.json"

# Resource-efficient settings
MAX_LENGTH = 256
BATCH_SIZE = 1
GRADIENT_ACCUM = 8
EPOCHS = 3
LEARNING_RATE = 2e-4
LORA_R = 8
LORA_ALPHA = 16
LORA_DROPOUT = 0.1

print("\n" + "=" * 80)
print("CONFIGURATION")
print("=" * 80)
print(f"Base model: {BASE_MODEL}")
print(f"Max sequence length: {MAX_LENGTH}")
print(f"Batch size: {BATCH_SIZE}")
print(f"Gradient accumulation: {GRADIENT_ACCUM}")
print(f"Effective batch size: {BATCH_SIZE * GRADIENT_ACCUM}")
print(f"Epochs: {EPOCHS}")
print(f"Learning rate: {LEARNING_RATE}")
print(f"LoRA r: {LORA_R}, alpha: {LORA_ALPHA}, dropout: {LORA_DROPOUT}")

# Load data
print("\n" + "=" * 80)
print("LOADING DATA")
print("=" * 80)

with open(TRAIN_DATA, 'r', encoding='utf-8') as f:
    train_data = json.load(f)

with open(VAL_DATA, 'r', encoding='utf-8') as f:
    val_data = json.load(f)

print(f"[OK] Training examples: {len(train_data)}")
print(f"[OK] Validation examples: {len(val_data)}")

# Load tokenizer
print("\n" + "=" * 80)
print("LOADING TOKENIZER")
print("=" * 80)

tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
tokenizer.pad_token = tokenizer.eos_token
print(f"[OK] Tokenizer loaded (vocab size: {len(tokenizer)})")

# Dataset class
class ConversationDataset(Dataset):
    def __init__(self, data, tokenizer, max_length):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        conversation = self.data[idx]['conversation']
        
        encoding = self.tokenizer(
            conversation,
            truncation=True,
            max_length=self.max_length,
            padding='max_length',
            return_tensors='pt'
        )
        
        input_ids = encoding['input_ids'].squeeze()
        attention_mask = encoding['attention_mask'].squeeze()
        
        labels = input_ids.clone()
        labels[labels == self.tokenizer.pad_token_id] = -100
        
        return {
            'input_ids': input_ids,
            'attention_mask': attention_mask,
            'labels': labels
        }

# Prepare datasets
train_dataset = ConversationDataset(train_data, tokenizer, MAX_LENGTH)
val_dataset = ConversationDataset(val_data, tokenizer, MAX_LENGTH)

train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

print(f"[OK] Train batches: {len(train_loader)}")
print(f"[OK] Val batches: {len(val_loader)}")

# Load model
print("\n" + "=" * 80)
print("LOADING BASE MODEL")
print("=" * 80)

start_time = time.time()
model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    torch_dtype=torch.float32
)
load_time = time.time() - start_time

print(f"[OK] Model loaded in {load_time:.1f}s")
print(f"Parameters: {model.num_parameters() / 1e6:.1f}M")

# Apply LoRA
print("\n" + "=" * 80)
print("APPLYING LORA")
print("=" * 80)

lora_config = LoraConfig(
    r=LORA_R,
    lora_alpha=LORA_ALPHA,
    target_modules=["c_attn"],
    lora_dropout=LORA_DROPOUT,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, lora_config)
model.to(device)

trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
all_params = sum(p.numel() for p in model.parameters())
print(f"[OK] Trainable params: {trainable_params:,} ({100 * trainable_params / all_params:.2f}%)")

if device == "cuda":
    torch.cuda.empty_cache()
    print(f"GPU Memory after model load: {torch.cuda.memory_allocated() / 1024**3:.2f} GB")

# Optimizer
optimizer = AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=0.01)

# Training function
def train_epoch(model, loader, optimizer, device, accum_steps):
    model.train()
    total_loss = 0
    optimizer.zero_grad()
    
    pbar = tqdm(loader, desc="Training")
    for idx, batch in enumerate(pbar):
        input_ids = batch['input_ids'].to(device)
        attention_mask = batch['attention_mask'].to(device)
        labels = batch['labels'].to(device)
        
        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels
        )
        
        loss = outputs.loss / accum_steps
        loss.backward()
        
        if (idx + 1) % accum_steps == 0:
            optimizer.step()
            optimizer.zero_grad()
        
        total_loss += outputs.loss.item()
        pbar.set_postfix({'loss': f'{outputs.loss.item():.4f}'})
    
    return total_loss / len(loader)

# Validation function
def validate(model, loader, device):
    model.eval()
    total_loss = 0
    
    with torch.no_grad():
        for batch in tqdm(loader, desc="Validating"):
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            labels = batch['labels'].to(device)
            
            outputs = model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                labels=labels
            )
            
            total_loss += outputs.loss.item()
    
    return total_loss / len(loader)

# Training loop
print("\n" + "=" * 80)
print("STARTING TRAINING")
print("=" * 80)
print(f"Start time: {time.strftime('%Y-%m-%d %H:%M:%S')}")

os.makedirs(OUTPUT_DIR, exist_ok=True)

training_start = time.time()
best_val_loss = float('inf')
history = []

try:
    for epoch in range(EPOCHS):
        print(f"\n{'='*80}")
        print(f"EPOCH {epoch + 1}/{EPOCHS}")
        print(f"{'='*80}")
        
        epoch_start = time.time()
        
        # Train
        train_loss = train_epoch(model, train_loader, optimizer, device, GRADIENT_ACCUM)
        
        # Validate
        val_loss = validate(model, val_loader, device)
        
        epoch_time = time.time() - epoch_start
        
        print(f"\nEpoch {epoch + 1} Results:")
        print(f"  Train Loss: {train_loss:.4f}")
        print(f"  Val Loss: {val_loss:.4f}")
        print(f"  Time: {epoch_time / 60:.1f} minutes")
        
        history.append({
            'epoch': epoch + 1,
            'train_loss': train_loss,
            'val_loss': val_loss,
            'time_minutes': epoch_time / 60
        })
        
        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            print(f"  [NEW BEST] Val loss: {val_loss:.4f}")
            model.save_pretrained(f"{OUTPUT_DIR}/best_checkpoint")
            tokenizer.save_pretrained(f"{OUTPUT_DIR}/best_checkpoint")
        
        if device == "cuda":
            print(f"  GPU Memory: {torch.cuda.memory_allocated() / 1024**3:.2f} GB")
    
    training_time = time.time() - training_start
    
    print("\n" + "=" * 80)
    print("TRAINING COMPLETE")
    print("=" * 80)
    print(f"[OK] Total training time: {training_time / 60:.1f} minutes")
    print(f"[OK] Best validation loss: {best_val_loss:.4f}")
    print(f"[OK] Checkpoint saved: {OUTPUT_DIR}/best_checkpoint")
    
    # Save training history
    with open(f"{OUTPUT_DIR}/training_history.json", 'w') as f:
        json.dump(history, f, indent=2)
    
    # Save metadata
    metadata = f"""# SMU FAQ LoRA Training Results

## Configuration
- Base model: {BASE_MODEL}
- Dataset: SMU University FAQ (250 records total)
- Training examples: {len(train_data)}
- Validation examples: {len(val_data)}
- Max sequence length: {MAX_LENGTH}
- Batch size: {BATCH_SIZE}
- Gradient accumulation: {GRADIENT_ACCUM}
- Effective batch size: {BATCH_SIZE * GRADIENT_ACCUM}
- Epochs: {EPOCHS}
- Learning rate: {LEARNING_RATE}

## LoRA Configuration
- Rank (r): {LORA_R}
- Alpha: {LORA_ALPHA}
- Dropout: {LORA_DROPOUT}
- Target modules: c_attn
- Trainable parameters: {trainable_params:,} ({100 * trainable_params / all_params:.2f}% of total)

## Training Results
- Device: {device}
- Total training time: {training_time / 60:.1f} minutes
- Best validation loss: {best_val_loss:.4f}

## Training History
"""
    
    for h in history:
        metadata += f"\n### Epoch {h['epoch']}\n"
        metadata += f"- Train Loss: {h['train_loss']:.4f}\n"
        metadata += f"- Val Loss: {h['val_loss']:.4f}\n"
        metadata += f"- Time: {h['time_minutes']:.1f} minutes\n"
    
    metadata += f"""
## Model Location
{OUTPUT_DIR}/best_checkpoint

## Training Date
{time.strftime('%Y-%m-%d %H:%M:%S')}

## Dataset Source
- Source: https://huggingface.co/datasets/tootooba/SMU_FAQDataset
- Institution: Saint Mary's University, Halifax, Nova Scotia, Canada
- License: MIT License

## Important Notice
This model was fine-tuned on Saint Mary's University (Canada) FAQ data. The answers are specific to that institution and should NOT be presented as verified information about our institution. All responses must include appropriate disclaimers.
"""
    
    with open(f"{OUTPUT_DIR}/TRAINING_RESULTS.md", 'w', encoding='utf-8') as f:
        f.write(metadata)
    
    print(f"[OK] Metadata saved: {OUTPUT_DIR}/TRAINING_RESULTS.md")
    
    if device == "cuda":
        print(f"\nPeak GPU Memory: {torch.cuda.max_memory_allocated() / 1024**3:.2f} GB")
    
    print("\n" + "=" * 80)
    print("SUCCESS!")
    print("=" * 80)
    
except Exception as e:
    print("\n" + "=" * 80)
    print("TRAINING FAILED")
    print("=" * 80)
    print(f"[FAIL] Error: {e}")
    import traceback
    traceback.print_exc()
