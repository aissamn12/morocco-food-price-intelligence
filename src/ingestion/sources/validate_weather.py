
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

FILE_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "open_meteo"
    / "weather_daily.csv"
)


def main():

    df = pd.read_csv(FILE_PATH)

    print("--- WEATHER DATA QUALITY CHECKS ---")

    # 1. Missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # 2. Duplicate city-date combinations
    duplicates = df.duplicated(
        subset=["city", "date"]
    ).sum()

    print(f"\nDuplicate city-date records: {duplicates}")

    # 3. Records per city
    print("\nRecords per city:")
    print(df.groupby("city").size())

    # 4. Negative precipitation values
    negative_precipitation = (
        df["precipitation"] < 0
    ).sum()

    print(
        f"\nNegative precipitation values: "
        f"{negative_precipitation}"
    )

    # 5. Temperature consistency
    invalid_temperatures = (
        (df["temp_min"] > df["temp_mean"]) |
        (df["temp_mean"] > df["temp_max"])
    ).sum()

    print(
        f"\nInvalid temperature records: "
        f"{invalid_temperatures}"
    )

    # 6. Date range
    print("\nDate range:")
    print(f"From: {df['date'].min()}")
    print(f"To:   {df['date'].max()}")


if __name__ == "__main__":
    main()
