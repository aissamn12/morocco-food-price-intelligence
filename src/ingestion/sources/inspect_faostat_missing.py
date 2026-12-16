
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

    missing_df = df[df["Value"].isna()]

    print("Missing values:", len(missing_df))

    print("\nMissing values by element:")
    print(missing_df["Element"].value_counts())

    print("\nFlags associated with missing values:")
    print(missing_df["Flag"].value_counts())

    print("\nSample records:")
    print(
        missing_df[
            ["Item", "Element", "Year", "Unit", "Flag", "Note"]
        ].head(15).to_string(index=False)
    )


if __name__ == "__main__":
    main()
