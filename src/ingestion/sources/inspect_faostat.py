
import zipfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

ZIP_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "faostat"
    / "Production_Crops_Livestock_E_All_Data_(Normalized).zip"
)


def main():

    with zipfile.ZipFile(ZIP_FILE, "r") as zip_file:

        print("--- FAOSTAT ZIP CONTENTS ---")

        for file in zip_file.namelist():
            print(file)

        print("\n--- FILE DETAILS ---")

        for file in zip_file.infolist():
            print(
                f"Name: {file.filename} | "
                f"Size: {file.file_size / (1024 * 1024):.2f} MB"
            )


if __name__ == "__main__":
    main()
