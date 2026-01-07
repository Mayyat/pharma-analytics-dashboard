"""
Global Pharma Market Intelligence Dashboard
A world-class data visualization platform for pharmaceutical insights
Supports: Novartis, Pfizer, Merck, Sanofi, Roche, AstraZeneca, GSK
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import APP_CONFIG, CHART_COLORS, THERAPY_AREA_COLORS
from utils.theme import apply_theme, create_theme_toggle, render_sidebar_logo, get_plotly_template
from utils.data_loader import load_sample_data, load_uploaded_file, standardize_columns
from utils.real_data_loader import load_all_real_data, transform_for_dashboard, check_data_quality
from utils.charts import (
    create_revenue_bar_chart, 
    create_therapy_pie_chart,
    create_waterfall_chart,
    create_geographic_chart,
    create_treemap,
    get_chart_layout,
)
from auth.login import require_auth, show_user_info, is_admin
from utils.export_excel import export_dataframe_to_excel
from utils.export_pdf import export_simple_pdf

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title=APP_CONFIG["title"],
    page_icon=APP_CONFIG["icon"],
    layout=APP_CONFIG["layout"],
    initial_sidebar_state=APP_CONFIG["initial_sidebar_state"],
)

# ---------------------------------------------------------
# AUTHENTICATION
# ---------------------------------------------------------
if not require_auth():
    st.stop()

# ---------------------------------------------------------
# THEME SETUP
# ---------------------------------------------------------
theme = create_theme_toggle()
apply_theme(theme)
chart_style = get_plotly_template(theme)

# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------
render_sidebar_logo()

st.sidebar.markdown("---")

# Data Upload Section
st.sidebar.markdown("### 📤 Data Upload")

with st.sidebar.expander("Upload Custom Data", expanded=False):
    sales_file = st.file_uploader(
        "📊 Sales Data (CSV/XLSX)",
        type=['csv', 'xlsx'],
        key="sales_upload",
        help="Upload your sales data file"
    )
    
    pipeline_file = st.file_uploader(
        "🔬 Pipeline Data (CSV/XLSX)",
        type=['csv', 'xlsx'],
        key="pipeline_upload",
        help="Upload your pipeline/R&D data file"
    )
    
    if sales_file:
        custom_sales = load_uploaded_file(sales_file)
        if custom_sales is not None:
            st.session_state['custom_sales_df'] = standardize_columns(custom_sales, 'sales')
            st.success(f"✅ Loaded {len(custom_sales)} rows")
    
    if pipeline_file:
        custom_pipeline = load_uploaded_file(pipeline_file)
        if custom_pipeline is not None:
            st.session_state['custom_pipeline_df'] = standardize_columns(custom_pipeline, 'pipeline')
            st.success(f"✅ Loaded {len(custom_pipeline)} rows")

# ---------------------------------------------------------
# DATA LOADING - Real Data ONLY
# ---------------------------------------------------------
@st.cache_data
def load_all_data():
    """Load REAL data only from real_data/ folder."""
    real_data = load_all_real_data()
    transformed = transform_for_dashboard(real_data)
    
    if 'sales_df' in transformed and not transformed['sales_df'].empty:
        return (
            transformed.get('sales_df', pd.DataFrame()),
            real_data.get('product_sales', pd.DataFrame()),
            real_data.get('competition_landscape', pd.DataFrame()),
            real_data.get('risk_scores', pd.DataFrame()),
            real_data.get('company_financials', pd.DataFrame()),
            real_data.get('patent_risk', pd.DataFrame()),
            real_data.get('patient_impact', pd.DataFrame()),
        )
    else:
        st.error("❌ No real data found. Please ensure real_data/ folder has CSV files.")
        st.stop()

# Load real data
result = load_all_data()
sales_df = result[0]
pipeline_df = result[1]
competitor_df = result[2]
risk_df = result[3]
financials_df = result[4]
patent_df = result[5]
patient_df = result[6]

if sales_df.empty:
    st.error("❌ No data available. Please check the real_data/ folder.")
    st.stop()

# Get available options
if 'company' in pipeline_df.columns:
    available_companies = sorted(pipeline_df['company'].unique().tolist())
else:
    available_companies = ['Novartis']

if 'Year' in sales_df.columns:
    available_years = sorted(sales_df['Year'].unique().tolist())
else:
    available_years = []

if 'Therapy_Area' in sales_df.columns:
    available_tas = sorted(sales_df['Therapy_Area'].unique().tolist())
else:
    available_tas = []

# ---------------------------------------------------------
# MAIN DASHBOARD
# ---------------------------------------------------------
st.title("💊 Global Pharma Market Intelligence Dashboard")

# TOP FILTERS ROW
filter_col1, filter_col2, filter_col3, filter_col4 = st.columns([2, 2, 3, 1])

with filter_col1:
    selected_companies = st.multiselect(
        "🏢 Companies",
        options=available_companies,
        default=['Novartis'] if 'Novartis' in available_companies else available_companies[:1],
    )

with filter_col2:
    selected_years = st.multiselect(
        "📅 Years",
        options=available_years,
        default=available_years[-2:] if len(available_years) >= 2 else available_years,
    )

with filter_col3:
    selected_tas = st.multiselect(
        "🎯 Therapy Areas",
        options=available_tas,
        default=available_tas,
    )

with filter_col4:
    st.markdown("")

if not selected_companies:
    st.warning("Please select at least one company.")
    st.stop()

# Apply Filters
filtered_sales = sales_df.copy()

# Filter by selected companies
if 'Company' in filtered_sales.columns:
    filtered_sales = filtered_sales[filtered_sales['Company'].isin(selected_companies)]

# Also filter other dataframes by company
filtered_pipeline = pipeline_df.copy()
if 'company' in filtered_pipeline.columns:
    filtered_pipeline = filtered_pipeline[filtered_pipeline['company'].isin(selected_companies)]

filtered_patent = patent_df.copy()
if 'company' in filtered_patent.columns:
    filtered_patent = filtered_patent[filtered_patent['company'].isin(selected_companies)]

filtered_risk = risk_df.copy()
if 'company' in filtered_risk.columns:
    filtered_risk = filtered_risk[filtered_risk['company'].isin(selected_companies)]

if selected_years:
    filtered_sales = filtered_sales[filtered_sales['Year'].isin(selected_years)]

if selected_tas and 'Therapy_Area' in filtered_sales.columns:
    filtered_sales = filtered_sales[filtered_sales['Therapy_Area'].isin(selected_tas)]

# Dynamic subtitle
company_label = ', '.join(selected_companies) if len(selected_companies) <= 3 else f"{len(selected_companies)} Companies"
st.markdown(f"### Executive Dashboard | {company_label}")

st.markdown("---")
st.markdown("---")

# Calculate metrics
if 'Year' in filtered_sales.columns and 'Sales_USD_m' in filtered_sales.columns:
    current_year = max(filtered_sales['Year'].unique()) if len(filtered_sales) > 0 else 2024
    prev_year = current_year - 1
    
    # Filter for FY/9M periods only for main metrics
    main_periods = filtered_sales[filtered_sales['Period'].isin(['FY', '9M'])]
    
    current_sales = main_periods[main_periods['Year'] == current_year]['Sales_USD_m'].sum()
    prev_sales = main_periods[main_periods['Year'] == prev_year]['Sales_USD_m'].sum()
    
    yoy_growth = ((current_sales - prev_sales) / prev_sales * 100) if prev_sales > 0 else 0
    
    # Top product
    product_sales = main_periods[main_periods['Year'] == current_year].groupby('Product')['Sales_USD_m'].sum()
    if not product_sales.empty:
        top_product = product_sales.idxmax()
        top_product_value = product_sales.max()
    else:
        top_product = "N/A"
        top_product_value = 0
    
    # Product count (using product data - no pipeline phases in real data)
    total_products = filtered_sales['Product'].nunique()
else:
    current_sales = 0
    yoy_growth = 0
    top_product = "N/A"
    top_product_value = 0
    total_products = 0

# Display KPIs
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="💰 Total Revenue (2024)",
        value=f"${current_sales:,.0f}M",
        delta=f"{yoy_growth:+.1f}% YoY"
    )

with col2:
    st.metric(
        label="📈 Top Product",
        value=top_product,
        delta=f"${top_product_value:,.0f}M"
    )

with col3:
    st.metric(
        label="💊 Total Products",
        value=f"{total_products} Products",
        delta="Marketed Portfolio"
    )

with col4:
    # Unique therapy areas with sales
    if 'Therapy_Area' in filtered_sales.columns:
        active_tas = filtered_sales['Therapy_Area'].nunique()
    else:
        active_tas = 0
    st.metric(
        label="🎯 Therapy Areas",
        value=f"{active_tas} Active",
        delta="Diversified Portfolio"
    )

st.markdown("---")

# ---------------------------------------------------------
# MAIN CHARTS - TWO COLUMNS
# ---------------------------------------------------------
col_left, col_right = st.columns([3, 2])

with col_left:
    st.subheader("📊 Product Performance by Year")
    
    # Aggregate for chart
    if 'Product' in filtered_sales.columns and 'Year' in filtered_sales.columns:
        main_data = filtered_sales[filtered_sales['Period'].isin(['FY', '9M'])]
        chart_data = main_data.groupby(['Product', 'Year'])['Sales_USD_m'].sum().reset_index()
        
        fig = px.bar(
            chart_data,
            x='Product',
            y='Sales_USD_m',
            color='Year',
            barmode='group',
            color_discrete_sequence=CHART_COLORS,
        )
        
        fig.update_layout(**chart_style)
        fig.update_layout(
            height=400,
            xaxis_title="Product",
            yaxis_title="Revenue ($M)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=40, r=40, t=40, b=80),
        )
        fig.update_xaxes(tickangle=45)
        
        st.plotly_chart(fig, use_container_width=True)

with col_right:
    st.subheader("🎯 Therapy Area Mix")
    
    if 'Therapy_Area' in filtered_sales.columns:
        main_data = filtered_sales[filtered_sales['Period'].isin(['FY', '9M'])]
        latest_year = main_data['Year'].max()
        pie_data = main_data[main_data['Year'] == latest_year].groupby('Therapy_Area')['Sales_USD_m'].sum().reset_index()
        
        colors = [THERAPY_AREA_COLORS.get(ta, "#94A3B8") for ta in pie_data['Therapy_Area']]
        
        fig = px.pie(
            pie_data,
            values='Sales_USD_m',
            names='Therapy_Area',
            hole=0.45,
            color_discrete_sequence=colors,
        )
        
        fig.update_layout(**chart_style)
        fig.update_layout(
            height=400,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
            margin=dict(l=20, r=20, t=40, b=80),
        )
        
        fig.update_traces(
            textposition='inside',
            textinfo='percent',
            hovertemplate="<b>%{label}</b><br>$%{value:,.0f}M<br>%{percent}<extra></extra>"
        )
        
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------
# REGIONAL ANALYSIS
# ---------------------------------------------------------
st.subheader("🌍 Regional Revenue Distribution")

region_col1, region_col2 = st.columns(2)

with region_col1:
    if 'Region' in filtered_sales.columns:
        main_data = filtered_sales[filtered_sales['Period'].isin(['FY', '9M'])]
        region_data = main_data.groupby(['Region', 'Year'])['Sales_USD_m'].sum().reset_index()
        
        fig = px.bar(
            region_data,
            x='Region',
            y='Sales_USD_m',
            color='Year',
            barmode='group',
            color_discrete_sequence=CHART_COLORS,
        )
        
        fig.update_layout(**chart_style)
        fig.update_layout(
            height=350,
            xaxis_title="Region",
            yaxis_title="Revenue ($M)",
        )
        
        st.plotly_chart(fig, use_container_width=True)

with region_col2:
    # Regional share pie chart for latest year
    if 'Region' in filtered_sales.columns:
        main_data = filtered_sales[filtered_sales['Period'].isin(['FY', '9M'])]
        latest_year = main_data['Year'].max()
        region_pie = main_data[main_data['Year'] == latest_year].groupby('Region')['Sales_USD_m'].sum().reset_index()
        
        fig = px.pie(
            region_pie,
            values='Sales_USD_m',
            names='Region',
            hole=0.4,
            color_discrete_sequence=['#0460A9', '#00A3E0', '#E40046'],
        )
        
        fig.update_layout(**chart_style)
        fig.update_layout(
            height=350,
            title=f"Regional Mix ({latest_year})",
        )
        
        fig.update_traces(textposition='inside', textinfo='percent+label')
        
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------
# DETAILED TABS
# ---------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📈 Trends", "🔬 Pipeline", "⚠️ Risk Analysis"])

with tab1:
    st.subheader("Revenue Trend Analysis")
    
    # Line chart for trends
    if 'Product' in filtered_sales.columns:
        main_data = filtered_sales[filtered_sales['Period'].isin(['FY', '9M'])]
        
        # Get top 6 products 
        top_products = main_data.groupby('Product')['Sales_USD_m'].sum().nlargest(6).index.tolist()
        trend_data = main_data[main_data['Product'].isin(top_products)]
        trend_agg = trend_data.groupby(['Product', 'Year'])['Sales_USD_m'].sum().reset_index()
        
        fig = px.line(
            trend_agg,
            x='Year',
            y='Sales_USD_m',
            color='Product',
            markers=True,
            color_discrete_sequence=CHART_COLORS,
        )
        
        fig.update_layout(**chart_style)
        fig.update_layout(
            title=dict(text="Global Revenue Trend", font=dict(size=20)),
            xaxis=dict(title="Year", showgrid=False),
            yaxis=dict(title="Revenue ($B)", showgrid=True),
            hovermode="x unified",
            margin=dict(l=40, r=40, t=40, b=80),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.2,
                xanchor="center",
                x=0.5
            )
        )
        
        fig.update_traces(line_width=3, marker_size=10)
        
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Product Lifecycle Overview")
    
    # Use product sales data to show lifecycle
    if 'pipeline_df' in dir() and not pipeline_df.empty and 'patent_expiry_year' in pipeline_df.columns:
        # Show products by patent expiry
        patent_data = pipeline_df[['product_name', 'therapy_area', 'patent_expiry_year', 'fy2024_sales_usd_m']].copy()
        patent_data.columns = ['Product', 'Therapy Area', 'Patent Expiry', 'Revenue ($M)']
        patent_data = patent_data.sort_values('Patent Expiry')
        
        fig = px.bar(
            patent_data,
            x='Product',
            y='Revenue ($M)',
            color='Therapy Area',
            text='Patent Expiry',
        )
        
        fig.update_traces(textposition='outside')
        
        fig.update_layout(**chart_style)
        fig.update_layout(
            height=350,
            showlegend=True,
            xaxis_title="Product",
            yaxis_title="Revenue ($M)",
            legend=dict(orientation="h", y=-0.3),
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Products table
        st.markdown("#### Product Portfolio Details")
        st.dataframe(patent_data, use_container_width=True, hide_index=True)
    else:
        st.info("📊 Product lifecycle data not available.")

with tab3:
    st.subheader("Patent Expiry & Revenue Risk")
    
    # Use real patent risk data - filtered by company
    if 'filtered_patent' in dir() and filtered_patent is not None and not filtered_patent.empty:
        from config import RISK_COLORS
        
        # Create risk level from years_to_expiry
        risk_data = filtered_patent.copy()
        risk_data['Risk_Level'] = risk_data['years_to_expiry'].apply(
            lambda x: 'Critical' if x <= 0 else 'High' if x <= 2 else 'Medium' if x <= 5 else 'Low'
        )
        risk_data['Peak_Revenue_B'] = risk_data['fy2024_revenue_usd_m'] / 1000
        
        fig = px.bar(
            risk_data,
            x='product_name',
            y='Peak_Revenue_B',
            color='Risk_Level' if len(selected_companies) == 1 else 'company',
            color_discrete_map=RISK_COLORS if len(selected_companies) == 1 else None,
            hover_data=['patent_expiry_year', 'years_to_expiry', 'company'],
        )
        
        fig.update_layout(**chart_style)
        fig.update_layout(
            height=350,
            xaxis_title="Product",
            yaxis_title="Revenue at Risk ($B)",
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Risk summary
        st.markdown("#### ⚠️ Risk Summary")
        display_cols = ['product_name', 'patent_expiry_year', 'years_to_expiry', 'Peak_Revenue_B', 'Risk_Level']
        display_df = risk_data[display_cols].copy()
        display_df.columns = ['Product', 'Patent Expiry', 'Years Left', 'Revenue ($B)', 'Risk Level']
        st.dataframe(display_df.sort_values('Years Left'), use_container_width=True, hide_index=True)
    else:
        st.info("📊 Real patent risk data loaded from real_data/ folder.")

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")

footer_col1, footer_col2, footer_col3 = st.columns(3)

with footer_col1:
    st.caption("💊 **Global Pharma Market Intelligence Dashboard**")

with footer_col2:
    st.caption("📊 Data refreshed in real-time")

with footer_col3:
    st.caption("🔒 Confidential - Internal Use Only")

st.caption("---")
st.caption("Dashboard prototype for strategic analysis. Data is simulated based on public financial reports. For demonstration purposes only.")