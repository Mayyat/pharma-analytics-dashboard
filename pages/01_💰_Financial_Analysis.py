"""
Financial Analysis Page
Primary Question: How large, fast-growing, and R&D-intensive is each company?
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CHART_COLORS
from utils.theme import apply_theme, create_theme_toggle, render_sidebar_logo, get_plotly_template
from utils.real_data_loader import load_all_real_data
from auth.login import require_auth, show_user_info
from utils.export_excel import export_dataframe_to_excel
from utils.export_pdf import export_simple_pdf

# Page config
st.set_page_config(
    page_title="Financial Analysis",
    page_icon="💰",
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

st.title("💰 Financial Analysis")
st.markdown("*Primary Question: How large, fast-growing, and R&D-intensive is each company?*")

# Load Data
@st.cache_data
def load_data():
    real_data = load_all_real_data()
    return real_data.get('company_financials', pd.DataFrame())

financials_df = load_data()

if financials_df.empty:
    st.error("No financial data found.")
    st.stop()

# Filters
available_companies = sorted(financials_df['company'].unique().tolist())
years = sorted(financials_df['fiscal_year'].unique())

filter_col1, filter_col2 = st.columns([3, 1])
with filter_col1:
    selected_companies = st.multiselect("🏢 Compare Companies", available_companies, default=available_companies[:2])
with filter_col2:
    selected_year = st.selectbox("📅 Fiscal Year", years, index=len(years)-1)

if not selected_companies:
    st.warning("Select at least one company.")
    st.stop()

filtered = financials_df[
    (financials_df['company'].isin(selected_companies)) & 
    (financials_df['fiscal_year'] == selected_year)
]

# Insight Generation
def generate_insights(df):
    insights = []
    
    # 1. Growth Insight
    max_growth_co = df.loc[df['yoy_growth_pct'].idxmax()]
    insights.append(f"**Growth Leader**: **{max_growth_co['company']}** leads with **{max_growth_co['yoy_growth_pct']}%** YoY growth.")
    
    # 2. R&D Intensity Insight
    max_rd_co = df.loc[df['rd_pct_of_revenue'].idxmax()]
    insights.append(f"**Innovation Bets**: **{max_rd_co['company']}** is the most R&D-intensive, reinvesting **{max_rd_co['rd_pct_of_revenue']}%** of revenue (${max_rd_co['rd_spend_usd_b']}B).")
    
    # 3. Scale Insight
    max_rev_co = df.loc[df['total_revenue_usd_b'].idxmax()]
    insights.append(f"**Scale**: **{max_rev_co['company']}** is the largest by revenue at **${max_rev_co['total_revenue_usd_b']}B**.")
    
    return insights

if not filtered.empty:
    with st.container():
        st.subheader("💡 Key Insights")
        insights = generate_insights(filtered)
        for i in insights:
            st.markdown(f"- {i}")
    st.markdown("---")

# Visuals Section
col_left, col_right = st.columns(2)

# 1. Revenue & Growth
with col_left:
    st.subheader("📊 Scale & Momentum")
    
    fig = go.Figure()
    
    # Revenue Bar help
    fig.add_trace(go.Bar(
        x=filtered['company'],
        y=filtered['total_revenue_usd_b'],
        name='Revenue ($B)',
        marker_color='#0460A9',
        yaxis='y',
        offsetgroup=1
    ))
    
    # Growth Line
    fig.add_trace(go.Scatter(
        x=filtered['company'],
        y=filtered['yoy_growth_pct'],
        name='YoY Growth (%)',
        mode='lines+markers',
        marker=dict(size=12, color='#10B981'),
        line=dict(width=3),
        yaxis='y2'
    ))
    
    fig.update_layout(**chart_style)
    fig.update_layout(
        height=400,
        yaxis=dict(title="Revenue ($B)", side="left", showgrid=True),
        yaxis2=dict(title="Growth (%)", side="right", overlaying="y", showgrid=False),
        legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center"),
        hovermode='x unified'
    )
    st.plotly_chart(fig, use_container_width=True)

# 2. R&D Efficiency
with col_right:
    st.subheader("🧪 Innovation Intensity")
    
    fig = px.scatter(
        filtered,
        x='total_revenue_usd_b',
        y='rd_pct_of_revenue',
        size='rd_spend_usd_b',
        color='company',
        text='company',
        labels={
            'total_revenue_usd_b': 'Total Revenue ($B)',
            'rd_pct_of_revenue': 'R&D as % of Revenue',
            'rd_spend_usd_b': 'R&D Spend ($B)'
        }
    )
    fig.update_traces(textposition='top center')
    fig.update_layout(**chart_style)
    fig.update_layout(
        title=dict(text="R&D Efficiency vs. Revenue", font=dict(size=22)),
        height=400,
        showlegend=False,
        xaxis=dict(title="Total Revenue ($B)", showgrid=True),
        yaxis=dict(title="R&D as % of Revenue", showgrid=True, ticksuffix="%")
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# 3. Regional Split
st.subheader("🌍 Regional Revenue Composition")

if not filtered.empty:
    # Prepare data for stacked bar
    regional_cols = ['us_revenue_pct', 'europe_revenue_pct', 'row_revenue_pct']
    regional_labels = {'us_revenue_pct': 'US', 'europe_revenue_pct': 'Europe', 'row_revenue_pct': 'RoW'}
    
    regional_data = filtered.melt(
        id_vars=['company'], 
        value_vars=regional_cols,
        var_name='Region', 
        value_name='Percentage'
    )
    regional_data['Region'] = regional_data['Region'].map(regional_labels)
    
    fig = px.bar(
        regional_data,
        x='company',
        y='Percentage',
        color='Region',
        text='Percentage',
        color_discrete_map={'US': '#0460A9', 'Europe': '#00A651', 'RoW': '#64748B'}
    )
    fig.update_traces(texttemplate='%{text:.0f}%', textposition='inside')
    fig.update_layout(**chart_style)
    fig.update_layout(height=400, legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Detailed Table
st.subheader("📋 Financial Performance")

display_cols = ['company', 'fiscal_year', 'total_revenue_usd_b', 'yoy_growth_pct', 
               'rd_spend_usd_b', 'rd_pct_of_revenue', 'operating_income_usd_b']
display_df = filtered[display_cols].copy()
display_df.columns = ['Company', 'FY', 'Revenue ($B)', 'Growth (%)', 'R&D Spend ($B)', 'R&D (%)', 'Op. Income ($B)']

# Export
export_col1, export_col2 = st.columns([1, 5])
with export_col1:
    company_label = "Multi-Company"
    excel_data = export_dataframe_to_excel(display_df, company_name=company_label)
    st.download_button("📥 Excel Export", excel_data, "financials.xlsx")

st.dataframe(
    display_df.style.format({
        'Revenue ($B)': '${:,.1f}',
        'Growth (%)': '{:+.1f}%', 
        'R&D Spend ($B)': '${:,.1f}',
        'R&D (%)': '{:.1f}%',
        'Op. Income ($B)': '${:,.1f}'
    }),
    use_container_width=True,
    hide_index=True
)
