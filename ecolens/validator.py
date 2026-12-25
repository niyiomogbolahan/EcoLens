
"""
Validates restaurant resource-consumption data.
"""

import pandas as pd


REQUIRED_COLUMNS = [
    "date",
    "electricity_kwh",
    "water_litres",
    "fuel_litres",
    "customers_served"
]

NUMERIC_COLUMNS = [
    "electricity_kwh",
    "water_litres",
    "fuel_litres",
    "customers_served"
]


def validate_data(data):
    """
    Check that restaurant data contains the required columns
    and valid resource-consumption values.

    Returns:
        A validated copy of the DataFrame.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("The dataset contains no records.")

    # Check that all required columns exist.
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Work on a copy so the original data remains unchanged.
    validated_data = data.copy()

    # Support standard dates and Excel date serial numbers.
    raw_dates = validated_data["date"].astype("string").str.strip()

    numeric_mask = raw_dates.str.fullmatch(
        r"\d+(?:\.\d+)?",
        na=False
    )

    parsed_dates = pd.Series(
        pd.NaT,
        index=validated_data.index,
        dtype="datetime64[ns]"
    )

    # Handle Excel serial date numbers.
    if numeric_mask.any():
        excel_dates = pd.to_numeric(
            raw_dates[numeric_mask],
            errors="coerce"
        )

        parsed_dates.loc[numeric_mask] = pd.to_datetime(
            excel_dates,
            unit="D",
            origin="1899-12-30",
            errors="coerce"
        )

    # Handle ordinary date formats.
    if (~numeric_mask).any():
        parsed_dates.loc[~numeric_mask] = pd.to_datetime(
            raw_dates[~numeric_mask],
            format="mixed",
            dayfirst=True,
            errors="coerce"
        )

    validated_data["date"] = parsed_dates

    if validated_data["date"].isna().any():
        raise ValueError(
            "The date column contains invalid or missing dates."
        )

    # Validate numerical columns.
    for column in NUMERIC_COLUMNS:

        validated_data[column] = pd.to_numeric(
            validated_data[column],
            errors="coerce"
        )

        if validated_data[column].isna().any():
            raise ValueError(
                f"The {column} column contains invalid or missing values."
            )

        if (validated_data[column] < 0).any():
            raise ValueError(
                f"The {column} column cannot contain negative values."
            )

    # Customers served must be whole numbers.
    if (
        validated_data["customers_served"] % 1 != 0
    ).any():
        raise ValueError(
            "Customers served must contain whole numbers."
        )

    return validated_data
