
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = PROJECT_ROOT / "data" / "raw" / "worldbank"


def main():

    for file_path in DATA_DIR.glob("*.json"):

        with open(file_path, "r", encoding="utf-8") as file:
            observations = json.load(file)

        print(f"\n--- {file_path.name.upper()} ---")

        for observation in observations:

            print(
                f"Year: {observation['date']} | "
                f"Value: {observation['value']}"
            )


if __name__ == "__main__":
    main()
