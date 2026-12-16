
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "hcp" / "hcp_cpi_long.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "hcp" / "hcp_food_cpi.csv"
)


FOOD_CATEGORY_CODES = [
    "01", "011",
    "0111", "0112", "0113", "0114", "0115",
    "0116", "0117", "0118", "0119",
    "012", "0121", "0122"
]


def filter_food_categories() -> None:

    # 1. Read transformed dataset
    df = pd.read_csv(INPUT_FILE, parse_dates=["month"])

    # 2. Filter food-related categories
    food_df = df[
        df["category_code"].isin(FOOD_CATEGORY_CODES)
    ].copy()

    # 3. Validate filtering
    print("\n--- FOOD CPI FILTERING ---")
    print(f"Original rows: {len(df)}")
    print(f"Food rows: {len(food_df)}")
    print(f"Unique food categories: {food_df['category_code'].nunique()}")
    print(f"Unique cities: {food_df['city'].nunique()}")

    print("\n--- CATEGORY DISTRIBUTION ---")
    print(
        food_df.groupby("category_code")["city"]
        .count()
        .sort_index()
    )

    # 4. Save filtered dataset
    food_df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    print(f"\nOutput saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    filter_food_categories()
