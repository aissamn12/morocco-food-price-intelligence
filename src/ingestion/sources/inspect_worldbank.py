
import requests
import json


API_URL = (
    "https://api.worldbank.org/v2/country/MAR/"
    "indicator/SP.POP.TOTL"
)

PARAMS = {
    "format": "json",
    "date": "2017:2025",
    "per_page": 100
}


def main():

    response = requests.get(
        API_URL,
        params=PARAMS,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    # The API returns two elements:
    # 1. Metadata about pagination
    # 2. The actual observations

    metadata = data[0]
    observations = data[1]

    print("--- API METADATA ---")
    print(json.dumps(metadata, indent=4))

    print("\n--- FIRST 3 OBSERVATIONS ---")

    for observation in observations[:3]:
        print(json.dumps(observation, indent=4))

    print("\nTotal observations:", len(observations))


if __name__ == "__main__":
    main()
