
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM DARK THEME
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0B1220;
    color: #F8FAFC;
}

[data-testid="stHeader"] {
    background-color: #0B1220;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
}

[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #60A5FA;
}

.subtitle {
    color: #94A3B8;
    font-size: 15px;
}

.metric-card {
    background: linear-gradient(135deg, #172B4D, #2457A6);
    padding: 23px;
    border-radius: 15px;
    border: 1px solid #31527D;
    box-shadow: 0 5px 18px rgba(0,0,0,0.25);
}

.metric-label {
    font-size: 14px;
    color: #CBD5E1;
    font-weight: 600;
}

.metric-value {
    font-size: 27px;
    font-weight: 800;
    color: #FFFFFF;
    margin-top: 10px;
}

.section-title {
    color: #60A5FA;
    font-size: 22px;
    font-weight: 700;
    margin-top: 20px;
}

div.stButton > button,
div.stFormSubmitButton > button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background-color: #1D4ED8;
    color: white;
    border: none;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD DATASET
# ==========================================

@st.cache_data
def load_data():
    return pd.read_csv("SampleSuperstore.csv")

df = load_data()

# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("📊 SALES ANALYTICS")
st.sidebar.markdown("---")
st.sidebar.subheader("Dashboard Filters")

with st.sidebar.form("filter_form"):

    regions = st.multiselect(
        "Select Region",
        options=sorted(df["Region"].unique()),
        default=sorted(df["Region"].unique())
    )

    categories = st.multiselect(
        "Select Category",
        options=sorted(df["Category"].unique()),
        default=sorted(df["Category"].unique())
    )

    segments = st.multiselect(
        "Select Segment",
        options=sorted(df["Segment"].unique()),
        default=sorted(df["Segment"].unique())
    )

    apply_filters = st.form_submit_button(
        "Apply Filters",
        use_container_width=True
    )

# FILTER DATA
filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Segment"].isin(segments))
]

# ==========================================
# DASHBOARD HEADER
# ==========================================

st.markdown(
    '<div class="main-title">Sales Performance Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Superstore Business Intelligence | Sales, Profit & Performance Analysis</div>',
    unsafe_allow_html=True
)

st.markdown("---")

# ==========================================
# EMPTY DATA CHECK
# ==========================================

if filtered_df.empty:
    st.warning("No data found. Please select at least one option in each filter.")
    st.stop()

# ==========================================
# KPI METRICS
# ==========================================

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_quantity = filtered_df["Quantity"].sum()
total_records = len(filtered_df)

col1, col2, col3, col4 = st.columns(4)

metrics = [
    (col1, "TOTAL SALES", f"${total_sales:,.2f}"),
    (col2, "TOTAL PROFIT", f"${total_profit:,.2f}"),
    (col3, "TOTAL QUANTITY", f"{total_quantity:,}"),
    (col4, "TOTAL RECORDS", f"{total_records:,}")
]

for col, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# COMMON CHART THEME
chart_theme = {
    "template": "plotly_dark",
    "paper_bgcolor": "#111C30",
    "plot_bgcolor": "#111C30",
    "font": {"color": "#F8FAFC"},
    "margin": dict(t=35, b=35, l=35, r=25)
}

# ==========================================
# SALES BY CATEGORY
# ==========================================

st.markdown(
    '<div class="section-title">Sales Performance by Category</div>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

with left:

    category_sales = (
        filtered_df.groupby("Category", as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=False)
    )

    fig1 = px.bar(
        category_sales,
        x="Category",
        y="Sales",
        color="Category",
        text_auto=".2s",
        title="Sales by Category"
    )

    fig1.update_layout(**chart_theme, height=400, showlegend=False)
    st.plotly_chart(fig1, use_container_width=True)

# ==========================================
# PROFIT BY REGION
# ==========================================

with right:

    region_profit = (
        filtered_df.groupby("Region", as_index=False)["Profit"].sum()
    )

    fig2 = px.pie(
        region_profit,
        names="Region",
        values="Profit",
        hole=0.55,
        title="Profit Distribution by Region"
    )

    fig2.update_layout(**chart_theme, height=400)
    st.plotly_chart(fig2, use_container_width=True)

# ==========================================
# PROFIT BY SUB-CATEGORY
# ==========================================

st.markdown(
    '<div class="section-title">Profit Analysis by Sub-Category</div>',
    unsafe_allow_html=True
)

subcategory_profit = (
    filtered_df.groupby("Sub-Category", as_index=False)["Profit"]
    .sum()
    .sort_values("Profit", ascending=True)
)

fig3 = px.bar(
    subcategory_profit,
    x="Profit",
    y="Sub-Category",
    orientation="h",
    color="Profit",
    color_continuous_scale="Blues",
    title="Profit by Sub-Category"
)

fig3.update_layout(**chart_theme, height=600)
st.plotly_chart(fig3, use_container_width=True)

# ==========================================
# SALES BY SEGMENT
# ==========================================

st.markdown(
    '<div class="section-title">Customer Segment Analysis</div>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

with left:

    segment_sales = (
        filtered_df.groupby("Segment", as_index=False)["Sales"].sum()
    )

    fig4 = px.pie(
        segment_sales,
        names="Segment",
        values="Sales",
        hole=0.55,
        title="Sales by Customer Segment"
    )

    fig4.update_layout(**chart_theme, height=420)
    st.plotly_chart(fig4, use_container_width=True)

# ==========================================
# REGIONAL SALES PERFORMANCE
# ==========================================

with right:

    region_sales = (
        filtered_df.groupby("Region", as_index=False)["Sales"].sum()
    )

    fig5 = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        color="Sales",
        text_auto=".2s",
        color_continuous_scale="Blues",
        title="Sales by Region"
    )

    fig5.update_layout(**chart_theme, height=420)
    st.plotly_chart(fig5, use_container_width=True)

# ==========================================
# DATA TABLE
# ==========================================

st.markdown(
    '<div class="section-title">Sales Data Overview</div>',
    unsafe_allow_html=True
)

st.dataframe(
    filtered_df,
    use_container_width=True,
    height=350
)

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    "<center style='color:#94A3B8;'>Sales Analytics Dashboard | "
    "Built with Python, Streamlit, Pandas & Plotly</center>",
    unsafe_allow_html=True
)

