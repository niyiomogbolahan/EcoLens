
import pandas as pd
import pytest

from ecolens.validator import validate_data


def create_valid_data():
    return pd.DataFrame({
        "date": ["2026-12-01", "2026-12-02"],
        "electricity_kwh": [85, 91],
        "water_litres": [420, 450],
        "fuel_litres": [12, 14],
        "customers_served": [65, 72]
    })


def test_valid_data_passes():
    data = create_valid_data()

    result = validate_data(data)

    assert len(result) == 2
    assert pd.api.types.is_datetime64_any_dtype(result["date"])


def test_missing_column_is_rejected():
    data = create_valid_data()
    data = data.drop(columns=["water_litres"])

    with pytest.raises(ValueError):
        validate_data(data)


def test_invalid_date_is_rejected():
    data = create_valid_data()
    data.loc[0, "date"] = "not-a-date"

    with pytest.raises(ValueError):
        validate_data(data)


def test_non_numeric_consumption_is_rejected():
    data = create_valid_data()

    data["electricity_kwh"] = data["electricity_kwh"].astype(object)
    data.loc[0, "electricity_kwh"] = "unknown"

    with pytest.raises(ValueError):
        validate_data(data)


def test_negative_consumption_is_rejected():
    data = create_valid_data()
    data.loc[0, "water_litres"] = -100

    with pytest.raises(ValueError):
        validate_data(data)


def test_fractional_customer_count_is_rejected():
    data = create_valid_data()

    data["customers_served"] = data["customers_served"].astype(float)
    data.loc[0, "customers_served"] = 65.5

    with pytest.raises(ValueError):
        validate_data(data)


def test_original_data_is_not_modified():
    data = create_valid_data()
    original_date = data.loc[0, "date"]

    validate_data(data)

    assert data.loc[0, "date"] == original_date


def test_validate_iso_date():
    data = create_valid_data()
    data["date"] = ["2026-11-01", "2026-11-02"]

    result = validate_data(data)

    assert pd.api.types.is_datetime64_any_dtype(result["date"])


def test_validate_day_first_date():
    data = create_valid_data()
    data["date"] = ["01/11/2026", "02/11/2026"]

    result = validate_data(data)

    assert result["date"].iloc[0] == pd.Timestamp("2026-11-01")


def test_validate_excel_serial_date():
    data = create_valid_data()
    data["date"] = [46327, 46328]

    result = validate_data(data)

    assert result["date"].iloc[0] == pd.Timestamp("2026-11-01")


def test_validate_invalid_date():
    data = create_valid_data()
    data["date"] = ["invalid-date", "2026-11-02"]

    with pytest.raises(ValueError):
        validate_data(data)
