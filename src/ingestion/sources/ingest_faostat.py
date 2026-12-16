
import zipfile
import pandas as pd
from pathlib import Path


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[3]

ZIP_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "faostat"
    / "Production_Crops_Livestock_E_All_Data_(Normalized).zip"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "faostat"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "morocco_agricultural_production.csv"

CSV_NAME = "Production_Crops_Livestock_E_All_Data_(Normalized).csv"

# Agricultural indicators we need
RELEVANT_ELEMENTS = [
    "Production",
    "Area harvested",
    "Yield"
]


def main():

    filtered_chunks = []

    print("Starting FAOSTAT ingestion...")

    with zipfile.ZipFile(ZIP_FILE, "r") as zip_file:

        with zip_file.open(CSV_NAME) as csv_file:

            # Read the large CSV in chunks
            for chunk in pd.read_csv(
                csv_file,
                chunksize=100_000,
                low_memory=False
            ):

                # Filter Morocco
                morocco_df = chunk[
                    (chunk["Area"] == "Morocco") &
                    (chunk["Element"].isin(RELEVANT_ELEMENTS))
                ]

                if not morocco_df.empty:
                    filtered_chunks.append(morocco_df)

    # Combine filtered chunks
    if not filtered_chunks:
        raise ValueError("No Morocco agricultural records found.")

    df = pd.concat(filtered_chunks, ignore_index=True)

    # Sort records
    df = df.sort_values(
        by=["Item", "Element", "Year"]
    ).reset_index(drop=True)

    # Save extracted dataset
    df.to_csv(OUTPUT_FILE, index=False)

    # Display summary
    print("\n--- FAOSTAT INGESTION SUMMARY ---")

    print(f"Total records: {len(df)}")
    print(f"Unique products: {df['Item'].nunique()}")
    print(f"Unique elements: {df['Element'].nunique()}")
    print(f"First year: {df['Year'].min()}")
    print(f"Last year: {df['Year'].max()}")

    print("\nRecords by element:")
    print(df["Element"].value_counts())

    print(f"\nSaved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
