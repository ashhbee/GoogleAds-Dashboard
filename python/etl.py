from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"

INPUT_FILES = {
    "campaign": DATA_DIR / "campaign_clean.csv",
    "asset_group": DATA_DIR / "asset_group_clean.csv",
    "search_term": DATA_DIR / "search_terms_clean.csv",
    "asset": DATA_DIR / "assets_clean.csv",
}

CAMPAIGN_KEEP = [
    "day",
    "campaign",
    "budget",
    "campaign_type",
    "clicks",
    "impressions",
    "ctr",
    "avg_cpc",
    "cost",
    "conversion_rate",
    "conversion_value",
    "roas",
    "conversions",
    "cost_per_conversion",
]

ASSET_GROUP_KEEP = [
    "day",
    "asset_group",
    "ad_strength",
    "search_themes",
    "clicks",
    "impressions",
    "ctr",
    "avg_cpc",
    "cost",
    "conversion_value",
    "roas",
    "conversion_rate",
    "conversions",
    "cost_per_conversion",
]

SEARCH_TERMS_KEEP = [
    "day",
    "search_term",
    "match_type",
    "added_excluded",
    "clicks",
    "impressions",
    "ctr",
    "avg_cpc",
    "cost",
    "conversion_rate",
    "conversions",
    "cost_per_conversion",
]

ASSETS_KEEP = [
    "asset",
    "asset_type",
    "expanded_final_url",
    "clicks",
    "cost",
    "impressions",
    "conversions",
    "conversion_value",
]


def load_csv(file_path: Path) -> pd.DataFrame:
    """Load a cleaned CSV export as text."""
    return pd.read_csv(
        file_path,
        header=None,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )


def normalize_text(text: Any) -> str:
    """Normalize text so headers like 'search_term' and 'search term' match."""
    return re.sub(r"[^a-z0-9]+", " ", str(text).strip().lower()).strip()


def find_header_row(df: pd.DataFrame, expected_terms: Iterable[str]) -> int:
    """Locate the row that contains the real table headers."""
    terms = [normalize_text(term) for term in expected_terms if str(term).strip()]
    for index, row in df.iterrows():
        values = [normalize_text(v) for v in row.tolist() if str(v).strip()]
        if len(values) < 2:
            continue
        row_text = " ".join(values)
        matched_terms = [term for term in terms if term in row_text]
        if len(matched_terms) >= max(1, len(terms) // 2):
            return index
    raise ValueError(f"Unable to find header row using terms: {terms}")


def clean_column_names(columns: Iterable[Any]) -> list[str]:
    """Standardize column names to snake_case."""
    rename_map = {
        "day": "day",
        "campaign status": "campaign_status",
        "campaign": "campaign",
        "budget": "budget",
        "budget name": "budget_name",
        "budget type": "budget_type",
        "currency code": "currency_code",
        "status": "status",
        "status reasons": "status_reasons",
        "optimization score": "optimization_score",
        "campaign type": "campaign_type",
        "clicks": "clicks",
        "impr.": "impressions",
        "impressions": "impressions",
        "ctr": "ctr",
        "avg. cpc": "avg_cpc",
        "avg cpc": "avg_cpc",
        "cost": "cost",
        "bid strategy type": "bid_strategy_type",
        "conv. rate": "conversion_rate",
        "conversion rate": "conversion_rate",
        "conv. value": "conversion_value",
        "conversion value": "conversion_value",
        "conv. value / cost": "roas",
        "conv value / cost": "roas",
        "roas": "roas",
        "conversions": "conversions",
        "cost / conv.": "cost_per_conversion",
        "cost per conversion": "cost_per_conversion",
        "original conv. value": "original_conversion_value",
        "asset group status": "asset_group_status",
        "asset group": "asset_group",
        "headlines": "headlines",
        "long headlines": "long_headlines",
        "descriptions": "descriptions",
        "marketing images": "marketing_images",
        "square marketing images": "square_marketing_images",
        "portrait marketing images": "portrait_marketing_images",
        "ad strength": "ad_strength",
        "audience signal": "audience_signal",
        "search themes": "search_themes",
        "search term": "search_term",
        "match type": "match_type",
        "added/excluded": "added_excluded",
        "asset status": "asset_status",
        "asset": "asset",
        "asset type": "asset_type",
        "expanded final url": "expanded_final_url",
        "currency": "currency_code",
    }

    cleaned_names: list[str] = []
    for column in columns:
        raw_name = str(column).strip()
        if not raw_name:
            cleaned_names.append("")
            continue

        key = raw_name.lower().strip()
        if key in rename_map:
            cleaned_names.append(rename_map[key])
        else:
            cleaned = re.sub(r"[^a-z0-9]+", "_", key).strip("_")
            cleaned_names.append(cleaned)

    return cleaned_names


def remove_total_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove total / summary rows from Google Ads exports."""
    df = df.replace(r"^\s*$", np.nan, regex=True)
    df = df.dropna(how="all")

    def is_total_row(row: pd.Series) -> bool:
        values = [str(v).strip() for v in row.tolist() if str(v).strip()]
        if not values:
            return True
        row_text = " ".join(values).lower()
        return row_text.startswith("total") or " total:" in row_text or "total:" in row_text

    return df[~df.apply(is_total_row, axis=1)].reset_index(drop=True)


def replace_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Replace Google Ads missing markers with NaN."""
    missing_tokens = ["--", "—", "-", "n/a", "na", "none", "null", "nan", ""]
    for column in df.columns:
        df[column] = df[column].replace({token: np.nan for token in missing_tokens}, regex=False)
        df[column] = df[column].astype(str).str.strip()
        df[column] = df[column].replace({"nan": np.nan, "none": np.nan, "": np.nan})
    return df


def convert_dates(df: pd.DataFrame, date_columns: Iterable[str]) -> pd.DataFrame:
    """Convert date columns to datetime."""
    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], errors="coerce", dayfirst=True)
    return df


