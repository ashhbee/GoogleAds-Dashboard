from pathlib import Path

import pandas as pd

from database import engine

# ----------------------------
# CSV Folder
# ----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

FILES = {
    "fact_campaign_daily": "campaign_clean.csv",
    "fact_asset_group_daily": "asset_group_clean.csv",
    "fact_search_terms_daily": "search_terms_clean.csv",
    "fact_assets": "assets_clean.csv",
}

# ----------------------------
# Load all CSVs
# ----------------------------

for table_name, file_name in FILES.items():
    print("=" * 60)
    print(f"Loading {table_name}")

    file_path = DATA_DIR / file_name
    df = pd.read_csv(file_path)

    print(df.shape)

    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="replace",
        index=False,
        chunksize=500,
    )

    print(f"Loaded {len(df)} rows into {table_name}")

print("\nAll tables loaded successfully.")