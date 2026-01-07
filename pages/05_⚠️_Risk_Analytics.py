"""
Risk Analytics Page
Primary Question: Where is revenue exposure due to concentration and patent expiry?
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import RISK_COLORS, CHART_COLORS
from utils.theme import apply_theme, create_theme_toggle, render_sidebar_logo, get_plotly_template
from utils.real_data_loader import load_all_real_data
from auth.login import require_auth, show_user_info
from utils.export_excel import export_dataframe_to_excel

# Page config
st.set_page_config(
    page_title="Risk Analytics",
    page_icon="⚠️",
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

st.title("⚠️ Patent Cliff & Revenue Exposure")
st.markdown("*Primary Question: Where is revenue exposure due to concentration and patent expiry?*")

# Load Data
@st.cache_data
def load_data():
    real_data = load_all_real_data()
    return real_data.get('patent_risk', pd.DataFrame())

risk_df = load_data()

if risk_df.empty:
    st.error("No risk data found.")
    st.stop()

# Filters
available_companies = sorted(risk_df['company'].unique().tolist())
filter_col1, filter_col2 = st.columns([3, 1])
with filter_col1:
    selected_companies = st.multiselect("🏢 Compare Companies", available_companies, default=available_companies[:2])

if not selected_companies:
    st.warning("Select at least one company.")
    st.stop()

filtered = risk_df[risk_df['company'].isin(selected_companies)].copy()

# Metric Calculations
current_year = datetime.datetime.now().year
filtered['Years_to_Expiry'] = filtered['patent_expiry_year'] - current_year
filtered['Revenue_At_Risk_B'] = filtered['fy2024_revenue_usd_m'] / 1000

# Insight Generation
def generate_insights(df):
    insights = []
    
    # 1. Immediate Cliff
    immediate_risk = df[df['Years_to_Expiry'] <= 3]
    if not immediate_risk.empty:
        total_risk_val = immediate_risk['Revenue_At_Risk_B'].sum()
        top_risk_prod = immediate_risk.loc[immediate_risk['Revenue_At_Risk_B'].idxmax()]
        insights.append(f"**Immediate Cliff (0-3 Years)**: **${total_risk_val:.1f}B** annual revenue is at risk of LOE (Loss of Exclusivity) by {current_year+3}. Top exposure: **{top_risk_prod['product_name']}**.")
    else:
        insights.append("**Immediate Cliff**: No major Loss of Exclusivity events in the next 3 years.")

    # 2. Peak Year
    expiry_years = df.groupby('patent_expiry_year')['Revenue_At_Risk_B'].sum()
    if not expiry_years.empty:
        peak_year = expiry_years.idxmax()
        peak_val = expiry_years.max()
        insights.append(f"**Peak Expiry Year**: **{peak_year}** represents the highest exposure, with **${peak_val:.1f}B** rolling off patent.")

    return insights

with st.container():
    st.subheader("💡 Key Insights")
    insights = generate_insights(filtered)
    for i in insights:
        st.markdown(f"- {i}")
st.markdown("---")

# Visuals
col_left, col_right = st.columns(2)

# 1. Patent Expiry Timeline (Bubble)
with col_left:
    st.subheader("📅 Patent Expiry Timeline")
    
    fig = px.scatter(
        filtered,
        x='patent_expiry_year',
        y='company',
        size='Revenue_At_Risk_B',
        color='company',
        text='product_name',
        hover_data=['Revenue_At_Risk_B'],
        labels={'patent_expiry_year': 'Expiry Year', 'Revenue_At_Risk_B': 'Revenue at Risk ($B)'}
    )
    
    # Add vertical line for "Patent Cliff" typically 5 years out
    fig.add_vline(x=current_year + 5, line_dash="dash", line_color="red", annotation_text="5-Year Horizon")
    
    fig.update_traces(textposition='top center')
    fig.update_layout(**chart_style)
    fig.update_layout(
        title=dict(text="Revenue at Risk Timeline (Patent Expiry)", font=dict(size=22)),
        xaxis=dict(title="Year", showgrid=False),
        yaxis=dict(title="Revenue at Risk ($B)", showgrid=True),
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

# 2. Revenue at Risk (Aggregated)
with col_right:
    st.subheader("💰 Revenue at Risk (Next 5 Years)")
    
    # Aggregate by company for next 5 years
    near_term = filtered[filtered['patent_expiry_year'] <= (current_year + 5)]
    risk_agg = near_term.groupby('company')['Revenue_At_Risk_B'].sum().reset_index()
    
    fig = px.bar(
        risk_agg,
        x='company',
        y='Revenue_At_Risk_B',
        color='company',
        text='Revenue_At_Risk_B',
        title=f"Cumulative Expiry Exposure (Thru {current_year+5})"
    )
    fig.update_traces(texttemplate='$%{text:.1f}B', textposition='outside')
    fig.update_layout(**chart_style)
    fig.update_layout(
        height=400,
        yaxis=dict(title="Revenue at Risk ($B)"),
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Critical Risk Table
st.subheader("🚨 Critical Risk Assets (Top 10 Exposure)")

display_df = filtered[['company', 'product_name', 'patent_expiry_year', 'Revenue_At_Risk_B', 'patent_region']].copy()
display_df = display_df.sort_values('Revenue_At_Risk_B', ascending=False).head(10)
display_df.columns = ['Company', 'Product', 'Expiry', 'Revenue at Risk ($B)', 'Region']

# Export
export_col1, export_col2 = st.columns([1, 5])
with export_col1:
    company_label = "Multi-Company"
    excel_data = export_dataframe_to_excel(display_df, company_name=company_label)
    st.download_button("📥 Excel Export", excel_data, "risk_exposure.xlsx")

st.dataframe(
    display_df.style.format({'Revenue at Risk ($B)': '${:.2f}B'}).background_gradient(subset=['Revenue at Risk ($B)'], cmap='Reds'),
    use_container_width=True,
    hide_index=True
)
