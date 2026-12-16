
import zipfile
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

ZIP_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "faostat"
    / "Production_Crops_Livestock_E_All_Data_(Normalized).zip"
)

CSV_NAME = "Production_Crops_Livestock_E_All_Data_(Normalized).csv"


def main():

    with zipfile.ZipFile(ZIP_FILE, "r") as zip_file:

        with zip_file.open(CSV_NAME) as csv_file:

            # Read only the first 10 rows to inspect the structure
            df = pd.read_csv(csv_file, nrows=10)

            print("--- FAOSTAT COLUMNS ---")
            print(df.columns.tolist())

            print("\n--- DATA TYPES ---")
            print(df.dtypes)

            print("\n--- FIRST 5 ROWS ---")
            print(df.head())

            print("\n--- DATASET STRUCTURE ---")
            print(f"Columns: {len(df.columns)}")
            print(f"Rows inspected: {len(df)}")
            print(df.columns.tolist())


if __name__ == "__main__":
    main()
