"""
LoRA V3 Training Script - 100 Examples, 5 Epochs with Validation
================================================================
"""

import json
import random
from pathlib import Path
from datetime import datetime

import torch
from torch.optim import AdamW
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model

# Configuration
MODEL_NAME = "microsoft/DialoGPT-small"
TRAIN_DATA_PATH = Path("datasets/cornell/train.jsonl")
VAL_DATA_PATH = Path("datasets/cornell/validation.jsonl")
OUTPUT_DIR = Path("models/cornell_lora_v3")
BEST_CHECKPOINT_DIR = OUTPUT_DIR / "best_checkpoint"
METRICS_DIR = OUTPUT_DIR / "metrics"

NUM_TRAIN_EXAMPLES = 100
NUM_VAL_EXAMPLES = 50
NUM_EPOCHS = 5
MAX_LENGTH = 64
LEARNING_RATE = 1e-4
ACCUMULATION_STEPS = 2
RANDOM_SEED = 42
VAL_RANDOM_SEED = 123

LORA_CONFIG = {
    "task_type": "CAUSAL_LM",
    "r": 4,
    "lora_alpha": 8,
    "lora_dropout": 0.05,
    "target_modules": ["c_attn", "c_proj"],
}

print("="*70)
print("LoRA V3 Training - 100 Examples, 5 Epochs")
print("="*70)

