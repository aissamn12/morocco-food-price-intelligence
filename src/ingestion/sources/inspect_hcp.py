
from pathlib import Path
import pandas as pd


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Source Excel file
FILE_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "hcp"
    / "hcp_cpi_monthly.xlsx"
)


def inspect_excel(file_path: Path) -> None:
    """Read and inspect the original HCP Excel file."""

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    df = pd.read_excel(file_path, sheet_name="Data", header =1)

    print("\n--- DATASET INFORMATION ---")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    print("\n--- FIRST 5 ROWS ---")
    print(df.head())

    print("\n--- COLUMN NAMES ---")
    print(df.columns.tolist())

    print("\n--- DATA TYPES ---")
    print(df.dtypes)

    print("\n--- MISSING VALUES ---")
    print(df.isnull().sum().sum())

    print("\n--- UNIQUE CATEGORIES ---")

    categories = df["Divisions et groupes de produits"].drop_duplicates()

    for category in categories:
        print(category)
    print("\n--- UNIQUE CITIES ---")

    cities = df["Villes"].drop_duplicates().sort_values()

    for city in cities:
        print(city)

    print(f"\nTotal geographic areas: {len(cities)}")

if __name__ == "__main__":
    inspect_excel(FILE_PATH)
