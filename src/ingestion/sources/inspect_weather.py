
import json
from pathlib import Path


# 1. Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# 2. Locate the raw weather data directory
WEATHER_DIR = PROJECT_ROOT / "data" / "raw" / "open_meteo"


def inspect_weather_file():

    # Find the first JSON file
    files = list(WEATHER_DIR.glob("*.json"))

    if not files:
        print("No weather JSON files found.")
        return

    file_path = files[0]

    print(f"Inspecting file: {file_path.name}")

    # Read JSON data
    with open(file_path, "r", encoding="utf-8") as file:
        weather_data = json.load(file)

    # Display the structure
    print("\n--- TOP-LEVEL KEYS ---")
    print(list(weather_data.keys()))

    print("\n--- DAILY WEATHER VARIABLES ---")
    print(list(weather_data["daily"].keys()))

    # Count daily observations
    dates = weather_data["daily"]["time"]

    print(f"\nNumber of daily records: {len(dates)}")

    # Display the first observation
    print("\n--- FIRST DAILY OBSERVATION ---")

    first_record = {
        key: values[0]
        for key, values in weather_data["daily"].items()
    }

    print(first_record)


if __name__ == "__main__":
    inspect_weather_file()
