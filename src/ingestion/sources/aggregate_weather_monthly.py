
import pandas as pd
from pathlib import Path


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "open_meteo"
    / "weather_daily.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "open_meteo"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():

    # Read daily weather data
    df = pd.read_csv(INPUT_FILE)

    # Convert date column to datetime
    df["date"] = pd.to_datetime(df["date"])

    # Create a monthly column
    df["month"] = df["date"].dt.to_period("M").astype(str)

    # Aggregate daily observations by city and month
    monthly_weather = (
        df.groupby(["city", "month"])
        .agg(
            temp_mean=("temp_mean", "mean"),
            temp_max=("temp_max", "mean"),
            temp_min=("temp_min", "mean"),
            precipitation=("precipitation", "sum"),
            observation_days=("date", "count")
        )
        .reset_index()
    )

    # Round temperature values
    temperature_columns = [
        "temp_mean",
        "temp_max",
        "temp_min"
    ]

    monthly_weather[temperature_columns] = (
        monthly_weather[temperature_columns].round(2)
    )

    # Save monthly dataset
    output_path = OUTPUT_DIR / "weather_monthly.csv"

    monthly_weather.to_csv(output_path, index=False)

    # Display summary
    print("--- MONTHLY WEATHER AGGREGATION ---")

    print(f"Total rows: {len(monthly_weather)}")
    print(f"Unique cities: {monthly_weather['city'].nunique()}")
    print(f"First month: {monthly_weather['month'].min()}")
    print(f"Last month: {monthly_weather['month'].max()}")

    print("\nRecords per city:")
    print(monthly_weather.groupby("city").size())

    print(f"\nSaved to: {output_path}")


if __name__ == "__main__":
    main()
