
import pandas as pd
import pytest

from ecolens.analyzer import analyze_data


def create_sample_data():
    return pd.DataFrame({
        "date": ["2026-12-01", "2026-12-02"],
        "electricity_kwh": [100, 200],
        "water_litres": [400, 600],
        "fuel_litres": [10, 20],
        "customers_served": [50, 100]
    })


def test_total_resource_consumption():
    data = create_sample_data()

    result = analyze_data(data)

    assert result["total_electricity_kwh"] == 300
    assert result["total_water_litres"] == 1000
    assert result["total_fuel_litres"] == 30


def test_total_customers_and_days():
    data = create_sample_data()

    result = analyze_data(data)

    assert result["total_customers"] == 150
    assert result["total_days"] == 2


def test_average_daily_consumption():
    data = create_sample_data()

    result = analyze_data(data)

    assert result["average_daily_electricity_kwh"] == 150
    assert result["average_daily_water_litres"] == 500
    assert result["average_daily_fuel_litres"] == 15


def test_resource_consumption_per_customer():
    data = create_sample_data()

    result = analyze_data(data)

    assert result["electricity_per_customer"] == 2
    assert result["water_per_customer"] == pytest.approx(6.6666667)
    assert result["fuel_per_customer"] == pytest.approx(0.2)


def test_zero_customers_does_not_cause_division_error():
    data = create_sample_data()
    data["customers_served"] = [0, 0]

    result = analyze_data(data)

    assert result["electricity_per_customer"] is None
    assert result["water_per_customer"] is None
    assert result["fuel_per_customer"] is None


def test_empty_dataset_is_rejected():
    data = pd.DataFrame()

    with pytest.raises(ValueError):
        analyze_data(data)
