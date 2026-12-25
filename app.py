
"""
EcoLens - Sustainability Intelligence Dashboard
"""

import json
import os
import tempfile

import pandas as pd
import plotly.express as px
import streamlit as st

from ecolens.data_loader import load_data
from ecolens.validator import validate_data
from ecolens.analyzer import analyze_data
from ecolens.anomaly_detector import detect_anomalies
from ecolens.recommender import generate_recommendations
from ecolens.report_generator import generate_report
from ecolens.forecaster import forecast_resources


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="EcoLens | Sustainability Intelligence",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. CUSTOM CSS
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #F4F7F3;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background-color: #173B30;
    border-right: 1px solid #244D40;
}

[data-testid="stSidebar"] * {
    color: #F3F8F4;
}

[data-testid="stSidebar"] .stRadio label {
    padding: 8px 10px;
    border-radius: 8px;
}

[data-testid="stSidebar"] .stRadio label:hover {
    background-color: #285442;
}

[data-testid="stFileUploader"] {
    background-color: #FFFFFF;
    border: 1px dashed #A9C6AD;
    border-radius: 12px;
    padding: 12px;
}

h1, h2, h3 {
    color: #173B30;
    font-weight: 700;
}

p {
    color: #52635A;
}

div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E5ECE5;
    padding: 18px;
    border-radius: 14px;
    box-shadow: 0 2px 8px rgba(23, 59, 48, 0.035);
}

div[data-testid="stMetricLabel"] {
    color: #65766B;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #173B30;
    font-weight: 700;
}

div[data-testid="stPlotlyChart"] {
    background-color: #FFFFFF;
    border: 1px solid #E5ECE5;
    border-radius: 14px;
    padding: 10px;
}

.ecolens-brand {
    font-size: 27px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -1px;
}

.ecolens-tagline {
    color: #B8D2C0;
    font-size: 12px;
    letter-spacing: 1.5px;
    font-weight: 600;
}

.dashboard-header {
    background: linear-gradient(115deg, #173B30, #285B43);
    padding: 28px 32px;
    border-radius: 18px;
    margin-bottom: 26px;
    color: white;
}

.dashboard-header h1 {
    color: white;
    font-size: 30px;
    margin-bottom: 5px;
}

.dashboard-header p {
    color: #D4E6D8;
    margin-bottom: 0;
}

.info-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E5ECE5;
    margin-bottom: 12px;
}

.info-card h4 {
    color: #173B30;
    margin-bottom: 8px;
}

.info-card p {
    color: #65766B;
    margin-bottom: 0;
}

.status-pill {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 30px;
    background: #E2F1E4;
    color: #28613E;
    font-size: 11px;
    font-weight: 700;
}

div.stButton > button {
    background-color: #285B43;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    padding: 9px 18px;
}

div.stButton > button:hover {
    background-color: #173B30;
    color: white;
    border: none;
}

