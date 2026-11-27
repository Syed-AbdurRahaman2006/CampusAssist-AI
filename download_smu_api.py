"""Download SMU FAQ Dataset using HuggingFace API."""
import requests
import pandas as pd
import os

print("=" * 80)
print("DOWNLOADING SMU FAQ DATASET VIA API")
print("=" * 80)

# Use HuggingFace API to list files
api_url = "https://huggingface.co/api/datasets/tootooba/SMU_FAQDataset"

print(f"\nChecking dataset structure via API...")
response = requests.get(api_url, timeout=30)

if response.status_code == 200:
    dataset_info = response.json()
    print("✅ Dataset found")
    print(f"ID: {dataset_info.get('id', 'N/A')}")
    
    # Try to find the actual data files
    siblings = dataset_info.get('siblings', [])
    print(f"\nFiles in dataset: {len(siblings)}")
    for sibling in siblings[:10]:  # Show first 10
        print(f"  - {sibling.get('rfilename', 'unknown')}")
    
    # Look for data files
    data_files = [s for s in siblings if 'parquet' in s.get('rfilename', '').lower() or 'csv' in s.get('rfilename', '').lower()]
    
    if data_files:
        # Try first data file
        data_file = data_files[0]['rfilename']
        download_url = f"https://huggingface.co/datasets/tootooba/SMU_FAQDataset/resolve/main/{data_file}"
        print(f"\nAttempting download: {download_url}")
        
        file_response = requests.get(download_url, timeout=120)
        file_response.raise_for_status()
        
        os.makedirs("datasets/smu_faq", exist_ok=True)
        
        if 'parquet' in data_file:
            save_path = "datasets/smu_faq/original.parquet"
            with open(save_path, "wb") as f:
                f.write(file_response.content)
            df = pd.read_parquet(save_path)
        else:
            save_path = "datasets/smu_faq/original.csv"
            with open(save_path, "wb") as f:
                f.write(file_response.content)
            df = pd.read_csv(save_path)
        
        print(f"✅ Downloaded successfully")
        print(f"✅ Saved to: {save_path}")
        print(f"\nRecords: {len(df)}")
        print(f"Columns: {list(df.columns)}")
        
        # Save as CSV for processing
        csv_path = "datasets/smu_faq/original_downloaded.csv"
        df.to_csv(csv_path, index=False, encoding='utf-8')
        print(f"✅ CSV saved: {csv_path}")
        
        # Show sample
        print("\n" + "=" * 80)
        print("FIRST 3 RECORDS")
        print("=" * 80)
        for i in range(min(3, len(df))):
            print(f"\n--- Record {i} ---")
            for col in df.columns:
                value = df.iloc[i][col]
                if isinstance(value, str) and len(value) > 100:
                    print(f"{col}: {value[:100]}...")
                else:
                    print(f"{col}: {value}")
        
        # Statistics
        print("\n" + "=" * 80)
        print("DATASET STATISTICS")
        print("=" * 80)
        print(f"Total records: {len(df)}")
        print(f"Missing values: {df.isnull().sum().sum()}")
        print(f"Duplicate rows: {df.duplicated().sum()}")
        
    else:
        print("❌ No data files found in dataset")
else:
    print(f"❌ Failed to access dataset: HTTP {response.status_code}")
