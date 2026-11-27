"""Inspect SMU FAQ Dataset."""
from datasets import load_dataset
import pandas as pd

print("=" * 80)
print("DOWNLOADING SMU FAQ DATASET")
print("=" * 80)

# Load dataset
ds = load_dataset('tootooba/SMU_FAQDataset')

print("\nDataset structure:")
print(ds)

print("\n" + "=" * 80)
print("INSPECTING RECORDS")
print("=" * 80)

# Convert to pandas for easier inspection
df = pd.DataFrame(ds['train'])

print(f"\nTotal records: {len(df)}")
print(f"Columns: {list(df.columns)}")
print(f"\nColumn types:")
print(df.dtypes)

print("\n" + "=" * 80)
print("FIRST 5 RECORDS")
print("=" * 80)
for i in range(min(5, len(df))):
    print(f"\n--- Record {i} ---")
    for col in df.columns:
        value = df.iloc[i][col]
        if isinstance(value, str) and len(value) > 150:
            print(f"{col}: {value[:150]}...")
        else:
            print(f"{col}: {value}")

print("\n" + "=" * 80)
print("CHECKING FOR ISSUES")
print("=" * 80)

# Check for missing values
print("\nMissing values per column:")
print(df.isnull().sum())

# Check for duplicates
print(f"\nDuplicate rows: {df.duplicated().sum()}")

# Save original CSV
output_path = "datasets/smu_faq/original_downloaded.csv"
import os
os.makedirs("datasets/smu_faq", exist_ok=True)
df.to_csv(output_path, index=False, encoding='utf-8')
print(f"\n✅ Original dataset saved to: {output_path}")

print("\n" + "=" * 80)
print("DATASET METADATA")
print("=" * 80)
print("Source: https://huggingface.co/datasets/tootooba/SMU_FAQDataset")
print("Institution: Saint Mary's University, Canada")
print("License: MIT")
print("Domain: Academic FAQ")

# Save metadata
metadata = """# SMU FAQ Dataset Metadata

**Source**: https://huggingface.co/datasets/tootooba/SMU_FAQDataset
**Institution**: Saint Mary's University, Halifax, Nova Scotia, Canada
**License**: MIT License
**Domain**: Academic FAQ (university information)
**Downloaded**: October 16, 2026

## Important Notice
This dataset describes Saint Mary's University, Canada. The information is specific to that institution and should NOT be presented as verified information about our institution.

## Record Count
Total records in original dataset: {count}

## Columns
{columns}

## Usage in CampusAssist AI
This dataset is used for fine-tuning the generative chatbot model to understand academic question-answer patterns. All responses include disclaimers that this is experimental and should be verified with campus staff.
""".format(count=len(df), columns="\n".join([f"- {col}" for col in df.columns]))

with open("datasets/smu_faq/DATASET_INFO.md", "w", encoding="utf-8") as f:
    f.write(metadata)

print("✅ Metadata saved to: datasets/smu_faq/DATASET_INFO.md")
