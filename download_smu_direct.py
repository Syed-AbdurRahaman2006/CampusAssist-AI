"""Download SMU FAQ Dataset directly."""
import requests
import pandas as pd
import os

print("=" * 80)
print("DOWNLOADING SMU FAQ DATASET DIRECTLY")
print("=" * 80)

# Try to download the parquet file directly from HuggingFace
url = "https://huggingface.co/datasets/tootooba/SMU_FAQDataset/resolve/main/data/train-00000-of-00001.parquet"

print(f"\nDownloading from: {url}")

try:
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    
    # Save parquet file
    os.makedirs("datasets/smu_faq", exist_ok=True)
    parquet_path = "datasets/smu_faq/original.parquet"
    
    with open(parquet_path, "wb") as f:
        f.write(response.content)
    
    print(f"✅ Downloaded {len(response.content)} bytes")
    
    # Read with pandas
    df = pd.read_parquet(parquet_path)
    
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
    csv_path = "datasets/smu_faq/original_downloaded.csv"
    df.to_csv(csv_path, index=False, encoding='utf-8')
    print(f"\n✅ Original dataset saved to: {csv_path}")
    
    print("\n" + "=" * 80)
    print("DATASET METADATA")
    print("=" * 80)
    print("Source: https://huggingface.co/datasets/tootooba/SMU_FAQDataset")
    print("Institution: Saint Mary's University, Canada")
    print("License: MIT")
    print("Domain: Academic FAQ")
    
    # Save metadata
    metadata = f"""# SMU FAQ Dataset Metadata

**Source**: https://huggingface.co/datasets/tootooba/SMU_FAQDataset
**Institution**: Saint Mary's University, Halifax, Nova Scotia, Canada
**License**: MIT License
**Domain**: Academic FAQ (university information)
**Downloaded**: October 16, 2026

## Important Notice
This dataset describes Saint Mary's University, Canada. The information is specific to that institution and should NOT be presented as verified information about our institution.

## Record Count
Total records in original dataset: {len(df)}

## Columns
{chr(10).join([f"- {col}" for col in df.columns])}

## Usage in CampusAssist AI
This dataset is used for fine-tuning the generative chatbot model to understand academic question-answer patterns. All responses include disclaimers that this is experimental and should be verified with campus staff.
"""
    
    with open("datasets/smu_faq/DATASET_INFO.md", "w", encoding="utf-8") as f:
        f.write(metadata)
    
    print("✅ Metadata saved to: datasets/smu_faq/DATASET_INFO.md")
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"✅ Successfully downloaded {len(df)} records")
    print(f"✅ Columns: {', '.join(df.columns)}")
    print(f"✅ Files saved in: datasets/smu_faq/")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nTrying alternative download method...")
    
    # Try CSV download
    csv_url = "https://huggingface.co/datasets/tootooba/SMU_FAQDataset/raw/main/SMU_FAQDataset.csv"
    print(f"Trying: {csv_url}")
    
    try:
        response = requests.get(csv_url, timeout=60)
        response.raise_for_status()
        
        os.makedirs("datasets/smu_faq", exist_ok=True)
        csv_path = "datasets/smu_faq/original_downloaded.csv"
        
        with open(csv_path, "wb") as f:
            f.write(response.content)
        
        df = pd.read_csv(csv_path)
        print(f"✅ Downloaded {len(df)} records via CSV")
        print(f"Columns: {list(df.columns)}")
        
    except Exception as e2:
        print(f"❌ Alternative method also failed: {e2}")
        print("\nManual intervention may be required.")
