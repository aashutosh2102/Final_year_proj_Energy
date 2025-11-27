import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="AI Energy Forecasting", layout="wide", initial_sidebar_state="expanded"
)

# Custom CSS for "Research" look
st.markdown(
    """
    <style>
    .main {
        background-color: #f5f5f5;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 5px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    /* Force text color to black for readability on white background */
    .stMetric label, .stMetric div {
        color: #31333F !important;
    }
    [data-testid="stMetricValue"] {
        color: #31333F !important;
    }
    [data-testid="stMetricLabel"] {
        color: #31333F !important;
    }
    h1, h2, h3 {
        font-family: 'Helvetica Neue', sans-serif;
        color: #2c3e50;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.title("⚡ Forecasting Renewable Energy and Energy Demand in India Using AI")
st.markdown("**Author:** Aashutosh Jha")
st.markdown("---")

# Sidebar
st.sidebar.header("Configuration")
st.sidebar.info(
    "This dashboard visualizes the energy consumption and renewable generation data processed through a Medallion Architecture (Bronze -> Silver -> Gold)."
)

# Connect to Data
db_path = "data/gold/energy.db"

try:
    conn = sqlite3.connect(db_path)
    df_state = pd.read_sql("SELECT * FROM state_summary", conn)
    # Check if time_summary exists
    try:
        df_time = pd.read_sql("SELECT * FROM time_summary", conn)
    except:
        df_time = pd.DataFrame()
    conn.close()

    # Top Level Metrics
    total_re = df_state["Total RE Generated (Energy Saved)"].sum()
    top_state = df_state.iloc[0]["State"]
    top_state_val = df_state.iloc[0]["Total RE Generated (Energy Saved)"]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Renewable Energy", f"{total_re:,.0f} GWh")
    col2.metric("Top State", top_state)
    col3.metric("Top State Generation", f"{top_state_val:,.0f} GWh")
    col4.metric("Data Source", "State-wise CSVs")

    st.markdown("### 🌍 State-wise Analysis")

    # Map or Bar Chart
    tab1, tab2 = st.tabs(["📊 Comparative Analysis", "📈 Sector Breakdown"])

    with tab1:
        fig = px.bar(
            df_state.head(10),
            x="State",
            y="Total RE Generated (Energy Saved)",
            color="Total RE Generated (Energy Saved)",
            color_continuous_scale="Viridis",
            title="Top 10 States by Renewable Energy Generation",
        )
        st.plotly_chart(fig, use_container_width=True)

        sectors = ["Wind", "Solar", "Others"]
        valid_sectors = [s for s in sectors if s in df_state.columns]

        if valid_sectors:
            fig_stack = px.bar(
                df_state.head(10),
                x="State",
                y=valid_sectors,
                title="Energy Mix by State (Top 10)",
                barmode="stack",
            )
            st.plotly_chart(fig_stack, use_container_width=True)
        else:
            st.warning("Sector data not available.")

    # Forecasting Section (Conceptual based on paper)
    st.markdown("### 🤖 AI Forecasting Model (LSTM)")
    st.markdown("""
    The research paper proposes a **Long Short-Term Memory (LSTM)** network to forecast future energy demand.
    
    **Model Architecture:**
    - **Input Layer**: Historical energy consumption sequences.
    - **Hidden Layers**: 4 LSTM layers with Dropout regularization.
    - **Output Layer**: Dense layer for predicting next-step consumption.
    - **Optimizer**: Adam
    - **Loss Function**: Mean Squared Error (MSE)
    """)

    if not df_time.empty:
        st.markdown("#### Historical Trend")
        fig_line = px.line(
            df_time,
            x="Month",
            y="Total RE Generated (Energy Saved)",
            markers=True,
            title="Monthly Renewable Energy Generation Trend",
        )
        st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("---")
    st.markdown("© 2024 Energy Research Project. All rights reserved.")

except Exception as e:
    st.error(f"Error loading data: {e}")
    st.warning(
        "Please run the ETL pipeline first: `python src/etl/etl_bronze_to_silver.py && python src/etl/etl_silver_to_gold.py`"
    )
