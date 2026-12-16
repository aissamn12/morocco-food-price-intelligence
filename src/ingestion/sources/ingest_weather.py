
import json
import requests
import time
import random
from pathlib import Path

from weather_locations import WEATHER_LOCATIONS


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]

OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "open_meteo"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

API_URL = "https://archive-api.open-meteo.com/v1/archive"

START_DATE = "2017-01-01"
END_DATE = "2026-08-31"

DAILY_VARIABLES = [
    "temperature_2m_mean",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum"
]


def make_api_request(url, params, max_retries=3):

    for attempt in range(max_retries + 1):

        try:
            response = requests.get(
                url,
                params=params,
                timeout=60
            )

            response.raise_for_status()

            return response

        except requests.HTTPError as error:

            status_code = error.response.status_code

            # Retry only temporary errors
            if status_code == 429 or status_code in (500, 502, 503, 504):

                if attempt == max_retries:
                    raise

                # Respect Retry-After if available
                retry_after = error.response.headers.get("Retry-After")

                if retry_after:
                    wait_time = float(retry_after)

                    if wait_time > 300:
                        raise RuntimeError(
                            f"API rate limit reached. "
                            f"Retry after {wait_time / 60:.1f} minutes."
                        )
                else:
                    wait_time = 2 ** attempt

                # Add small random jitter
                wait_time += random.uniform(0, 1)

                print(
                    f"HTTP {status_code}. "
                    f"Retrying in {wait_time:.2f} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise

        except requests.Timeout:

            if attempt == max_retries:
                raise

            wait_time = (2 ** attempt) + random.uniform(0, 1)

            print(
                f"Request timeout. "
                f"Retrying in {wait_time:.2f} seconds..."
            )

            time.sleep(wait_time)


# --------------------------------------------------
# 2. FUNCTION TO FETCH WEATHER DATA
# --------------------------------------------------

def fetch_weather(city, coordinates):

    params = {
        "latitude": coordinates["latitude"],
        "longitude": coordinates["longitude"],
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": DAILY_VARIABLES,
        "timezone": "Africa/Casablanca"
    }

    response = make_api_request(API_URL, params)

    response.raise_for_status()

    weather_data = response.json()

    if "daily" not in weather_data:
        raise ValueError(f"No daily data returned for {city}")

    return weather_data


# --------------------------------------------------
# 3. FUNCTION TO SAVE RAW JSON
# --------------------------------------------------

def save_raw_data(city, weather_data):

    filename = f"{city.lower().replace(' ', '_')}.json"

    output_path = OUTPUT_DIR / filename

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            weather_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return output_path


# --------------------------------------------------
# 4. MAIN INGESTION PROCESS
# --------------------------------------------------

def main():

    successful_cities = []
    failed_cities = []

    print("--- OPEN-METEO INGESTION STARTED ---")

    for city, coordinates in WEATHER_LOCATIONS.items():

        print(f"\nFetching weather data for {city}...")
        filename = f"{city.lower().replace(' ', '_')}.json"
        output_path = OUTPUT_DIR / filename

        if output_path.exists():
            print(f"Skipping {city}: file already exists.")
            continue

        try:
            weather_data = fetch_weather(city, coordinates)

            output_path = save_raw_data(city, weather_data)

            successful_cities.append(city)

            print(f"Success: {city}")
            print(f"Saved to: {output_path}")
            time.sleep(10)

        except (requests.RequestException, ValueError) as error:

            failed_cities.append(city)

            print(f"Failed: {city}")
            print(f"Error: {error}")

    # --------------------------------------------------
    # 5. INGESTION SUMMARY
    # --------------------------------------------------

    print("\n--- INGESTION SUMMARY ---")

    print(f"Total cities: {len(WEATHER_LOCATIONS)}")
    print(f"Successful: {len(successful_cities)}")
    print(f"Failed: {len(failed_cities)}")

    if failed_cities:
        print(f"Failed cities: {failed_cities}")

    print("\n--- INGESTION COMPLETED ---")


if __name__ == "__main__":
    main()
