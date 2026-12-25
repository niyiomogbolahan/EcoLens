
import pandas as pd
import pytest

from ecolens.forecaster import forecast_resources


def create_sample_data():
    return pd.DataFrame({
        "date": pd.date_range("2026-12-01", periods=10, freq="D"),
        "electricity_kwh": [100, 110, 120, 130, 140, 150, 160, 170, 180, 190],
        "water_litres": [400, 410, 420, 430, 440, 450, 460, 470, 480, 490],
        "fuel_litres": [10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
    })


def test_forecast_returns_requested_number_of_days():
    data = create_sample_data()

    result = forecast_resources(data, days=7)

    assert len(result) == 7


def test_forecast_contains_required_columns():
    data = create_sample_data()

    result = forecast_resources(data)

    assert "date" in result.columns
    assert "electricity_kwh" in result.columns
    assert "water_litres" in result.columns
    assert "fuel_litres" in result.columns


def test_forecast_dates_follow_last_record():
    data = create_sample_data()

    result = forecast_resources(data, days=3)

    assert result.iloc[0]["date"] == pd.Timestamp("2026-12-11")
    assert result.iloc[-1]["date"] == pd.Timestamp("2026-12-13")


def test_forecast_detects_upward_trend():
    data = create_sample_data()

    result = forecast_resources(data, days=1)

    assert result.iloc[0]["electricity_kwh"] == pytest.approx(200)
    assert result.iloc[0]["water_litres"] == pytest.approx(500)
    assert result.iloc[0]["fuel_litres"] == pytest.approx(20)


def test_forecast_does_not_modify_original_data():
    data = create_sample_data()
    original_columns = list(data.columns)

    forecast_resources(data)

    assert list(data.columns) == original_columns


def test_small_dataset_is_rejected():
    data = create_sample_data().head(5)

    with pytest.raises(ValueError):
        forecast_resources(data)


def test_invalid_forecast_period_is_rejected():
    data = create_sample_data()

    with pytest.raises(ValueError):
        forecast_resources(data, days=0)


def test_missing_columns_are_rejected():
    data = create_sample_data().drop(columns=["fuel_litres"])

    with pytest.raises(ValueError):
        forecast_resources(data)
