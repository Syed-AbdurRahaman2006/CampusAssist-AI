"""Fine-tune DialoGPT-small with LoRA on SMU FAQ dataset."""
import json
import time
import os
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, PeftModel
from torch.utils.data import Dataset

print("=" * 80)
print("SMU FAQ LORA FINE-TUNING")
print("=" * 80)

# Check device
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"\n🔧 Device: {device}")

if device == "cuda":
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"CUDA Version: {torch.version.cuda}")
    print(f"Initial GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
else:
    print("⚠️ WARNING: CUDA not available, using CPU (will be slower)")

# Configuration
BASE_MODEL = "microsoft/DialoGPT-small"
OUTPUT_DIR = "models/smu_faq_lora"
TRAIN_DATA = "datasets/smu_faq/processed/train.json"
VAL_DATA = "datasets/smu_faq/processed/val.json"

# Resource-efficient settings for 2GB GPU
MAX_LENGTH = 256  # Shorter sequences for memory
BATCH_SIZE = 1    # Small batch size
GRADIENT_ACCUM = 8  # Accumulate gradients to simulate larger batch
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
print(f"Gradient accumulation steps: {GRADIENT_ACCUM}")
print(f"Effective batch size: {BATCH_SIZE * GRADIENT_ACCUM}")
print(f"Epochs: {EPOCHS}")
print(f"Learning rate: {LEARNING_RATE}")
print(f"LoRA rank: {LORA_R}")
print(f"LoRA alpha: {LORA_ALPHA}")
print(f"LoRA dropout: {LORA_DROPOUT}")

# Load data
print("\n" + "=" * 80)
print("LOADING DATA")
print("=" * 80)

with open(TRAIN_DATA, 'r', encoding='utf-8') as f:
    train_data = json.load(f)

with open(VAL_DATA, 'r', encoding='utf-8') as f:
    val_data = json.load(f)

print(f"✅ Training examples: {len(train_data)}")
print(f"✅ Validation examples: {len(val_data)}")

# Load tokenizer
print("\n" + "=" * 80)
print("LOADING TOKENIZER")
print("=" * 80)

tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
tokenizer.pad_token = tokenizer.eos_token
print(f"✅ Tokenizer loaded")
print(f"Vocab size: {len(tokenizer)}")
print(f"PAD token: {tokenizer.pad_token}")
print(f"EOS token: {tokenizer.eos_token}")

# Custom dataset
class ConversationDataset(Dataset):
    def __init__(self, data, tokenizer, max_length):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        conversation = self.data[idx]['conversation']
        
        # Tokenize
        encoding = self.tokenizer(
            conversation,
            truncation=True,
            max_length=self.max_length,
            padding='max_length',
            return_tensors='pt'
        )
        
        input_ids = encoding['input_ids'].squeeze()
        attention_mask = encoding['attention_mask'].squeeze()
        
        # Labels are same as input_ids for causal LM
        labels = input_ids.clone()
        # Set padding tokens to -100 so they're ignored in loss
        labels[labels == self.tokenizer.pad_token_id] = -100
        
        return {
            'input_ids': input_ids,
            'attention_mask': attention_mask,
            'labels': labels
        }

print("\n" + "=" * 80)
print("PREPARING DATASETS")
print("=" * 80)

train_dataset = ConversationDataset(train_data, tokenizer, MAX_LENGTH)
val_dataset = ConversationDataset(val_data, tokenizer, MAX_LENGTH)

print(f"✅ Train dataset: {len(train_dataset)} examples")
print(f"✅ Val dataset: {len(val_dataset)} examples")

# Load base model
print("\n" + "=" * 80)
print("LOADING BASE MODEL")
print("=" * 80)

start_time = time.time()
model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    torch_dtype=torch.float32,  # Use float32 for compatibility
    device_map={"": device}
)
load_time = time.time() - start_time

print(f"✅ Base model loaded in {load_time:.1f}s")
print(f"Model parameters: {model.num_parameters() / 1e6:.1f}M")

if device == "cuda":
    print(f"GPU Memory after model load: {torch.cuda.memory_allocated() / 1024**3:.2f} GB")

# Apply LoRA
print("\n" + "=" * 80)
print("APPLYING LORA")
print("=" * 80)

