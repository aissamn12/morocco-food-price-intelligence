
from pathlib import Path
import pandas as pd


# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Input and output paths
INPUT_FILE = (
    PROJECT_ROOT / "data" / "raw" / "hcp" / "hcp_cpi_monthly.xlsx"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "hcp"
OUTPUT_FILE = OUTPUT_DIR / "hcp_cpi_long.csv"


def transform_hcp_data() -> None:

    # 1. Read Excel file
    df = pd.read_excel(
        INPUT_FILE,
        sheet_name="Data",
        header=1
    )

    # 2. Identify monthly columns
    id_columns = [
        "Villes",
        "Divisions et groupes de produits"
    ]

    month_columns = [
        col for col in df.columns
        if col not in id_columns
    ]

    # 3. Convert wide format to long format
    df_long = df.melt(
        id_vars=id_columns,
        value_vars=month_columns,
        var_name="month",
        value_name="cpi_index"
    )

    # 4. Rename columns
    df_long = df_long.rename(columns={
        "Villes": "city",
        "Divisions et groupes de produits": "category"
    })

    # 5. Extract category code and label
    df_long["category_code"] = (
        df_long["category"]
        .str.extract(r"\((.*?)\)")
    )

    df_long["category_label"] = (
        df_long["category"]
        .str.replace(r"^\(.*?\)\s*", "", regex=True)
    )

    # 6. Convert French month labels to dates
    month_mapping = {
        "Janv": "01",
        "Févr": "02",
        "Mars": "03",
        "Avr": "04",
        "Mai": "05",
        "Juin": "06",
        "Juill": "07",
        "Août": "08",
        "Sept": "09",
        "Oct": "10",
        "Nov": "11",
        "Déc": "12"
    }

    for french_month, month_number in month_mapping.items():
        df_long["month"] = df_long["month"].str.replace(
            french_month,
            month_number,
            regex=False
        )

    df_long["month"] = pd.to_datetime(
        df_long["month"],
        format="%m-%Y"
    )

    # 7. Select final columns
    df_long = df_long[
        [
            "city",
            "category_code",
            "category_label",
            "month",
            "cpi_index"
        ]
    ]

    # 8. Sort data
    df_long = df_long.sort_values(
        ["city", "category_code", "month"]
    ).reset_index(drop=True)

    # 9. Save output
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df_long.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    # 10. Display validation information
    print("\n--- TRANSFORMATION COMPLETED ---")
    print(f"Rows: {len(df_long)}")
    print(f"Columns: {df_long.columns.tolist()}")
    print(f"Output: {OUTPUT_FILE}")

    print("\n--- FIRST 5 ROWS ---")
    print(df_long.head())

    print("\n--- DATA TYPES ---")
    print(df_long.dtypes)


    # 9. Data quality checks
    print("\n--- DATA QUALITY CHECKS ---")

    # Check missing values
    print("\nMissing values:")
    print(df_long.isnull().sum())

    # Check duplicate observations
    duplicate_count = df_long.duplicated(
        subset=["city", "category_code", "month"]
    ).sum()

    print(f"\nDuplicate observations: {duplicate_count}")

    # Check date range
    print(f"\nFirst month: {df_long['month'].min()}")
    print(f"Last month: {df_long['month'].max()}")

    # Check unique cities and categories
    print(f"\nUnique cities: {df_long['city'].nunique()}")
    print(f"Unique categories: {df_long['category_code'].nunique()}")

    # Validate CPI values
    print(f"\nNegative CPI values: {(df_long['cpi_index'] < 0).sum()}")

    # Fail if critical checks are not satisfied
    assert df_long.isnull().sum().sum() == 0, "Missing values detected"
    assert duplicate_count == 0, "Duplicate observations detected"
    assert (df_long["cpi_index"] >= 0).all(), "Negative CPI values detected"

    


if __name__ == "__main__":
    transform_hcp_data()
