
import pandas as pd
import pytest

from ecolens.data_loader import load_data


def test_load_data_successfully(tmp_path):
    # Create a sample CSV file for testing
    csv_file = tmp_path / "restaurant_data.csv"

    csv_file.write_text(
        "date,electricity_kwh,water_litres,fuel_litres,customers_served\n"
        "2026-12-01,85,420,12,65\n"
        "2026-12-02,91,450,14,72\n"
    )

    # Load the CSV file
    data = load_data(csv_file)

    # Check that the data was loaded correctly
    assert isinstance(data, pd.DataFrame)
    assert len(data) == 2
    assert "electricity_kwh" in data.columns


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_data("missing_file.csv")


def test_reject_non_csv_file(tmp_path):
    text_file = tmp_path / "restaurant_data.txt"
    text_file.write_text("This is not a CSV file.")

    with pytest.raises(ValueError):
        load_data(text_file)


def test_reject_empty_csv(tmp_path):
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("")

    with pytest.raises(ValueError):
        load_data(empty_file)
