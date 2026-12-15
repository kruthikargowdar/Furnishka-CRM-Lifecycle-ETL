from pathlib import Path
import logging
import pandas as pd

# Find the main project directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Location of raw CSV files
RAW_DIR = BASE_DIR / "data" / "raw"

# Files required by the assignment
FILES = {
    "leads": "leads.csv",
    "activities": "activities.csv",
    "opportunities": "opportunities.csv",
    "orders": "orders.csv",
    "tickets": "tickets.csv"
}

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def extract_data():
    datasets = {}

    for table_name, filename in FILES.items():

        file_path = RAW_DIR / filename

        # Check whether the file exists
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

        # Read all columns as text to avoid changing raw values
        df = pd.read_csv(
            file_path,
            dtype=str,
            keep_default_na=False
        )

        datasets[table_name] = df

        logging.info(
            "Extracted %s: %d rows, %d columns",
            table_name,
            len(df),
            len(df.columns)
        )

    return datasets


if __name__ == "__main__":
    data = extract_data()

    print("\nExtraction completed successfully!")
    print("Tables extracted:", list(data.keys()))