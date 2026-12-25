
import pandas as pd
import pytest

from ecolens.anomaly_detector import detect_anomalies


def create_sample_data():
    return pd.DataFrame({
        "electricity_kwh": [100, 102, 98, 101, 99, 103, 100, 98, 102, 101,
                            99, 100, 103, 98, 101, 99, 102, 100, 101, 100],
        "water_litres": [400, 410, 390, 405, 395, 415, 400, 390, 410, 405,
                         395, 400, 415, 390, 405, 395, 410, 400, 405, 400],
        "fuel_litres": [10, 11, 10, 10, 11, 10, 10, 11, 10, 10,
                        11, 10, 10, 11, 10, 10, 11, 10, 10, 10],
        "customers_served": [50] * 20
    })


def test_anomaly_detector_returns_results():
    data = create_sample_data()

    result = detect_anomalies(data)

    assert len(result) == 20
    assert "anomaly_status" in result.columns
    assert "anomaly_score" in result.columns


def test_unusual_consumption_is_detected():
    data = create_sample_data()

    # Introduce an unusually high electricity reading.
    data.loc[19, "electricity_kwh"] = 1000

    result = detect_anomalies(data)

    assert result.loc[19, "anomaly_status"] == "Anomaly"


def test_original_data_is_not_modified():
    data = create_sample_data()
    original_columns = list(data.columns)

    detect_anomalies(data)

    assert list(data.columns) == original_columns


def test_small_dataset_is_rejected():
    data = create_sample_data().head(5)

    with pytest.raises(ValueError):
        detect_anomalies(data)


def test_invalid_contamination_is_rejected():
    data = create_sample_data()

    with pytest.raises(ValueError):
        detect_anomalies(data, contamination=0.8)


def test_missing_columns_are_rejected():
    data = create_sample_data().drop(columns=["water_litres"])

    with pytest.raises(ValueError):
        detect_anomalies(data)