def convert_numeric(
    df: pd.DataFrame,
    numeric_columns: Iterable[str],
    percentage_columns: Iterable[str] | None = None,
) -> pd.DataFrame:
    """Convert selected columns to numeric and percentages to decimals."""
    percentage_columns = set(percentage_columns or [])

    for column in numeric_columns:
        if column not in df.columns:
            continue

        series = df[column].astype(str).str.strip()
        series = series.str.replace(",", "", regex=False)
        series = series.str.replace("₹", "", regex=False)
        series = series.str.replace("$", "", regex=False)
        series = series.replace({"nan": np.nan, "None": np.nan, "none": np.nan, "": np.nan})

        if column in percentage_columns:
            series = series.str.rstrip("%")
            df[column] = pd.to_numeric(series, errors="coerce") / 100.0
        else:
            df[column] = pd.to_numeric(series, errors="coerce")

    return df


def select_and_order_columns(df: pd.DataFrame, keep_columns: list[str]) -> pd.DataFrame:
    """Keep only chosen columns and preserve order."""
    for column in keep_columns:
        if column not in df.columns:
            df[column] = np.nan
    return df[keep_columns].copy()


def infer_product_category(asset_group_name: str) -> str:
    """Create a simple product-category mapping from the asset group name."""
    text = str(asset_group_name or "").lower()

    if any(keyword in text for keyword in ["screw", "bolt", "nut", "washer", "spacer", "insert", "clip", "circlip", "fastener", "pin", "bearing", "threaded"]):
        return "Fasteners & Hardware"
    if any(keyword in text for keyword in ["glove", "tape", "adhesive", "paint", "spray", "masking"]):
        return "Safety & Adhesives"
    if any(keyword in text for keyword in ["magnet", "spring", "caliper", "drill", "key", "tool", "cutter"]):
        return "Tools & Accessories"
    return "General"


