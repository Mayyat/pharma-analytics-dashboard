"""
Scenario Analysis Page (Formerly Forecasting)
Primary Question: What happens under plausible downside scenarios?
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CHART_COLORS
from utils.theme import apply_theme, create_theme_toggle, render_sidebar_logo, get_plotly_template
from utils.real_data_loader import load_all_real_data, transform_for_dashboard
from auth.login import require_auth, show_user_info
from utils.export_excel import export_dataframe_to_excel

# Page config
st.set_page_config(
    page_title="Scenario Analysis",
    page_icon="🔮",
    layout="wide",
)

# Authentication
if not require_auth():
    st.stop()

# Theme
theme = create_theme_toggle()
apply_theme(theme)
chart_style = get_plotly_template(theme)

render_sidebar_logo()
show_user_info()

st.title("🔮 Scenario Planning & Stress Testing")
st.markdown("*Primary Question: What happens under plausible downside scenarios?*")

# Load Data
@st.cache_data
def load_data():
    real_data = load_all_real_data()
    transformed = transform_for_dashboard(real_data)
    return transformed.get('sales_df', pd.DataFrame())

sales_df = load_data()

if sales_df.empty:
    st.error("No sales data found.")
    st.stop()

# Filters
available_companies = sorted(sales_df['Company'].unique().tolist())
filter_col1, filter_col2 = st.columns([3, 1])
with filter_col1:
    selected_companies = st.multiselect("🏢 Select Companies", available_companies, default=available_companies[:1])
    
filtered_sales = sales_df[sales_df['Company'].isin(selected_companies)]
products = sorted(filtered_sales['Product'].unique().tolist())

with filter_col2:
    selected_product = st.selectbox("💊 Select Product", products)

if not selected_companies:
    st.warning("Select at least one company.")
    st.stop()

# Scenario Logic
product_data = filtered_sales[filtered_sales['Product'] == selected_product].sort_values('Year')
last_revenue = product_data.iloc[-1]['Sales_USD_m']
last_year = product_data.iloc[-1]['Year']

# Define Scenarios
scenarios = {
    "Base Case (Status Quo)":  {'impact': [1.02, 1.02, 1.02, 1.02, 1.02], 'desc': "2% inflationary growth"},
    "Generic Entry (Cliff)":   {'impact': [0.60, 0.80, 0.90, 0.95, 0.95], 'desc': "40% erosion in Year 1, stabilizing"}, # Cumulative multiplier logic needs care
    "Pricing Pressure (IRA)":  {'impact': [0.95, 0.95, 0.95, 0.95, 0.95], 'desc': "5% annual price reduction"},
    "Clinical Failure":        {'impact': [0.00, 0.00, 0.00, 0.00, 0.00], 'desc': "Asset discontinuation"}
}

# Generate 5-year Projections
projection_data = []
horizon_years = [last_year + i for i in range(1, 6)]

for sc_name, sc_params in scenarios.items():
    current_val = last_revenue
    
    # Calculate cumulative path
    vals = []
    if sc_name == "Generic Entry (Cliff)":
        # Specific erosion curve
        multipliers = [0.6, 0.5, 0.4, 0.35, 0.3] # Fraction of original revenue REMAINING
        for m in multipliers:
            vals.append(last_revenue * m)
    elif sc_name == "Base Case (Status Quo)":
        for _ in range(5):
            current_val = current_val * 1.02
            vals.append(current_val)
    elif sc_name == "Pricing Pressure (IRA)":
        for _ in range(5):
            current_val = current_val * 0.95
            vals.append(current_val)
    else: # Clinical Failure
        vals = [0, 0, 0, 0, 0]

    for yr, val in zip(horizon_years, vals):
        projection_data.append({
            'Scenario': sc_name,
            'Year': yr,
            'Revenue': val,
            'Delta': val - last_revenue
        })

viz_df = pd.DataFrame(projection_data)

# Insight Generation
def generate_insights(df):
    insights = []
    
    # 1. Base vs Worst
    base_final = df[(df['Scenario'] == 'Base Case (Status Quo)') & (df['Year'] == horizon_years[-1])]['Revenue'].values[0]
    worst_final = df[(df['Scenario'] == 'Generic Entry (Cliff)') & (df['Year'] == horizon_years[-1])]['Revenue'].values[0]
    
    gap = base_final - worst_final
    insights.append(f"**Downside Exposure**: Under the 'Generic Entry' scenario, annual revenue drops by **${gap:.0f}M** compared to base case by {horizon_years[-1]}.")
    
    # 2. Erosion Speed
    cliff_y1 = df[(df['Scenario'] == 'Generic Entry (Cliff)') & (df['Year'] == horizon_years[0])]['Revenue'].values[0]
    erosion_pct = (last_revenue - cliff_y1) / last_revenue * 100
    insights.append(f"**Cliff Impact**: Immediate generic entry would erode **{erosion_pct:.1f}%** of revenue in the first year alone.")
    
    return insights

with st.container():
    st.subheader("💡 Key Insights")
    insights = generate_insights(viz_df)
    for i in insights:
        st.markdown(f"- {i}")
st.markdown("---")

# Visuals
col_left, col_right = st.columns([2, 1])

# 1. Cone of Uncertainty (Line)
with col_left:
    st.subheader("📊 Scenario Trajectories")
    
    fig = go.Figure()
    
    # Historical
    fig.add_trace(go.Scatter(
        x=product_data['Year'], 
        y=product_data['Sales_USD_m'],
        mode='lines+markers',
        name='Historical',
        line=dict(color='black', width=3)
    ))
    
    # Scenarios
    colors = {'Base Case (Status Quo)': '#10B981', 'Generic Entry (Cliff)': '#EF4444', 'Pricing Pressure (IRA)': '#F59E0B', 'Clinical Failure': '#64748B'}
    
    for sc_name in scenarios.keys():
        sc_data = viz_df[viz_df['Scenario'] == sc_name]
        fig.add_trace(go.Scatter(
            x=sc_data['Year'],
            y=sc_data['Revenue'],
            mode='lines',
            name=sc_name,
            line=dict(color=colors.get(sc_name, 'grey'), dash='dash')
        ))
        
    fig.update_layout(**chart_style)
    fig.update_layout(
        title=dict(text="Scenario Impact Analysis", font=dict(size=22)),
        xaxis=dict(title="Year", showgrid=False),
        yaxis=dict(title="Revenue ($B)", showgrid=True),
        legend=dict(orientation="h", y=-0.2)
    )
    st.plotly_chart(fig, use_container_width=True)

# 2. Impact Table
with col_right:
    st.subheader("📉 Impact Summary (Year 5)")
    
    y5_data = viz_df[viz_df['Year'] == horizon_years[-1]].copy()
    y5_data['Year 5 Value'] = y5_data['Revenue'].apply(lambda x: f"${x:,.0f}M")
    y5_data['Vs Base'] = y5_data['Revenue'] - y5_data[y5_data['Scenario'] == 'Base Case (Status Quo)']['Revenue'].values[0]
    y5_data['Vs Base'] = y5_data['Vs Base'].apply(lambda x: f"{x:+,.0f}M" if x != 0 else "-")
    
    st.table(y5_data[['Scenario', 'Year 5 Value', 'Vs Base']].set_index('Scenario'))
    
    st.info("**Assumption:** Generic Entry assumes 40% erosion Y1, increasing to 70% by Y5. Pricing Pressure assumes flat 5% annual cuts.")

st.markdown("---")

# Detailed Data
st.subheader("📋 Scenario Pivot Data")

pivot_df = viz_df.pivot(index='Year', columns='Scenario', values='Revenue')
st.dataframe(pivot_df.style.format("${:,.0f}M"), use_container_width=True)

# Export
export_col1, export_col2 = st.columns([1, 5])
with export_col1:
    company_label = "Scenario_Data"
    excel_data = export_dataframe_to_excel(pivot_df.reset_index(), company_name=company_label)
    st.download_button("📥 Excel Export", excel_data, "scenario_data.xlsx")
