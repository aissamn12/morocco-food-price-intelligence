
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

FILE_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "open_meteo"
    / "weather_monthly.csv"
)


def main():

    df = pd.read_csv(FILE_PATH)

    print("--- MONTHLY WEATHER VALIDATION ---")

    print("\nMissing values:")
    print(df.isnull().sum())

    duplicates = df.duplicated(
        subset=["city", "month"]
    ).sum()

    print(f"\nDuplicate city-month records: {duplicates}")

    print(
        "\nInvalid observation days:",
        (df["observation_days"] <= 0).sum()
    )

    print(
        "\nNegative precipitation:",
        (df["precipitation"] < 0).sum()
    )

    print("\nMonthly observation days distribution:")
    print(df["observation_days"].value_counts().sort_index())

    print("\nDataset shape:", df.shape)


if __name__ == "__main__":
    main()
