"""Prepare SMU FAQ data for fine-tuning."""
import pandas as pd
import json
import os
import random

print("=" * 80)
print("PREPARING SMU FAQ TRAINING DATA")
print("=" * 80)

# Load original dataset
df = pd.read_csv("datasets/smu_faq/original_downloaded.csv")

print(f"\n✅ Loaded {len(df)} records")
print(f"Columns: {list(df.columns)}")

# Check data quality
print("\n" + "=" * 80)
print("DATA QUALITY CHECK")
print("=" * 80)

print(f"Missing values: {df.isnull().sum().sum()}")
print(f"Duplicate rows: {df.duplicated().sum()}")

# Check for empty answers
empty_answers = df[df['answer'].str.strip() == '']
print(f"Empty answers: {len(empty_answers)}")

# Check answer lengths
df['answer_length'] = df['answer'].str.len()
print(f"\nAnswer length statistics:")
print(df['answer_length'].describe())

# Some questions contain multiple questions separated by '?'
# We'll keep them as-is since they're all related to the same answer
df['num_questions'] = df['question'].str.count('\\?')
print(f"\nQuestions per record:")
print(df['num_questions'].value_counts().sort_index())

print("\n" + "=" * 80)
print("CREATING TRAINING EXAMPLES")
print("=" * 80)

# Format as conversational pairs
training_examples = []

for idx, row in df.iterrows():
    question = row['question'].strip()
    answer = row['answer'].strip()
    
    # Create conversational format
    # Format: User: <question>\nBot: <answer>
    example = {
        'question': question,
        'answer': answer,
        'conversation': f"User: {question}\nBot: {answer}"
    }
    training_examples.append(example)

print(f"✅ Created {len(training_examples)} training examples")

# Show sample
print("\nSample training example:")
print("Question:", training_examples[0]['question'][:100] + "...")
print("Answer:", training_examples[0]['answer'][:150] + "...")

print("\n" + "=" * 80)
print("TRAIN/VALIDATION SPLIT")
print("=" * 80)

# Split 80/20 for train/val
random.seed(42)
indices = list(range(len(training_examples)))
random.shuffle(indices)

split_idx = int(0.8 * len(training_examples))
train_indices = indices[:split_idx]
val_indices = indices[split_idx:]

train_examples = [training_examples[i] for i in train_indices]
val_examples = [training_examples[i] for i in val_indices]

print(f"Training examples: {len(train_examples)}")
print(f"Validation examples: {len(val_examples)}")

# Save datasets
output_dir = "datasets/smu_faq/processed"
os.makedirs(output_dir, exist_ok=True)

# Save as JSON for easy loading
train_path = os.path.join(output_dir, "train.json")
val_path = os.path.join(output_dir, "val.json")

with open(train_path, 'w', encoding='utf-8') as f:
    json.dump(train_examples, f, indent=2, ensure_ascii=False)

with open(val_path, 'w', encoding='utf-8') as f:
    json.dump(val_examples, f, indent=2, ensure_ascii=False)

print(f"\n✅ Saved training data: {train_path}")
print(f"✅ Saved validation data: {val_path}")

# Also save as CSV for inspection
train_df = pd.DataFrame(train_examples)
val_df = pd.DataFrame(val_examples)

train_df.to_csv(os.path.join(output_dir, "train.csv"), index=False, encoding='utf-8')
val_df.to_csv(os.path.join(output_dir, "val.csv"), index=False, encoding='utf-8')

print(f"✅ Saved CSV versions for inspection")

# Save metadata
metadata = f"""# SMU FAQ Training Data

## Original Dataset
- **Source**: https://huggingface.co/datasets/tootooba/SMU_FAQDataset
- **Institution**: Saint Mary's University, Halifax, Nova Scotia, Canada
- **License**: MIT License
- **Total records**: {len(df)}

## Processed Data
- **Training examples**: {len(train_examples)}
- **Validation examples**: {len(val_examples)}
- **Split ratio**: 80/20
- **Random seed**: 42

## Data Format
Each example contains:
- `question`: The original FAQ question (may contain multiple questions)
- `answer`: The complete answer from SMU
- `conversation`: Formatted as "User: <question>\\nBot: <answer>"

## Important Notes
1. All answers are specific to Saint Mary's University, Canada
2. Answers should NOT be presented as verified information about our institution
3. The fine-tuned model will learn academic FAQ patterns, not facts about our college
4. All generated responses must include appropriate disclaimers

## Statistics
- Average answer length: {df['answer_length'].mean():.0f} characters
- Median answer length: {df['answer_length'].median():.0f} characters
- Max answer length: {df['answer_length'].max()} characters
- Records with multiple questions: {len(df[df['num_questions'] > 1])}

## Processing Date
October 16, 2026
"""

with open(os.path.join(output_dir, "README.md"), 'w', encoding='utf-8') as f:
    f.write(metadata)

print(f"✅ Saved metadata: {os.path.join(output_dir, 'README.md')}")

print("\n" + "=" * 80)
print("PREPARATION COMPLETE")
print("=" * 80)
print(f"✅ Training data ready for fine-tuning")
print(f"✅ Files saved in: {output_dir}")
print(f"✅ Training examples: {len(train_examples)}")
print(f"✅ Validation examples: {len(val_examples)}")
