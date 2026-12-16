
import json
import pandas as pd
from pathlib import Path


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[3]

WEATHER_DIR = PROJECT_ROOT / "data" / "raw" / "open_meteo"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "open_meteo"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def transform_weather_file(file_path):

    # Read the raw JSON file
    with open(file_path, "r", encoding="utf-8") as file:
        weather_data = json.load(file)

    # Extract daily weather observations
    daily_data = weather_data["daily"]

    # Convert the dictionary into a DataFrame
    df = pd.DataFrame(daily_data)

    # Extract city name from the filename
    city = file_path.stem.replace("_", " ").title()
    df["city"] = city

    # Rename columns
    df = df.rename(columns={
        "time": "date",
        "temperature_2m_mean": "temp_mean",
        "temperature_2m_max": "temp_max",
        "temperature_2m_min": "temp_min",
        "precipitation_sum": "precipitation"
    })

    # Keep only the columns we need
    df = df[
        [
            "city",
            "date",
            "temp_mean",
            "temp_max",
            "temp_min",
            "precipitation"
        ]
    ]

    # Convert date column to datetime
    df["date"] = pd.to_datetime(df["date"])

    return df


def main():

    all_weather_data = []

    # Find all JSON files
    files = list(WEATHER_DIR.glob("*.json"))

    print(f"Found {len(files)} weather files.")

    # Process each city
    for file_path in files:

        print(f"Processing {file_path.name}...")

        df = transform_weather_file(file_path)

        all_weather_data.append(df)

    # Combine all cities into one DataFrame
    weather_df = pd.concat(all_weather_data, ignore_index=True)

    # Sort by city and date
    weather_df = weather_df.sort_values(
        by=["city", "date"]
    ).reset_index(drop=True)

    # Save the transformed dataset
    output_path = OUTPUT_DIR / "weather_daily.csv"

    weather_df.to_csv(output_path, index=False)

    # Display summary
    print("\n--- TRANSFORMATION SUMMARY ---")

    print(f"Total rows: {len(weather_df)}")
    print(f"Unique cities: {weather_df['city'].nunique()}")
    print(f"First date: {weather_df['date'].min()}")
    print(f"Last date: {weather_df['date'].max()}")

    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()