lora_config = LoraConfig(
    r=LORA_R,
    lora_alpha=LORA_ALPHA,
    target_modules=["c_attn"],  # DialoGPT attention modules
    lora_dropout=LORA_DROPOUT,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

if device == "cuda":
    print(f"GPU Memory after LoRA: {torch.cuda.memory_allocated() / 1024**3:.2f} GB")

# Training arguments
os.makedirs(OUTPUT_DIR, exist_ok=True)

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=EPOCHS,
    per_device_train_batch_size=BATCH_SIZE,
    per_device_eval_batch_size=BATCH_SIZE,
    gradient_accumulation_steps=GRADIENT_ACCUM,
    learning_rate=LEARNING_RATE,
    weight_decay=0.01,
    logging_dir=f"{OUTPUT_DIR}/logs",
    logging_steps=10,
    eval_strategy="epoch",
    save_strategy="epoch",
    save_total_limit=2,
    load_best_model_at_end=True,
    metric_for_best_model="eval_loss",
    greater_is_better=False,
    fp16=device == "cuda",  # Use mixed precision on GPU
    dataloader_num_workers=0,
    remove_unused_columns=False,
    report_to="none"
)

# Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    tokenizer=tokenizer
)

print("\n" + "=" * 80)
print("STARTING TRAINING")
print("=" * 80)
print(f"Start time: {time.strftime('%Y-%m-%d %H:%M:%S')}")

training_start = time.time()

try:
    # Train
    train_result = trainer.train()
    training_time = time.time() - training_start
    
    print("\n" + "=" * 80)
    print("TRAINING COMPLETE")
    print("=" * 80)
    print(f"✅ Training time: {training_time / 60:.1f} minutes")
    print(f"✅ Final train loss: {train_result.training_loss:.4f}")
    
    # Final evaluation
    print("\n" + "=" * 80)
    print("FINAL EVALUATION")
    print("=" * 80)
    
    eval_result = trainer.evaluate()
    print(f"✅ Validation loss: {eval_result['eval_loss']:.4f}")
    
    # Save model
    print("\n" + "=" * 80)
    print("SAVING MODEL")
    print("=" * 80)
    
    # Save LoRA adapter
    model.save_pretrained(f"{OUTPUT_DIR}/best_checkpoint")
    tokenizer.save_pretrained(f"{OUTPUT_DIR}/best_checkpoint")
    
    print(f"✅ Model saved to: {OUTPUT_DIR}/best_checkpoint")
    
    # Save training metadata
    metadata = f"""# SMU FAQ LoRA Training Results

## Training Configuration
- Base model: {BASE_MODEL}
- Dataset: SMU University FAQ (250 records, 200 train / 50 val)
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
- Trainable parameters: {model.get_nb_trainable_parameters()}

## Training Results
- Device: {device}
- Training time: {training_time / 60:.1f} minutes
- Final train loss: {train_result.training_loss:.4f}
- Final validation loss: {eval_result['eval_loss']:.4f}

## Model Location
{OUTPUT_DIR}/best_checkpoint

## Training Date
{time.strftime('%Y-%m-%d %H:%M:%S')}

## Important Notice
This model was fine-tuned on Saint Mary's University (Canada) FAQ data. The answers are specific to that institution and should NOT be presented as verified information about our institution. All responses must include appropriate disclaimers.
"""
    
    with open(f"{OUTPUT_DIR}/TRAINING_RESULTS.md", 'w', encoding='utf-8') as f:
        f.write(metadata)
    
    print(f"✅ Training metadata saved")
    
    if device == "cuda":
        print(f"\nFinal GPU Memory: {torch.cuda.memory_allocated() / 1024**3:.2f} GB")
        print(f"Peak GPU Memory: {torch.cuda.max_memory_allocated() / 1024**3:.2f} GB")
    
    print("\n" + "=" * 80)
    print("SUCCESS!")
    print("=" * 80)
    print(f"✅ SMU FAQ LoRA model trained successfully")
    print(f"✅ Checkpoint: {OUTPUT_DIR}/best_checkpoint")
    print(f"✅ Training time: {training_time / 60:.1f} minutes")
    print(f"✅ Validation loss: {eval_result['eval_loss']:.4f}")
    
except Exception as e:
    print("\n" + "=" * 80)
    print("TRAINING FAILED")
    print("=" * 80)
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    
    if device == "cuda":
        print(f"\nGPU Memory at failure: {torch.cuda.memory_allocated() / 1024**3:.2f} GB")
