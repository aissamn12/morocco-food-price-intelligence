
import zipfile
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

ZIP_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "faostat"
    / "Production_Crops_Livestock_E_All_Data_(Normalized).zip"
)

CSV_NAME = "Production_Crops_Livestock_E_All_Data_(Normalized).csv"


def main():

    morocco_chunks = []

    with zipfile.ZipFile(ZIP_FILE, "r") as zip_file:

        with zip_file.open(CSV_NAME) as csv_file:

            # Read the large CSV in chunks
            for chunk in pd.read_csv(
                csv_file,
                chunksize=100_000
            ):

                # Keep only Morocco
                morocco = chunk[
                    chunk["Area"] == "Morocco"
                ]

                if not morocco.empty:
                    morocco_chunks.append(morocco)

    # Combine Morocco records
    df = pd.concat(morocco_chunks, ignore_index=True)

    print("--- MOROCCO FAOSTAT OVERVIEW ---")

    print(f"Total records: {len(df)}")

    print("\nAvailable elements:")
    print(df["Element"].value_counts())

    print("\nNumber of unique agricultural products:")
    print(df["Item"].nunique())

    print("\nSample agricultural products:")
    print(df["Item"].drop_duplicates().head(30).to_list())

    print("\nAvailable years:")
    print(df["Year"].min(), "-", df["Year"].max())

    print("\nUnits:")
    print(df["Unit"].value_counts())


    # Inspect relevant crop products
    crop_elements = [
        "Production",
        "Area harvested",
        "Yield"
    ]

    crop_df = df[
        df["Element"].isin(crop_elements)
    ]

    print("\n--- RELEVANT AGRICULTURAL PRODUCTS ---")

    products = (
        crop_df["Item"]
        .drop_duplicates()
        .sort_values()
        .tolist()
    )

    for product in products:
        print(product)

    print(f"\nTotal products: {len(products)}")



if __name__ == "__main__":
    main()
