
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = PROJECT_ROOT / "data" / "raw" / "worldbank"

EXPECTED_INDICATORS = {
    "gdp": "NY.GDP.MKTP.CD",
    "inflation": "FP.CPI.TOTL.ZG",
    "population": "SP.POP.TOTL",
    "unemployment": "SL.UEM.TOTL.ZS",
    "life_expectancy": "SP.DYN.LE00.IN"
}


def main():

    for name, expected_code in EXPECTED_INDICATORS.items():

        file_path = DATA_DIR / f"{name}.json"

        with open(file_path, "r", encoding="utf-8") as file:
            observations = json.load(file)

        years = [int(obs["date"]) for obs in observations]

        missing_values = sum(
            obs["value"] is None for obs in observations
        )

        duplicates = len(years) - len(set(years))

        correct_country = all(
            obs["countryiso3code"] == "MAR"
            for obs in observations
        )

        correct_indicator = all(
            obs["indicator"]["id"] == expected_code
            for obs in observations
        )

        print(f"\n--- {name.upper()} ---")
        print("Records:", len(observations))
        print("Year range:", min(years), "-", max(years))
        print("Missing values:", missing_values)
        print("Duplicate years:", duplicates)
        print("Correct country:", correct_country)
        print("Correct indicator:", correct_indicator)


if __name__ == "__main__":
    main()
