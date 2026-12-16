
import requests
import json
from pathlib import Path
import time
import random

from worldbank_indicators import (
    WORLD_BANK_INDICATORS,
    COUNTRY_CODE,
    START_YEAR,
    END_YEAR
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]

OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "worldbank"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://api.worldbank.org/v2"



def fetch_indicator(indicator_name, indicator_code):

    url = (
        f"{BASE_URL}/country/{COUNTRY_CODE}/"
        f"indicator/{indicator_code}"
    )

    params = {
        "format": "json",
        "date": f"{START_YEAR}:{END_YEAR}",
        "per_page": 100
    }

    max_retries = 4

    for attempt in range(max_retries):

        try:
            response = requests.get(
                url,
                params=params,
                timeout=60
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, list) or len(data) < 2:
                raise ValueError("Unexpected API response structure")

            observations = data[1]

            if observations is None:
                raise ValueError("No observations returned")

            return observations

        except requests.HTTPError as error:

            status_code = error.response.status_code

            if status_code not in [429, 500, 502, 503, 504]:
                raise

            if status_code == 429:
                retry_after = error.response.headers.get("Retry-After")
                wait_time = int(retry_after) if retry_after else 5 * (2 ** attempt)
            else:
                wait_time = 2 ** (attempt + 1)

        except requests.Timeout:
            wait_time = 2 ** (attempt + 1)

        except requests.ConnectionError:
            wait_time = 2 ** (attempt + 1)

        if attempt < max_retries - 1:

            wait_time += random.uniform(0, 1)

            print(
                f"Attempt {attempt + 1} failed. "
                f"Retrying in {wait_time:.1f} seconds..."
            )

            time.sleep(wait_time)

    raise RuntimeError(
        f"Failed to retrieve {indicator_name} after {max_retries} attempts."
    )



def save_raw_data(indicator_name, observations):

    output_file = (
        OUTPUT_DIR / f"{indicator_name.lower()}.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(observations, file, indent=4)

    print(f"Saved: {output_file.name}")


def main():

    for indicator_name, indicator_code in WORLD_BANK_INDICATORS.items():

        print(f"\nFetching {indicator_name}...")

        try:
            observations = fetch_indicator(
                indicator_name,
                indicator_code
            )

            save_raw_data(indicator_name, observations)

            print(f"Records retrieved: {len(observations)}")

        except requests.RequestException as error:
            print(f"Request failed: {error}")

        except (ValueError, TypeError, IndexError) as error:
            print(f"Invalid API response: {error}")


if __name__ == "__main__":
    main()
