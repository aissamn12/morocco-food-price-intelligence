
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

FILE_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "faostat"
    / "morocco_agricultural_production.csv"
)


def main():

    df = pd.read_csv(FILE_PATH)

    print("--- FAOSTAT DATA QUALITY CHECKS ---")

    # 1. Missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # 2. Verify country
    print("\nCountries:")
    print(df["Area"].unique())

    # 3. Duplicate records
    duplicates = df.duplicated(
        subset=["Area Code", "Item Code", "Element Code", "Year"]
    ).sum()

    print(f"\nDuplicate records: {duplicates}")

    # 4. Check negative values
    negative_values = (df["Value"] < 0).sum()

    print(f"\nNegative values: {negative_values}")

    # 5. Check indicators
    print("\nElements:")
    print(df["Element"].value_counts())

    # 6. Check units
    print("\nUnits by element:")
    print(df.groupby("Element")["Unit"].unique())

    # 7. Year range
    print("\nYear range:")
    print(f"From: {df['Year'].min()}")
    print(f"To: {df['Year'].max()}")

    # 8. Dataset shape
    print("\nDataset shape:", df.shape)


if __name__ == "__main__":
    main()
