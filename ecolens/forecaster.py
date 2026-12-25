
"""
Forecasts future restaurant resource consumption using Linear Regression.
"""

import pandas as pd
from sklearn.linear_model import LinearRegression


RESOURCE_COLUMNS = [
    "electricity_kwh",
    "water_litres",
    "fuel_litres"
]


def forecast_resources(data, days=7):
    """
    Forecast future resource consumption.

    Args:
        data: A validated pandas DataFrame.
        days: Number of future days to forecast.

    Returns:
        A DataFrame containing predicted resource consumption.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Cannot forecast from an empty dataset.")

    if not isinstance(days, int) or isinstance(days, bool) or days < 1:
        raise ValueError("Forecast days must be a positive whole number.")

    if len(data) < 7:
        raise ValueError(
            "At least 7 historical records are required for forecasting."
        )

    required_columns = ["date"] + RESOURCE_COLUMNS

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    # Work on a copy to protect the original dataset.
    historical_data = data.copy()

    historical_data["date"] = pd.to_datetime(
        historical_data["date"],
        errors="coerce"
    )

    if historical_data["date"].isna().any():
        raise ValueError("The dataset contains invalid dates.")

    if historical_data["date"].nunique() < 2:
        raise ValueError("At least two different dates are required.")

    for column in RESOURCE_COLUMNS:
        historical_data[column] = pd.to_numeric(
            historical_data[column],
            errors="coerce"
        )

        if historical_data[column].isna().any():
            raise ValueError(
                f"The {column} column contains invalid values."
            )

        if not historical_data[column].map(
            lambda value: pd.notna(value) and abs(value) != float("inf")
        ).all():
            raise ValueError(
                f"The {column} column contains non-finite values."
            )

        if (historical_data[column] < 0).any():
            raise ValueError(
                f"The {column} column cannot contain negative values."
            )

    # Sort records chronologically.
    historical_data = historical_data.sort_values("date")

    # Convert dates into numbers representing days since the first record.
    start_date = historical_data["date"].min()

    historical_data["day_number"] = (
        historical_data["date"] - start_date
    ).dt.days

    X = historical_data[["day_number"]]

    # Generate future dates.
    last_date = historical_data["date"].max()

    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1),
        periods=days,
        freq="D"
    )

    future_day_numbers = (
        future_dates - start_date
    ).days

    future_X = pd.DataFrame({
        "day_number": future_day_numbers
    })

    # Train one regression model for each resource.
    forecasts = {
        "date": future_dates
    }

    for column in RESOURCE_COLUMNS:
        model = LinearRegression()

        model.fit(X, historical_data[column])

        predictions = model.predict(future_X)

        # Consumption cannot be negative.
        forecasts[column] = predictions.clip(min=0)

    return pd.DataFrame(forecasts)
