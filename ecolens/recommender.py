
"""
Generates practical resource-efficiency recommendations.
"""


def generate_recommendations(analysis, anomaly_data=None):
    """
    Generate recommendations based on resource-consumption metrics.

    Args:
        analysis: Dictionary returned by analyze_data().
        anomaly_data: Optional DataFrame returned by detect_anomalies().

    Returns:
        A list of recommendation dictionaries.
    """

    if not isinstance(analysis, dict):
        raise TypeError("Analysis must be a dictionary.")

    required_metrics = [
        "electricity_per_customer",
        "water_per_customer",
        "fuel_per_customer"
    ]

    missing_metrics = [
        metric for metric in required_metrics
        if metric not in analysis
    ]

    if missing_metrics:
        raise ValueError(
            f"Missing required metrics: {missing_metrics}"
        )

    recommendations = []

    electricity = analysis["electricity_per_customer"]
    water = analysis["water_per_customer"]
    fuel = analysis["fuel_per_customer"]

    # Electricity recommendation
    if electricity is not None and electricity > 3:
        recommendations.append({
            "resource": "Electricity",
            "priority": "High",
            "message": (
                "Electricity consumption per customer is relatively high. "
                "Inspect refrigeration, air conditioning and kitchen equipment."
            )
        })

    # Water recommendation
    if water is not None and water > 10:
        recommendations.append({
            "resource": "Water",
            "priority": "High",
            "message": (
                "Water consumption per customer is relatively high. "
                "Inspect taps, plumbing and cleaning practices."
            )
        })

    # Generator fuel recommendation
    if fuel is not None and fuel > 0.5:
        recommendations.append({
            "resource": "Generator Fuel",
            "priority": "Medium",
            "message": (
                "Generator fuel consumption per customer is relatively high. "
                "Review generator operating hours and maintenance."
            )
        })

    # Anomaly recommendation
    if anomaly_data is not None:
        if "anomaly_status" not in anomaly_data.columns:
            raise ValueError(
                "Anomaly data must contain an anomaly_status column."
            )

        anomaly_count = (
            anomaly_data["anomaly_status"] == "Anomaly"
        ).sum()

        if anomaly_count > 0:
            recommendations.append({
                "resource": "General",
                "priority": "High",
                "message": (
                    f"{anomaly_count} unusual consumption record(s) detected. "
                    "Investigate these dates to understand possible causes."
                )
            })

    # General recommendation when no issues are flagged
    if not recommendations:
        recommendations.append({
            "resource": "General",
            "priority": "Low",
            "message": (
                "No resource-efficiency concerns were flagged by the current "
                "rules. Continue monitoring consumption regularly."
            )
        })

    return recommendations
