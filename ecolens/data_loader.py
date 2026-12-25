
"""
Handles loading restaurant resource-consumption data from CSV files.
"""

import pandas as pd
from pathlib import Path


def load_data(file_path):
    """
    Load a CSV file and return its contents as a DataFrame.

    Args:
        file_path: Location of the CSV file.

    Returns:
        A pandas DataFrame containing the restaurant data.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_path.suffix.lower() != ".csv":
        raise ValueError("EcoLens currently supports CSV files only.")

    try:
        data = pd.read_csv(file_path)
    except pd.errors.EmptyDataError:
        raise ValueError("The uploaded CSV file is empty.")

    if data.empty:
        raise ValueError("The uploaded CSV file contains no records.")

    return data