# Set random seeds
random.seed(RANDOM_SEED)
torch.manual_seed(RANDOM_SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(RANDOM_SEED)

if not torch.cuda.is_available():
    raise RuntimeError("CUDA is not available")

device = torch.device("cuda")
print(f"\nGPU: {torch.cuda.get_device_name(0)}")

# Load training data
print(f"\nLoading training data from {TRAIN_DATA_PATH}")
all_train = []
with TRAIN_DATA_PATH.open("r", encoding="utf-8") as f:
    for line_num, line in enumerate(f, start=1):
        try:
            item = json.loads(line)
            if item.get("input", "").strip() and item.get("response", "").strip():
                all_train.append({
                    "input": item["input"].strip(),
                    "response": item["response"].strip(),
                    "line_num": line_num
                })
        except:
            continue

random.seed(RANDOM_SEED)
train_examples = random.sample(all_train, NUM_TRAIN_EXAMPLES)
train_examples.sort(key=lambda x: x["line_num"])
print(f"Selected {len(train_examples)} training examples")

# Load validation data
print(f"\nLoading validation data from {VAL_DATA_PATH}")
all_val = []
with VAL_DATA_PATH.open("r", encoding="utf-8") as f:
    for line_num, line in enumerate(f, start=1):
        try:
            item = json.loads(line)
            if item.get("input", "").strip() and item.get("response", "").strip():
                all_val.append({
                    "input": item["input"].strip(),
                    "response": item["response"].strip(),
                    "line_num": line_num
                })
        except:
            continue

random.seed(VAL_RANDOM_SEED)
val_examples = random.sample(all_val, min(NUM_VAL_EXAMPLES, len(all_val)))
val_examples.sort(key=lambda x: x["line_num"])
print(f"Selected {len(val_examples)} validation examples")

# Check overlap
train_lines = set(ex["line_num"] for ex in train_examples)
val_lines = set(ex["line_num"] for ex in val_examples)
train_content = set((ex["input"], ex["response"]) for ex in train_examples)
val_content = set((ex["input"], ex["response"]) for ex in val_examples)

if train_lines & val_lines:
    raise RuntimeError("Line number overlap detected!")

content_overlap = train_content & val_content
if content_overlap:
    print(f"\nWarning: {len(content_overlap)} duplicate conversations found in train/val")
    print("(Acceptable if intentionally in both splits)")
else:
    print("Verified: No duplicate conversations between train/val")

# Load model
print(f"\nLoading tokenizer and model: {MODEL_NAME}")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
tokenizer.pad_token = tokenizer.eos_token

model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
model.config.pad_token_id = tokenizer.pad_token_id

lora_config = LoraConfig(**LORA_CONFIG)
model = get_peft_model(model, lora_config)
model.to(device)
model.print_trainable_parameters()

optimizer = AdamW((p for p in model.parameters() if p.requires_grad), lr=LEARNING_RATE)
optimizer.zero_grad(set_to_none=True)

# Metrics tracking
training_history = {"config": {}, "epochs": []}
best_val_loss = float('inf')
best_epoch = 0

# Validation function
def calculate_validation_loss(model, val_examples, tokenizer, device):
    model.eval()
    total_loss = 0.0
    num_tokens = 0
    num_evaluated = 0
    
    with torch.inference_mode():
        for item in val_examples:
            try:
                prompt_ids = tokenizer(
                    item["input"] + tokenizer.eos_token,
                    add_special_tokens=False,
                )["input_ids"]
                
                response_ids = tokenizer(
                    item["response"] + tokenizer.eos_token,
                    add_special_tokens=False,
                )["input_ids"]
                
                prompt_ids = prompt_ids[: MAX_LENGTH - 1]
                response_ids = response_ids[: MAX_LENGTH - len(prompt_ids)]
                
                if not response_ids:
                    continue
                
                input_ids = prompt_ids + response_ids
                labels = ([-100] * len(prompt_ids)) + response_ids
                
                input_tensor = torch.tensor([input_ids], dtype=torch.long, device=device)
                label_tensor = torch.tensor([labels], dtype=torch.long, device=device)
                attention_mask = torch.ones_like(input_tensor)
                
                outputs = model(
                    input_ids=input_tensor,
                    attention_mask=attention_mask,
                    labels=label_tensor,
                )
                
                loss = outputs.loss
                if torch.isfinite(loss):
                    total_loss += loss.item() * len(response_ids)
                    num_tokens += len(response_ids)
                    num_evaluated += 1
            except:
                continue
    
    model.train()
    
    if num_tokens == 0:
        return None, 0
    
    return total_loss / num_tokens, num_evaluated

# Training loop
print(f"\n{'='*70}")
print("Starting Training")
print(f"{'='*70}")

global_step = 0
start_time = datetime.now()

try:
    for epoch in range(1, NUM_EPOCHS + 1):
        print(f"\n{'='*70}")
        print(f"Epoch {epoch}/{NUM_EPOCHS}")
        print(f"{'='*70}")
        
        model.train()
        epoch_loss_sum = 0.0
        epoch_step_losses = []
        
        for local_step, item in enumerate(train_examples, start=1):
            global_step += 1
            
            prompt_ids = tokenizer(
                item["input"] + tokenizer.eos_token,
                add_special_tokens=False,
            )["input_ids"]

            response_ids = tokenizer(
                item["response"] + tokenizer.eos_token,
                add_special_tokens=False,
            )["input_ids"]

            prompt_ids = prompt_ids[: MAX_LENGTH - 1]
            response_ids = response_ids[: MAX_LENGTH - len(prompt_ids)]

            if not response_ids:
                continue

            input_ids = prompt_ids + response_ids
            labels = ([-100] * len(prompt_ids)) + response_ids

            input_tensor = torch.tensor([input_ids], dtype=torch.long, device=device)
            label_tensor = torch.tensor([labels], dtype=torch.long, device=device)
            attention_mask = torch.ones_like(input_tensor)

            result = model(
                input_ids=input_tensor,
                attention_mask=attention_mask,
                labels=label_tensor,
            )

            loss = result.loss
            
            if not torch.isfinite(loss):
                raise RuntimeError(f"Non-finite loss at epoch {epoch}, step {local_step}")

            normalized_loss = loss / ACCUMULATION_STEPS
            normalized_loss.backward()
            
            epoch_step_losses.append(loss.item())
            epoch_loss_sum += loss.item()

            if global_step % ACCUMULATION_STEPS == 0:
                optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                
                if local_step % 20 == 0:
                    print(f"  Step {local_step}/{len(train_examples)} - loss: {loss.item():.4f}")

        if global_step % ACCUMULATION_STEPS != 0:
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
        
        avg_train_loss = epoch_loss_sum / len(epoch_step_losses)
        
        print(f"\nEpoch {epoch} Training: avg_loss={avg_train_loss:.4f}")
        
        # Validation
        print(f"Running validation...")
        val_loss, num_val_evaluated = calculate_validation_loss(model, val_examples, tokenizer, device)
        
        if val_loss is None:
            print(f"  Warning: Validation failed")
            val_loss_display = "N/A"
        else:
            val_loss_display = f"{val_loss:.4f}"
            print(f"  Validation loss: {val_loss_display} ({num_val_evaluated} examples)")
        
        epoch_metrics = {
            "epoch": epoch,
            "avg_train_loss": round(avg_train_loss, 4),
            "val_loss": round(val_loss, 4) if val_loss is not None else None,
            "num_val_evaluated": num_val_evaluated,
        }
        training_history["epochs"].append(epoch_metrics)
        
        # Save best checkpoint
        if val_loss is not None and val_loss < best_val_loss:
            best_val_loss = val_loss
            best_epoch = epoch
            
            print(f"\n  ✓ New best! Saving checkpoint...")
            BEST_CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
            model.save_pretrained(BEST_CHECKPOINT_DIR)
            tokenizer.save_pretrained(BEST_CHECKPOINT_DIR)
            
            with (BEST_CHECKPOINT_DIR / "metadata.json").open("w") as f:
                json.dump({
                    "epoch": epoch,
                    "train_loss": round(avg_train_loss, 4),
                    "val_loss": round(val_loss, 4),
                }, f, indent=2)
        
        print(f"GPU memory: {torch.cuda.memory_allocated() / 1024**2:.1f} MB")

except torch.cuda.OutOfMemoryError as e:
    print(f"\nCUDA OUT OF MEMORY: {e}")
    print(f"Peak GPU: {torch.cuda.max_memory_allocated() / 1024**2:.1f} MB")
    raise
except RuntimeError as e:
    if "non-finite" in str(e).lower():
        print(f"\nTRAINING INSTABILITY: {e}")
        print(f"Best so far: Epoch {best_epoch}, Val Loss {best_val_loss:.4f}")
    raise
except KeyboardInterrupt:
    print(f"\nINTERRUPTED at epoch {epoch if 'epoch' in locals() else '?'}")
    if best_epoch > 0:
        print(f"Best: Epoch {best_epoch}, Val Loss {best_val_loss:.4f}")
    raise

# Save final model
print(f"\n{'='*70}")
print("Saving Results")
print(f"{'='*70}")

final_dir = OUTPUT_DIR / "final_model"
final_dir.mkdir(parents=True, exist_ok=True)
model.save_pretrained(final_dir)
tokenizer.save_pretrained(final_dir)
print(f"Final model saved to: {final_dir}")

# Save metrics
METRICS_DIR.mkdir(parents=True, exist_ok=True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
metrics_file = METRICS_DIR / f"training_metrics_{timestamp}.json"

training_history["summary"] = {
    "best_epoch": best_epoch,
    "best_val_loss": round(best_val_loss, 4) if best_val_loss != float('inf') else None,
    "final_train_loss": training_history["epochs"][-1]["avg_train_loss"],
    "final_val_loss": training_history["epochs"][-1]["val_loss"],
    "training_time": str(datetime.now() - start_time),
    "peak_gpu_mb": round(torch.cuda.max_memory_allocated() / 1024**2, 1),
}

with metrics_file.open("w") as f:
    json.dump(training_history, f, indent=2)

print(f"Metrics saved to: {metrics_file}")

# Summary
print(f"\n{'='*70}")
print("Training Complete")
print(f"{'='*70}")
print(f"\nBest Model: Epoch {best_epoch}, Val Loss {best_val_loss:.4f}")
print(f"Saved at: {BEST_CHECKPOINT_DIR}")
print(f"\nEpoch-by-Epoch:")
for em in training_history["epochs"]:
    val_str = f"{em['val_loss']:.4f}" if em['val_loss'] else "N/A"
    marker = " ← BEST" if em['epoch'] == best_epoch else ""
    print(f"  Epoch {em['epoch']}: Train={em['avg_train_loss']:.4f}, Val={val_str}{marker}")
print(f"\nTraining time: {training_history['summary']['training_time']}")
print(f"Peak GPU: {training_history['summary']['peak_gpu_mb']} MB")
print(f"{'='*70}")
