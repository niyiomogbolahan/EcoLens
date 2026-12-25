
"""
Generates structured sustainability reports for EcoLens.
"""

import json
from datetime import datetime, timezone


def generate_report(analysis, recommendations, anomaly_data=None):
    """
    Generate a structured sustainability report.

    Args:
        analysis: Resource metrics from analyze_data().
        recommendations: Suggestions from generate_recommendations().
        anomaly_data: Optional results from detect_anomalies().

    Returns:
        A dictionary containing the sustainability report.
    """

    if not isinstance(analysis, dict):
        raise TypeError("Analysis must be a dictionary.")

    if not isinstance(recommendations, list):
        raise TypeError("Recommendations must be a list.")

    required_metrics = [
        "total_days",
        "total_customers",
        "total_electricity_kwh",
        "total_water_litres",
        "total_fuel_litres",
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
            f"Missing required analysis metrics: {missing_metrics}"
        )

    anomaly_count = 0

    if anomaly_data is not None:
        if "anomaly_status" not in anomaly_data.columns:
            raise ValueError(
                "Anomaly data must contain an anomaly_status column."
            )

        anomaly_count = int(
            (anomaly_data["anomaly_status"] == "Anomaly").sum()
        )

    report = {
        "report_title": "EcoLens Sustainability Report",
        "generated_at": datetime.now(timezone.utc).isoformat(),

        "reporting_summary": {
            "days_analyzed": int(analysis["total_days"]),
            "customers_served": int(analysis["total_customers"])
        },

        "resource_consumption": {
            "electricity": {
                "total_kwh": float(
                    analysis["total_electricity_kwh"]
                ),
                "per_customer_kwh": (
                    None
                    if analysis["electricity_per_customer"] is None
                    else float(analysis["electricity_per_customer"])
                )
            },
            "water": {
                "total_litres": float(
                    analysis["total_water_litres"]
                ),
                "per_customer_litres": (
                    None
                    if analysis["water_per_customer"] is None
                    else float(analysis["water_per_customer"])
                )
            },
            "generator_fuel": {
                "total_litres": float(
                    analysis["total_fuel_litres"]
                ),
                "per_customer_litres": (
                    None
                    if analysis["fuel_per_customer"] is None
                    else float(analysis["fuel_per_customer"])
                )
            }
        },

        "anomaly_summary": {
            "unusual_records_detected": anomaly_count
        },

        "recommendations": recommendations
    }

    return report


def export_report(report, file_path):
    """
    Export a generated report to a JSON file.
    """

    if not isinstance(report, dict):
        raise TypeError("Report must be a dictionary.")

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    return file_path
