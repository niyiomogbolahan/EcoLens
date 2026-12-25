
import pandas as pd
import pytest

from ecolens.recommender import generate_recommendations


def create_analysis():
    return {
        "electricity_per_customer": 2,
        "water_per_customer": 6,
        "fuel_per_customer": 0.2
    }


def test_high_electricity_generates_recommendation():
    analysis = create_analysis()
    analysis["electricity_per_customer"] = 5

    result = generate_recommendations(analysis)

    assert any(
        item["resource"] == "Electricity"
        for item in result
    )


def test_high_water_generates_recommendation():
    analysis = create_analysis()
    analysis["water_per_customer"] = 15

    result = generate_recommendations(analysis)

    assert any(
        item["resource"] == "Water"
        for item in result
    )


def test_high_fuel_generates_recommendation():
    analysis = create_analysis()
    analysis["fuel_per_customer"] = 1

    result = generate_recommendations(analysis)

    assert any(
        item["resource"] == "Generator Fuel"
        for item in result
    )


def test_anomalies_generate_recommendation():
    analysis = create_analysis()

    anomaly_data = pd.DataFrame({
        "anomaly_status": ["Normal", "Anomaly", "Normal"]
    })

    result = generate_recommendations(analysis, anomaly_data)

    assert any(
        "unusual consumption" in item["message"]
        for item in result
    )


def test_no_issues_generates_general_recommendation():
    analysis = create_analysis()

    result = generate_recommendations(analysis)

    assert len(result) == 1
    assert result[0]["priority"] == "Low"


def test_missing_metrics_are_rejected():
    analysis = {"electricity_per_customer": 2}

    with pytest.raises(ValueError):
        generate_recommendations(analysis)


def test_invalid_analysis_type_is_rejected():
    with pytest.raises(TypeError):
        generate_recommendations("invalid")


def test_missing_anomaly_column_is_rejected():
    analysis = create_analysis()
    anomaly_data = pd.DataFrame({"status": ["Normal"]})

    with pytest.raises(ValueError):
        generate_recommendations(analysis, anomaly_data)