def build_dim_asset_group(df: pd.DataFrame) -> pd.DataFrame:
    """Create a lightweight dimension table for asset groups."""
    if "asset_group" not in df.columns:
        return pd.DataFrame(columns=["asset_group_id", "asset_group_name", "product_category"])

    unique_groups = sorted({str(value).strip() for value in df["asset_group"].dropna().tolist() if str(value).strip()})
    rows = []
    for idx, asset_group_name in enumerate(unique_groups, start=1):
        rows.append(
            {
                "asset_group_id": idx,
                "asset_group_name": asset_group_name,
                "product_category": infer_product_category(asset_group_name),
            }
        )

    return pd.DataFrame(rows)


def build_asset_group_creatives(
    df: pd.DataFrame,
    asset_group_lookup: dict[str, int] | None = None,
) -> pd.DataFrame:
    """Flatten creative text and image columns into a child table."""
    creative_columns = {
        "headline": "headlines",
        "long_headline": "long_headlines",
        "description": "descriptions",
        "marketing_image": "marketing_images",
        "square_marketing_image": "square_marketing_images",
        "portrait_marketing_image": "portrait_marketing_images",
    }

    rows: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        asset_group_name = str(row.get("asset_group") or "").strip()
        day_value = row.get("day")
        asset_group_id = asset_group_lookup.get(asset_group_name) if asset_group_lookup else np.nan
        for creative_type, column in creative_columns.items():
            values = row.get(column)
            if pd.isna(values) or str(values).strip() == "":
                continue
            parts = re.split(r"\s*,\s*|\s*;\s*", str(values))
            for part in parts:
                cleaned = part.strip()
                if cleaned:
                    rows.append(
                        {
                            "asset_group_id": asset_group_id,
                            "asset_group_name": asset_group_name,
                            "day": day_value,
                            "creative_type": creative_type,
                            "creative_value": cleaned,
                        }
                    )

    return pd.DataFrame(rows)


def normalize_dataframe(
    df: pd.DataFrame,
    *,
    expected_header_terms: Iterable[str],
    date_columns: Iterable[str],
) -> pd.DataFrame:
    """Apply shared cleaning workflow."""
    header_index = find_header_row(df, expected_header_terms)
    header = [str(value).strip() for value in df.iloc[header_index].tolist()]

    df = df.iloc[header_index + 1 :].copy()
    df.columns = clean_column_names(header)

    df = df.loc[:, [bool(str(col).strip()) for col in df.columns]]

    df = remove_total_rows(df)
    df = replace_missing_values(df)
    df = convert_dates(df, date_columns=date_columns)
    return df


def validate_dataframe(df: pd.DataFrame, dataset_name: str, original_rows: int) -> None:
    """Log useful validation info."""
    removed_rows = original_rows - len(df)
    logger.info("========== %s ==========", dataset_name)
    logger.info("Original Rows: %s", original_rows)
    logger.info("Rows Removed: %s", removed_rows)
    logger.info("Final Shape: %s", df.shape)
    logger.info("Missing Values:\n%s", df.isna().sum().to_string())
    logger.info("Data Types:\n%s", df.dtypes.to_string())


