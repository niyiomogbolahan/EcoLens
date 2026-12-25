
"""
Detects unusual resource-consumption patterns using Isolation Forest.
"""

import pandas as pd
from sklearn.ensemble import IsolationForest


REQUIRED_COLUMNS = [
    "electricity_kwh",
    "water_litres",
    "fuel_litres",
    "customers_served"
]


def detect_anomalies(data, contamination=0.05):
    """
    Identify unusual resource-consumption patterns.

    Args:
        data: A validated pandas DataFrame.
        contamination: Expected proportion of unusual records.

    Returns:
        A copy of the DataFrame with anomaly labels and scores.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Cannot detect anomalies in an empty dataset.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if len(data) < 10:
        raise ValueError(
            "At least 10 records are required for anomaly detection."
        )

    if not 0 < contamination <= 0.5:
        raise ValueError(
            "Contamination must be greater than 0 and at most 0.5."
        )

    # Calculate resource consumption per customer.
    customers = data["customers_served"]

    features = pd.DataFrame(index=data.index)

    resource_columns = {
        "electricity_per_customer": "electricity_kwh",
        "water_per_customer": "water_litres",
        "fuel_per_customer": "fuel_litres"
    }

    for feature_name, resource_column in resource_columns.items():

        per_customer = (
            data[resource_column] /
            customers.where(customers > 0)
        )

        # For zero-customer days, use total consumption instead.
        features[feature_name] = per_customer.fillna(
            data[resource_column]
        )

    # Include customer numbers to help identify unusual combinations.
    features["customers_served"] = customers

    # Create and train the Isolation Forest model.
    model = IsolationForest(
        n_estimators=200,
        contamination=contamination,
        random_state=42
    )

    predictions = model.fit_predict(features)

    # Add the results without changing the original dataset.
    results = data.copy()

    results["anomaly_status"] = [
        "Anomaly" if prediction == -1 else "Normal"
        for prediction in predictions
    ]

    # Higher scores indicate more unusual observations.
    results["anomaly_score"] = -model.decision_function(features)

    return results
