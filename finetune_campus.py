"""
Fine-tune the existing Cornell LoRA checkpoint on campus FAQ data.
This is a second-stage fine-tuning to adapt the conversational model to campus Q&A.
"""

import json
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer
from peft import PeftModel, LoraConfig, get_peft_model, prepare_model_for_kbit_training
from datasets import Dataset
import os

print("="*70)
print("CAMPUS FAQ FINE-TUNING (Stage 2)")
print("="*70)
print("Stage 1: Cornell Movie-Dialogs (conversational)")
print("Stage 2: Campus FAQ (domain adaptation)")
print("="*70)

# Configuration
BASE_MODEL = "microsoft/DialoGPT-small"
CORNELL_CHECKPOINT = "models/cornell_lora_v3/best_checkpoint"
OUTPUT_DIR = "models/campus_lora_stage2"
TRAIN_FILE = "datasets/campus_faq_train.json"
VAL_FILE = "datasets/campus_faq_val.json"

# GPU check
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"\n🖥️  Device: {device}")
if device == "cuda":
    print(f"   GPU: {torch.cuda.get_device_name(0)}")
    print(f"   Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")

# Load data
print(f"\n📂 Loading campus FAQ data...")
with open(TRAIN_FILE, "r", encoding="utf-8") as f:
    train_data = json.load(f)
with open(VAL_FILE, "r", encoding="utf-8") as f:
    val_data = json.load(f)

print(f"   Training: {len(train_data)} examples")
print(f"   Validation: {len(val_data)} examples")

# Load tokenizer
print(f"\n🔤 Loading tokenizer from {CORNELL_CHECKPOINT}...")
tokenizer = AutoTokenizer.from_pretrained(CORNELL_CHECKPOINT)
tokenizer.pad_token = tokenizer.eos_token

# Prepare datasets
def format_dialogue(question, answer):
    """Format as DialoGPT dialogue: Q<eos>A<eos>"""
    return f"{question}{tokenizer.eos_token}{answer}{tokenizer.eos_token}"

def tokenize_function(examples):
    """Tokenize and prepare labels for causal LM"""
    texts = [format_dialogue(ex["question"], ex["answer"]) for ex in examples]
    tokenized = tokenizer(
        texts,
        truncation=True,
        max_length=128,  # Shorter for campus FAQs
        padding="max_length",
        return_tensors=None
    )
    # For causal LM, labels are the same as input_ids
    tokenized["labels"] = tokenized["input_ids"].copy()
    return tokenized

print(f"\n🔄 Tokenizing data...")
train_dataset = Dataset.from_list(train_data)
val_dataset = Dataset.from_list(val_data)

tokenized_train = train_dataset.map(
    lambda x: tokenize_function([x]),
    remove_columns=train_dataset.column_names,
    batched=False
)
tokenized_val = val_dataset.map(
    lambda x: tokenize_function([x]),
    remove_columns=val_dataset.column_names,
    batched=False
)

print(f"✅ Tokenization complete")

# Load base model + Cornell LoRA
print(f"\n📥 Loading base model: {BASE_MODEL}...")
base_model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    device_map="auto" if device == "cuda" else None,
    torch_dtype=torch.float16 if device == "cuda" else torch.float32,
    low_cpu_mem_usage=True
)

print(f"📥 Loading Cornell LoRA checkpoint: {CORNELL_CHECKPOINT}...")
model = PeftModel.from_pretrained(base_model, CORNELL_CHECKPOINT)

# Merge Cornell LoRA weights into base model for continued training
print(f"🔗 Merging Cornell LoRA weights...")
model = model.merge_and_unload()

# Prepare for new LoRA training
print(f"🔧 Preparing model for campus LoRA training...")
model = prepare_model_for_kbit_training(model)

# New LoRA config for campus stage (smaller, focused)
campus_lora_config = LoraConfig(
    r=4,  # Same rank as Cornell
    lora_alpha=8,
    target_modules=["c_attn", "c_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, campus_lora_config)
model.print_trainable_parameters()

# Training arguments (conservative for small dataset + 2GB GPU)
training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=5,  # More epochs OK for small dataset
    per_device_train_batch_size=4,
    per_device_eval_batch_size=4,
    gradient_accumulation_steps=2,  # Effective batch size = 8
    learning_rate=2e-4,  # Slightly higher for adaptation
    warmup_steps=10,
    logging_steps=5,
    eval_strategy="epoch",
    save_strategy="epoch",
    save_total_limit=2,
    load_best_model_at_end=True,
    metric_for_best_model="loss",
    fp16=device == "cuda",
    report_to="none",
    remove_unused_columns=False,
)

# Data collator
def collate_fn(batch):
    """Custom collator for causal LM"""
    input_ids = torch.tensor([item["input_ids"] for item in batch])
    attention_mask = torch.tensor([item["attention_mask"] for item in batch])
    labels = torch.tensor([item["labels"] for item in batch])
    return {
        "input_ids": input_ids,
        "attention_mask": attention_mask,
        "labels": labels
    }

# Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_train,
    eval_dataset=tokenized_val,
    data_collator=collate_fn,
)

print(f"\n{'='*70}")
print(f"STARTING CAMPUS FAQ FINE-TUNING")
print(f"{'='*70}")
print(f"Dataset: {len(train_data)} train, {len(val_data)} val")
print(f"Epochs: {training_args.num_train_epochs}")
print(f"Batch size: {training_args.per_device_train_batch_size} (effective: {training_args.per_device_train_batch_size * training_args.gradient_accumulation_steps})")
print(f"Learning rate: {training_args.learning_rate}")
print(f"{'='*70}\n")

# Train
trainer.train()

# Save best model
best_checkpoint_dir = os.path.join(OUTPUT_DIR, "best_checkpoint")
print(f"\n💾 Saving best model to {best_checkpoint_dir}...")
trainer.model.save_pretrained(best_checkpoint_dir)
tokenizer.save_pretrained(best_checkpoint_dir)

print(f"\n{'='*70}")
print(f"TRAINING COMPLETE!")
print(f"{'='*70}")
print(f"✅ Checkpoint saved: {best_checkpoint_dir}")
print(f"✅ Training history saved: {OUTPUT_DIR}")
print(f"\nNext step: Run evaluation to compare with original")
