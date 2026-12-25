
"""
Calculates resource-consumption metrics for EcoLens.
"""


def analyze_data(data):
    """
    Calculate resource consumption and efficiency metrics.

    Args:
        data: A validated pandas DataFrame.

    Returns:
        A dictionary containing summary statistics.
    """

    if data.empty:
        raise ValueError("Cannot analyze an empty dataset.")

    # Calculate total consumption
    total_electricity = data["electricity_kwh"].sum()
    total_water = data["water_litres"].sum()
    total_fuel = data["fuel_litres"].sum()
    total_customers = data["customers_served"].sum()

    # Calculate the number of recorded days
    total_days = len(data)

    # Calculate average daily consumption
    average_electricity = total_electricity / total_days
    average_water = total_water / total_days
    average_fuel = total_fuel / total_days

    # Calculate resource consumption per customer
    if total_customers > 0:
        electricity_per_customer = total_electricity / total_customers
        water_per_customer = total_water / total_customers
        fuel_per_customer = total_fuel / total_customers
    else:
        electricity_per_customer = None
        water_per_customer = None
        fuel_per_customer = None

    return {
        "total_days": total_days,
        "total_customers": total_customers,

        "total_electricity_kwh": total_electricity,
        "total_water_litres": total_water,
        "total_fuel_litres": total_fuel,

        "average_daily_electricity_kwh": average_electricity,
        "average_daily_water_litres": average_water,
        "average_daily_fuel_litres": average_fuel,

        "electricity_per_customer": electricity_per_customer,
        "water_per_customer": water_per_customer,
        "fuel_per_customer": fuel_per_customer
    }