hr {
    border-color: #E2EAE2;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. SHARED CONFIGURATION
# ==================================================

RESOURCE_OPTIONS = {
    "Electricity": {
        "column": "electricity_kwh",
        "unit": "kWh",
        "color": "#39865C"
    },
    "Water": {
        "column": "water_litres",
        "unit": "Litres",
        "color": "#5B9DB5"
    },
    "Generator Fuel": {
        "column": "fuel_litres",
        "unit": "Litres",
        "color": "#B28B53"
    }
}


# ==================================================
# 4. HELPER FUNCTIONS
# ==================================================

def show_header(title, description):
    """Display the shared dashboard header."""

    st.markdown(f"""
    <div class="dashboard-header">
        <h1>{title}</h1>
        <p>{description}</p>
    </div>
    """, unsafe_allow_html=True)


def create_resource_chart(
    dataframe,
    column,
    title,
    unit,
    color,
    chart_type="line"
):
    """Create a consistent resource-consumption chart."""

    if chart_type == "area":

        fig = px.area(
            dataframe,
            x="date",
            y=column,
            markers=True,
            color_discrete_sequence=[color]
        )

    elif chart_type == "bar":

        fig = px.bar(
            dataframe,
            x="date",
            y=column,
            color_discrete_sequence=[color]
        )

    else:

        fig = px.line(
            dataframe,
            x="date",
            y=column,
            markers=True,
            color_discrete_sequence=[color]
        )

    fig.update_layout(
        title=title,
        xaxis_title=None,
        yaxis_title=f"Consumption ({unit})",
        plot_bgcolor="white",
        paper_bgcolor="white",
        hovermode="x unified",
        margin=dict(l=20, r=20, t=55, b=20)
    )

    return fig


def calculate_backtest(dataframe):
    """
    Evaluate forecasting performance using the final
    seven records as a holdout period.

    Returns:
        Dictionary containing evaluation results,
        or a warning message if evaluation is unavailable.
    """

    historical_data = dataframe.sort_values("date").copy()

    if len(historical_data) < 14:
        return {
            "available": False,
            "message": (
                "At least 14 historical records are required "
                "for this reliability check."
            )
        }

    training_data = historical_data.iloc[:-7].copy()
    actual_data = historical_data.iloc[-7:].copy()

    try:

        backtest_forecast = forecast_resources(
            training_data,
            days=7
        )

    except (ValueError, TypeError, KeyError) as error:

        return {
            "available": False,
            "message": f"Forecast evaluation failed: {error}"
        }

    predicted_dates = pd.to_datetime(
        backtest_forecast["date"]
    ).reset_index(drop=True)

    actual_dates = pd.to_datetime(
        actual_data["date"]
    ).reset_index(drop=True)

    if not predicted_dates.equals(actual_dates):

        return {
            "available": False,
            "message": (
                "The final seven records do not match the "
                "seven consecutive dates predicted by the model. "
                "A reliable comparison cannot be made. "
                "Check that your dataset contains consecutive "
                "daily records."
            )
        }

    results = []

    resource_names = {
        "electricity_kwh": "Electricity",
        "water_litres": "Water",
        "fuel_litres": "Generator Fuel"
    }

    for column, resource_name in resource_names.items():

        actual_values = actual_data[column].astype(float).to_numpy()

        predicted_values = (
            backtest_forecast[column].astype(float).to_numpy()
        )

        absolute_errors = abs(
            actual_values - predicted_values
        )

        mae = float(absolute_errors.mean())

        actual_total = float(abs(actual_values).sum())

        if actual_total > 0:

            wape = float(
                absolute_errors.sum() / actual_total * 100
            )

        else:
            wape = None

        results.append({
            "Resource": resource_name,
            "MAE": mae,
            "WAPE": wape
        })

    return {
        "available": True,
        "results": results,
        "training_days": len(training_data),
        "testing_days": len(actual_data)
    }


def show_welcome():
    """Display the welcome screen when no dataset is uploaded."""

    show_header(
        "Welcome to EcoLens 🌱",
        "Your resource efficiency and sustainability intelligence workspace."
    )

    st.markdown("## Make better resource decisions.")

    st.write(
        "EcoLens helps restaurants understand their resource consumption, "
        "identify unusual patterns and discover opportunities to operate "
        "more efficiently."
    )

    st.markdown("### What you can explore")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="info-card">
            <h4>⚡ Resource Analytics</h4>
            <p>Understand electricity, water and generator fuel consumption.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card">
            <h4>🔍 Anomaly Detection</h4>
            <p>Identify unusual resource-consumption patterns.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="info-card">
            <h4>💡 Smart Recommendations</h4>
            <p>Receive practical suggestions based on your data.</p>
        </div>
        """, unsafe_allow_html=True)

    st.info(
        "To begin, upload your restaurant CSV file using the sidebar."
    )

    st.markdown("### Getting started")

    st.write(
        "Your CSV should contain daily records with these columns:"
    )

    st.code(
        "date, electricity_kwh, water_litres, "
        "fuel_litres, customers_served",
        language="text"
    )

    st.caption(
        "Dates in ISO format (YYYY-MM-DD) are recommended. "
        "EcoLens also supports common day-first date formats "
        "and Excel serial dates."
    )


# ==================================================
# 5. SIDEBAR AND NAVIGATION
# ==================================================

with st.sidebar:

    st.markdown(
        '<div class="ecolens-brand">🌱 EcoLens</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="ecolens-tagline">SUSTAINABILITY INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown("### Navigation")

    page = st.radio(
        "Dashboard navigation",
        [
            "Overview",
            "Resource Analytics",
            "Anomaly Detection",
            "Forecasting",
            "Recommendations",
            "Reports"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("### Your Dataset")

    uploaded_file = st.file_uploader(
        "Upload restaurant CSV",
        type=["csv"],
        help=(
            "Upload a CSV containing date, electricity, "
            "water, fuel and customer records."
        )
    )

    st.caption(
        "Required: date, electricity_kwh, water_litres, "
        "fuel_litres, customers_served"
    )

    st.markdown("---")

    st.caption("EcoLens | Version 1.0")


# ==================================================
# 6. WELCOME SCREEN
# ==================================================

if uploaded_file is None:

    show_welcome()

    st.stop()


# ==================================================
# 7. PROCESS UPLOADED DATA
# ==================================================

try:

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            suffix=".csv",
            delete=False
        ) as temporary_file:

            temporary_file.write(uploaded_file.getbuffer())
            temporary_path = temporary_file.name

        raw_data = load_data(temporary_path)

    finally:

        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)

    data = validate_data(raw_data)

except (
    ValueError,
    TypeError,
    FileNotFoundError,
    pd.errors.ParserError,
    UnicodeDecodeError,
    OSError
) as error:

    st.error(f"Dataset processing failed: {error}")

    st.info(
        "Please check that your file is a readable CSV, "
        "contains all required columns and has valid records."
    )

    st.stop()

except Exception as error:

    st.error(
        "An unexpected error occurred while processing your dataset."
    )

    st.caption(f"Technical details: {error}")

    st.stop()


# ==================================================
# 8. PREPARE DATASET INFORMATION
# ==================================================

sorted_data = data.sort_values("date").copy()

dataset_start = sorted_data["date"].min()
dataset_end = sorted_data["date"].max()

dataset_filename = uploaded_file.name

# The uploaded file may contain simulated data.
# EcoLens does not automatically assume that it is real.


# ==================================================
# 9. RUN ANALYSIS
# ==================================================

try:

    analysis = analyze_data(data)

except (ValueError, TypeError, KeyError) as error:

    st.error(f"Unable to analyze the dataset: {error}")

    st.stop()


# ==================================================
# 10. ANOMALY DETECTION
# ==================================================

anomaly_data = None

if len(data) >= 10:

    try:

        anomaly_data = detect_anomalies(data)

    except (ValueError, TypeError, KeyError) as error:

        st.warning(
            f"Anomaly detection unavailable: {error}"
        )


# ==================================================
# 11. GENERATE RECOMMENDATIONS AND REPORT
# ==================================================

try:

    recommendations = generate_recommendations(
        analysis,
        anomaly_data
    )

    report = generate_report(
        analysis,
        recommendations,
        anomaly_data
    )

except (ValueError, TypeError, KeyError) as error:

    st.error(
        f"Unable to generate dashboard insights: {error}"
    )

    st.stop()


# ==================================================
# 12. SHARED DASHBOARD HEADER
# ==================================================

show_header(
    page,
    "Monitor your restaurant's resource efficiency and sustainability."
)

st.caption(
    f"Dataset: {dataset_filename}  |  "
    f"Reporting period: {dataset_start:%d %b %Y} – "
    f"{dataset_end:%d %b %Y}  |  "
    f"{len(data):,} records"
)


# ==================================================
# 13. OVERVIEW PAGE
# ==================================================

if page == "Overview":

    st.markdown("## Business Overview")

    st.markdown(
        '<span class="status-pill">DATASET LOADED</span>',
        unsafe_allow_html=True
    )

    st.caption(
        f"{analysis['total_days']} recorded days · "
        f"{analysis['total_customers']:,} customers served"
    )

    st.markdown("### Key Performance Indicators")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "⚡ Electricity (kWh)",
            f"{analysis['total_electricity_kwh']:,.1f}"
        )

    with col2:

        st.metric(
            "💧 Water (Litres)",
            f"{analysis['total_water_litres']:,.1f}"
        )

    with col3:

        st.metric(
            "⛽ Generator Fuel (Litres)",
            f"{analysis['total_fuel_litres']:,.1f}"
        )

    with col4:

        st.metric(
            "👥 Customers Served",
            f"{analysis['total_customers']:,}"
        )

    st.markdown("### Consumption per Customer")

    col1, col2, col3 = st.columns(3)

    with col1:

        value = analysis["electricity_per_customer"]

        st.metric(
            "Electricity",
            "N/A" if value is None else f"{value:.2f} kWh"
        )

    with col2:

        value = analysis["water_per_customer"]

        st.metric(
            "Water",
            "N/A" if value is None else f"{value:.2f} L"
        )

    with col3:

        value = analysis["fuel_per_customer"]

        st.metric(
            "Generator Fuel",
            "N/A" if value is None else f"{value:.3f} L"
        )

    st.markdown("### Resource Consumption Trends")

    tab1, tab2, tab3 = st.tabs(
        ["Electricity", "Water", "Generator Fuel"]
    )

    with tab1:

        fig = create_resource_chart(
            sorted_data,
            "electricity_kwh",
            "Daily Electricity Consumption",
            "kWh",
            "#39865C",
            "area"
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab2:

        fig = create_resource_chart(
            sorted_data,
            "water_litres",
            "Daily Water Consumption",
            "Litres",
            "#5B9DB5",
            "area"
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab3:

        fig = create_resource_chart(
            sorted_data,
            "fuel_litres",
            "Daily Generator Fuel Consumption",
            "Litres",
            "#B28B53",
            "bar"
        )

        st.plotly_chart(fig, use_container_width=True)


# ==================================================
# 14. RESOURCE ANALYTICS PAGE
# ==================================================

elif page == "Resource Analytics":

    st.markdown("## Detailed Resource Analysis")

    st.write(
        "Explore how your restaurant consumes resources "
        "over the selected reporting period."
    )

    selected_resource = st.selectbox(
        "Select a resource",
        list(RESOURCE_OPTIONS.keys())
    )

    details = RESOURCE_OPTIONS[selected_resource]

    column = details["column"]
    unit = details["unit"]
    color = details["color"]

    fig = create_resource_chart(
        sorted_data,
        column,
        f"{selected_resource} Consumption Over Time",
        unit,
        color
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Daily Consumption Records")

    st.dataframe(
        sorted_data[
            [
                "date",
                "electricity_kwh",
                "water_litres",
                "fuel_litres",
                "customers_served"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    csv_data = sorted_data.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Validated Dataset",
        data=csv_data,
        file_name="ecolens_validated_dataset.csv",
        mime="text/csv"
    )


# ==================================================
# 15. ANOMALY DETECTION PAGE
# ==================================================

elif page == "Anomaly Detection":

    st.markdown("## Unusual Consumption Patterns")

    st.write(
        "EcoLens uses anomaly detection to identify records "
        "that differ from the consumption patterns in your dataset."
    )

    if anomaly_data is None:

        st.warning(
            "At least 10 valid records are required for anomaly detection."
        )

    else:

        unusual_records = anomaly_data[
            anomaly_data["anomaly_status"] == "Anomaly"
        ]

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Unusual Records",
                len(unusual_records)
            )

        with col2:

            st.metric(
                "Total Records",
                len(anomaly_data)
            )

        if unusual_records.empty:

            st.success(
                "No unusual consumption records were flagged."
            )

        else:

            st.warning(
                "Some consumption records differ from the patterns "
                "identified by the model."
            )

            st.dataframe(
                unusual_records,
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            "An anomaly is not automatically proof of waste. "
            "Investigate the circumstances before taking action."
        )

        st.markdown("### Detection methodology")

        st.info(
            "EcoLens uses Isolation Forest to identify observations "
            "that differ from the broader consumption patterns. "
            "Results depend on the dataset and should be investigated "
            "before operational decisions are made."
        )


# ==================================================
# 16. FORECASTING PAGE
# ==================================================

elif page == "Forecasting":

    st.markdown("## Resource Consumption Forecasting")

    st.write(
        "Explore projected electricity, water and generator "
        "fuel consumption over the next seven days."
    )

    # ----------------------------------------------
    # GENERATE FUTURE FORECAST
    # ----------------------------------------------

    try:

        forecast_data = forecast_resources(
            sorted_data,
            days=7
        )

    except (ValueError, TypeError, KeyError) as error:

        st.warning(
            f"Forecasting is currently unavailable: {error}"
        )

        st.info(
            "Forecasting requires at least seven valid historical "
            "records. Additional historical data can improve "
            "the model's ability to identify patterns."
        )

        forecast_data = None

    if forecast_data is not None:

        # ------------------------------------------
        # FORECAST SUMMARY
        # ------------------------------------------

        st.markdown("### Your Next 7 Days")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Average Daily Electricity",
                f"{forecast_data['electricity_kwh'].mean():,.2f} kWh"
            )

        with col2:

            st.metric(
                "Average Daily Water",
                f"{forecast_data['water_litres'].mean():,.2f} L"
            )

        with col3:

            st.metric(
                "Average Daily Generator Fuel",
                f"{forecast_data['fuel_litres'].mean():,.2f} L"
            )

        st.divider()

        # ------------------------------------------
        # HISTORICAL AND PREDICTED TRENDS
        # ------------------------------------------

        st.markdown("### Forecast Trends")

        st.caption(
            "Solid lines represent historical consumption. "
            "Dashed lines represent predicted consumption."
        )

        forecast_tabs = st.tabs(
            ["Electricity", "Water", "Generator Fuel"]
        )

        for tab, (resource_name, details) in zip(
            forecast_tabs,
            RESOURCE_OPTIONS.items()
        ):

            column = details["column"]
            unit = details["unit"]
            color = details["color"]

            with tab:

                fig = px.line(
                    sorted_data,
                    x="date",
                    y=column,
                    markers=True,
                    color_discrete_sequence=[color],
                    title=f"{resource_name} Consumption Forecast"
                )

                fig.add_scatter(
                    x=forecast_data["date"],
                    y=forecast_data[column],
                    mode="lines+markers",
                    name="Predicted",
                    line=dict(
                        color=color,
                        dash="dash",
                        width=3
                    ),
                    marker=dict(size=8)
                )

                fig.update_layout(
                    xaxis_title="Date",
                    yaxis_title=f"Consumption ({unit})",
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    legend_title="Data Type",
                    hovermode="x unified"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        # ------------------------------------------
        # SEVEN-DAY FORECAST TABLE
        # ------------------------------------------

        st.divider()

        st.markdown("### Seven-Day Forecast Table")

        display_forecast = forecast_data.copy()

        display_forecast["date"] = (
            display_forecast["date"].dt.strftime("%Y-%m-%d")
        )

        display_forecast = display_forecast.rename(
            columns={
                "date": "Date",
                "electricity_kwh": "Electricity (kWh)",
                "water_litres": "Water (Litres)",
                "fuel_litres": "Generator Fuel (Litres)"
            }
        )

        st.dataframe(
            display_forecast.round(2),
            use_container_width=True,
            hide_index=True
        )

        # ------------------------------------------
        # FORECAST PERFORMANCE AND BACKTESTING
        # ------------------------------------------

        st.divider()

        st.markdown("### Forecast Performance")

        st.write(
            "EcoLens evaluates its forecasting model against "
            "historical records that were not used to train "
            "that particular backtest."
        )

        backtest = calculate_backtest(sorted_data)

        if not backtest["available"]:

            st.warning(backtest["message"])

        else:

            st.caption(
                f"Evaluation period: {backtest['training_days']} "
                f"training records and "
                f"{backtest['testing_days']} testing records."
            )

            st.markdown("#### Prediction error by resource")

            result_columns = st.columns(3)

            for result_column, result in zip(
                result_columns,
                backtest["results"]
            ):

                with result_column:

                    st.metric(
                        f"{result['Resource']} WAPE",
                        (
                            "N/A"
                            if result["WAPE"] is None
                            else f"{result['WAPE']:.2f}%"
                        )
                    )

                    if result["Resource"] == "Electricity":

                        unit = "kWh"

                    elif result["Resource"] == "Water":

                        unit = "L"

                    else:

                        unit = "L"

                    st.caption(
                        f"MAE: {result['MAE']:.2f} {unit}"
                    )

            evaluation_table = pd.DataFrame([
                {
                    "Resource": result["Resource"],
                    "MAE": round(result["MAE"], 2),
                    "WAPE (%)": (
                        round(result["WAPE"], 2)
                        if result["WAPE"] is not None
                        else "N/A"
                    )
                }
                for result in backtest["results"]
            ])

            with st.expander("View detailed performance results"):

                st.dataframe(
                    evaluation_table,
                    use_container_width=True,
                    hide_index=True
                )

            st.markdown("#### Understanding these metrics")

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("""
                <div class="info-card">
                    <h4>MAE — Mean Absolute Error</h4>
                    <p>
                    Measures the average absolute difference between
                    predicted and actual consumption. It is expressed
                    in the same units as the resource.
                    </p>
                </div>
                """, unsafe_allow_html=True)

            with col2:

                st.markdown("""
                <div class="info-card">
                    <h4>WAPE — Weighted Absolute Percentage Error</h4>
                    <p>
                    Measures total absolute prediction error relative
                    to total actual consumption. Lower values generally
                    indicate closer predictions.
                    </p>
                </div>
                """, unsafe_allow_html=True)

            st.info(
                "These metrics describe historical backtesting "
                "performance, not guaranteed future accuracy. "
                "The evaluation uses the final seven records as "
                "a holdout period and the preceding records for training."
            )

        # ------------------------------------------
        # FORECAST LIMITATIONS
        # ------------------------------------------

        st.divider()

        st.markdown("### About these forecasts")

        st.info(
            "EcoLens uses Linear Regression to estimate future resource "
            "consumption from historical patterns. Actual consumption "
            "may differ due to customer numbers, operating hours, "
            "weather, equipment changes and other factors. "
            "Forecasts should support planning, not replace "
            "operational judgement."
        )

        forecast_csv = forecast_data.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Seven-Day Forecast",
            data=forecast_csv,
            file_name="ecolens_seven_day_forecast.csv",
            mime="text/csv"
        )


# ==================================================
# 17. RECOMMENDATIONS PAGE
# ==================================================

elif page == "Recommendations":

    st.markdown("## Resource Efficiency Recommendations")

    st.write(
        "Practical suggestions generated from your consumption "
        "metrics and unusual consumption patterns."
    )

    if not recommendations:

        st.info(
            "There are currently no recommendations to display."
        )

    else:

        for recommendation in recommendations:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.subheader(recommendation["resource"])

                    st.write(recommendation["message"])

                with col2:

                    priority = recommendation["priority"]

                    if priority == "High":

                        st.error(f"{priority} Priority")

                    elif priority == "Medium":

                        st.warning(f"{priority} Priority")

                    else:

                        st.success(f"{priority} Priority")

    st.caption(
        "Recommendations are generated using transparent "
        "rule-based logic and initial demonstration thresholds. "
        "They are suggestions for investigation, not guaranteed savings."
    )


# ==================================================
# 18. REPORTS PAGE
# ==================================================

elif page == "Reports":

    st.markdown("## Sustainability Performance Report")

    st.write(
        "Review and export your restaurant's resource-efficiency findings."
    )

    st.markdown("### Reporting Summary")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Days Analyzed",
            analysis["total_days"]
        )

    with col2:

        st.metric(
            "Customers Served",
            f"{analysis['total_customers']:,}"
        )

    with col3:

        anomaly_count = (
            0 if anomaly_data is None
            else int(
                (anomaly_data["anomaly_status"] == "Anomaly").sum()
            )
        )

        st.metric(
            "Unusual Records",
            anomaly_count
        )

    st.divider()

    st.markdown("### Resource Summary")

    report_resources = report["resource_consumption"]

    report_table = pd.DataFrame([
        {
            "Resource": "Electricity",
            "Total Consumption": (
                report_resources["electricity"]["total_kwh"]
            ),
            "Unit": "kWh"
        },
        {
            "Resource": "Water",
            "Total Consumption": (
                report_resources["water"]["total_litres"]
            ),
            "Unit": "Litres"
        },
        {
            "Resource": "Generator Fuel",
            "Total Consumption": (
                report_resources["generator_fuel"]["total_litres"]
            ),
            "Unit": "Litres"
        }
    ])

    st.dataframe(
        report_table,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown("### Recommendations")

    for item in recommendations:

        st.markdown(
            f"**{item['resource']} — {item['priority']}**"
        )

        st.write(item["message"])

    st.divider()

    st.markdown("### Export Your Report")

    st.write(
        "Download a structured JSON report containing "
        "your restaurant's analysis, resource consumption, "
        "anomaly summary and recommendations."
    )

    report_json = json.dumps(
        report,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        "Download JSON Report",
        data=report_json,
        file_name="ecolens_sustainability_report.json",
        mime="application/json"
    )

    with st.expander("View structured report data"):

        st.json(report)


# ==================================================
# 19. FOOTER
# ==================================================

st.divider()

st.markdown(
    """
    <center>
        <small>
            EcoLens · Sustainability Intelligence ·
            Understand your resources. Make better decisions.
        </small>
    </center>
    """,
    unsafe_allow_html=True
)
