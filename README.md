# EcoLens 🌱
### Sustainability Intelligence for Restaurants

EcoLens is a sustainability intelligence dashboard designed to help restaurants monitor, understand and improve their resource consumption.

It analyses electricity, water and generator fuel usage alongside customer activity, helping restaurant operators identify unusual consumption patterns, understand resource efficiency and make more informed operational decisions.

## 🎯 The Problem

Restaurants consume significant amounts of electricity, water and fuel in their daily operations. However, many businesses lack accessible tools to monitor consumption patterns, identify unusual usage and understand how efficiently they use these resources.

Without proper monitoring, resource inefficiencies can go unnoticed, potentially increasing operational costs and environmental impact.

## 💡 Our Solution

EcoLens provides a centralised dashboard that transforms restaurant resource-consumption records into actionable insights.

By combining data analysis, anomaly detection, forecasting and rule-based recommendations, EcoLens helps restaurant operators better understand their resource usage.


## 📸 Application Preview

### Dashboard Overview
![EcoLens Dashboard](screenshots/overview.png)

### Resource Forecasting
![EcoLens Forecasting](screenshots/forecasting.png)

### Anomaly Detection
![EcoLens Anomaly Detection](screenshots/anomalies.png)


## ✨ Key Features

- **Resource Analytics:** Monitor electricity, water and generator fuel consumption over time.
- **Consumption per Customer:** Understand resource usage relative to the number of customers served.
- **Anomaly Detection:** Identify unusual consumption patterns using Isolation Forest.
- **Resource Forecasting:** Forecast the next seven days of electricity, water and fuel consumption using Linear Regression.
- **Forecast Evaluation:** Evaluate historical forecast performance using Mean Absolute Error (MAE) and Weighted Absolute Percentage Error (WAPE).
- **Smart Recommendations:** Receive practical, rule-based suggestions based on resource consumption and detected anomalies.
- **Sustainability Reporting:** Generate structured reports and export them in JSON format.
- **Data Validation:** Detect missing, invalid or inconsistent data before analysis.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive dashboard |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Scikit-learn | Anomaly detection and forecasting |
| Plotly | Interactive visualisations |
| Pytest | Automated testing |

## 📊 Data Requirements

EcoLens accepts restaurant consumption data in CSV format.

The dataset should contain these five columns:

| Column | Description |
|---|---|
| `date` | Date of the recorded activity |
| `electricity_kwh` | Electricity consumption in kWh |
| `water_litres` | Water consumption in litres |
| `fuel_litres` | Generator fuel consumption in litres |
| `customers_served` | Number of customers served |

Dates can be provided in ISO format (`YYYY-MM-DD`), day-first date format (`DD/MM/YYYY`) or supported Excel date serial format.

**Important:** At least seven historical records are required for forecasting. The dashboard requires sufficient historical records for anomaly detection and forecast evaluation.

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/EcoLens.git
cd EcoLens
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🧪 Running Tests

EcoLens includes automated tests covering its core modules.

Run the test suite with:

```bash
python -m pytest -v
```

The current project test suite contains **52 passing tests**.

## 🏗️ Project Structure

```text
ecolens/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   └── sample_restaurant_data.csv
│
├── ecolens/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── validator.py
│   ├── analyzer.py
│   ├── anomaly_detector.py
│   ├── forecaster.py
│   ├── recommender.py
│   └── report_generator.py
│
└── tests/
    ├── test_analyzer.py
    ├── test_anomaly.py
    ├── test_data_loader.py
    ├── test_forecaster.py
    ├── test_recommender.py
    ├── test_report_generator.py
    └── test_validator.py
```

## 🔍 How It Works

1. **Data Upload:** The user uploads a restaurant's CSV consumption records.
2. **Data Validation:** EcoLens checks the dataset for missing, invalid and inconsistent values.
3. **Data Analysis:** The application calculates total consumption and resource usage per customer.
4. **Anomaly Detection:** Isolation Forest identifies unusual consumption patterns.
5. **Forecasting:** Linear Regression estimates resource consumption over the next seven days.
6. **Recommendations:** The system generates suggestions based on predefined consumption thresholds and detected anomalies.
7. **Reporting:** Users can review their findings and export sustainability reports.

## ⚠️ Limitations

- Forecasts are based on historical consumption patterns and may not account for sudden operational changes, seasonal effects or external factors.
- Anomaly detection identifies unusual patterns but does not independently establish their causes.
- Recommendations are rule-based and should be interpreted alongside actual restaurant operating conditions.
- Forecast evaluation results depend on the available historical data and do not guarantee future predictive performance.
- Environmental benefits and financial savings are not automatically established by the system.

## 🌍 Project Vision

EcoLens aims to make sustainability monitoring more accessible to restaurants by turning everyday operational data into useful insights.

The broader vision is to help businesses understand their resource consumption, recognise inefficiencies and make better-informed decisions towards more sustainable operations.

---

**EcoLens — Turning resource data into sustainability insights.**