def export_dataframe(df: pd.DataFrame, output_name: str) -> None:
    """Save cleaned dataframe to processed folder."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = PROCESSED_DIR / output_name
    df.to_csv(output_path, index=False)
    logger.info("Exported %s", output_path)


def process_campaign(file_path: Path) -> pd.DataFrame:
    raw_df = load_csv(file_path)

    cleaned = normalize_dataframe(
        raw_df,
        expected_header_terms=["day", "campaign"],
        date_columns=["day"],
    )

    cleaned = select_and_order_columns(cleaned, CAMPAIGN_KEEP)

    cleaned = convert_numeric(
        cleaned,
        numeric_columns=[
            "budget",
            "clicks",
            "impressions",
            "ctr",
            "avg_cpc",
            "cost",
            "conversion_rate",
            "conversion_value",
            "roas",
            "conversions",
            "cost_per_conversion",
        ],
        percentage_columns={
            "ctr",
            "conversion_rate",
        },
    )

    cleaned["roas"] = np.where(
        cleaned["cost"] > 0,
        cleaned["conversion_value"] / cleaned["cost"],
        np.nan,
    )

    return cleaned


def process_asset_group(file_path: Path) -> pd.DataFrame:
    raw_df = load_csv(file_path)

    cleaned = normalize_dataframe(
        raw_df,
        expected_header_terms=["day", "asset group"],
        date_columns=["day"],
    )

    cleaned = select_and_order_columns(cleaned, ASSET_GROUP_KEEP)

    cleaned = convert_numeric(
        cleaned,
        numeric_columns=[
            "clicks",
            "impressions",
            "ctr",
            "avg_cpc",
            "cost",
            "conversion_value",
            "roas",
            "conversion_rate",
            "conversions",
            "cost_per_conversion",
        ],
        percentage_columns={
            "ctr",
            "conversion_rate",
        },
    )

    cleaned["roas"] = np.where(
        cleaned["cost"] > 0,
        cleaned["conversion_value"] / cleaned["cost"],
        np.nan,
    )

    return cleaned


def process_search_terms(file_path: Path) -> pd.DataFrame:
    raw_df = load_csv(file_path)

    cleaned = normalize_dataframe(
        raw_df,
        expected_header_terms=["day", "search term"],
        date_columns=["day"],
    )

    cleaned = select_and_order_columns(cleaned, SEARCH_TERMS_KEEP)

    cleaned = convert_numeric(
        cleaned,
        numeric_columns=[
            "clicks",
            "impressions",
            "ctr",
            "avg_cpc",
            "cost",
            "conversion_rate",
            "conversions",
            "cost_per_conversion",
        ],
        percentage_columns={
            "ctr",
            "conversion_rate",
        },
    )

    return cleaned


def process_assets(file_path: Path) -> pd.DataFrame:
    raw_df = load_csv(file_path)
    cleaned = normalize_dataframe(
        raw_df,
        expected_header_terms=["asset status", "asset", "asset type", "expanded final url"],
        date_columns=[],
    )

    cleaned = select_and_order_columns(cleaned, ASSETS_KEEP)

    cleaned = convert_numeric(
        cleaned,
        numeric_columns=["clicks", "cost", "impressions", "conversions", "conversion_value"],
        percentage_columns=set(),
    )

    return cleaned


def main() -> None:
    """Run the full ETL pipeline."""
    dataset_specs = [
        ("campaign_clean.csv", "campaign", process_campaign),
        ("search_terms_clean.csv", "search_term", process_search_terms),
        ("assets_clean.csv", "asset", process_assets),
    ]

    for output_name, input_key, processor in dataset_specs:
        input_path = INPUT_FILES[input_key]
        raw_df = load_csv(input_path)
        cleaned_df = processor(input_path)

        validate_dataframe(cleaned_df, output_name.replace("_clean.csv", ""), len(raw_df))
        export_dataframe(cleaned_df, output_name)

    asset_group_input = INPUT_FILES["asset_group"]
    raw_asset_group_df = load_csv(asset_group_input)
    normalized_asset_group_df = normalize_dataframe(
        raw_asset_group_df,
        expected_header_terms=["day", "asset group"],
        date_columns=["day"],
    )
    asset_group_metrics = process_asset_group(asset_group_input)
    dim_asset_group_df = build_dim_asset_group(normalized_asset_group_df)
    asset_group_lookup = {
        row["asset_group_name"]: row["asset_group_id"]
        for _, row in dim_asset_group_df.iterrows()
    }
    asset_group_creatives_df = build_asset_group_creatives(
        normalized_asset_group_df,
        asset_group_lookup=asset_group_lookup,
    )

    validate_dataframe(asset_group_metrics, "asset_group", len(raw_asset_group_df))
    export_dataframe(asset_group_metrics, "asset_group_clean.csv")
    export_dataframe(asset_group_creatives_df, "asset_group_creatives.csv")
    export_dataframe(dim_asset_group_df, "dim_asset_group.csv")


if __name__ == "__main__":
    main()