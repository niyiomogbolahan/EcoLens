
import json
import pytest

from ecolens.report_generator import generate_report, export_report


def create_analysis():
    return {
        "total_days": 10,
        "total_customers": 500,
        "total_electricity_kwh": 1000,
        "total_water_litres": 5000,
        "total_fuel_litres": 100,
        "electricity_per_customer": 2,
        "water_per_customer": 10,
        "fuel_per_customer": 0.2
    }


def create_recommendations():
    return [
        {
            "resource": "Electricity",
            "priority": "High",
            "message": "Inspect refrigeration equipment."
        }
    ]


def test_report_is_generated_successfully():
    report = generate_report(
        create_analysis(),
        create_recommendations()
    )

    assert report["report_title"] == "EcoLens Sustainability Report"
    assert "generated_at" in report
    assert "resource_consumption" in report


def test_reporting_summary_is_correct():
    report = generate_report(
        create_analysis(),
        create_recommendations()
    )

    assert report["reporting_summary"]["days_analyzed"] == 10
    assert report["reporting_summary"]["customers_served"] == 500


def test_resource_consumption_is_included():
    report = generate_report(
        create_analysis(),
        create_recommendations()
    )

    assert report["resource_consumption"]["electricity"]["total_kwh"] == 1000
    assert report["resource_consumption"]["water"]["total_litres"] == 5000


def test_recommendations_are_included():
    report = generate_report(
        create_analysis(),
        create_recommendations()
    )

    assert len(report["recommendations"]) == 1
    assert report["recommendations"][0]["resource"] == "Electricity"


def test_anomaly_count_is_included():
    import pandas as pd

    anomaly_data = pd.DataFrame({
        "anomaly_status": ["Normal", "Anomaly", "Normal", "Anomaly"]
    })

    report = generate_report(
        create_analysis(),
        create_recommendations(),
        anomaly_data
    )

    assert report["anomaly_summary"]["unusual_records_detected"] == 2


def test_report_can_be_exported(tmp_path):
    report = generate_report(
        create_analysis(),
        create_recommendations()
    )

    file_path = tmp_path / "report.json"

    export_report(report, file_path)

    assert file_path.exists()

    with open(file_path, encoding="utf-8") as file:
        saved_report = json.load(file)

    assert saved_report["report_title"] == "EcoLens Sustainability Report"


def test_invalid_analysis_is_rejected():
    with pytest.raises(TypeError):
        generate_report("invalid", [])


def test_missing_analysis_metrics_are_rejected():
    with pytest.raises(ValueError):
        generate_report({}, [])


def test_invalid_recommendations_are_rejected():
    with pytest.raises(TypeError):
        generate_report(create_analysis(), "invalid")
