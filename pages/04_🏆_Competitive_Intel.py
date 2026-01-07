"""
Competitive Intelligence Page
Primary Question: Which therapy areas are overcrowded vs defensible?
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CHART_COLORS, THERAPY_AREA_COLORS
from utils.theme import apply_theme, create_theme_toggle, render_sidebar_logo, get_plotly_template
from utils.real_data_loader import load_all_real_data
from auth.login import require_auth, show_user_info
from utils.export_excel import export_dataframe_to_excel

# Page config
st.set_page_config(
    page_title="Competitive Intelligence",
    page_icon="🏆",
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

st.title("🏆 Market Saturation Analysis")
st.markdown("*Primary Question: Which therapy areas are overcrowded vs defensible?*")

# Load Data
@st.cache_data
def load_data():
    real_data = load_all_real_data()
    return real_data.get('competition_landscape', pd.DataFrame())

comp_df = load_data()

if comp_df.empty:
    st.error("No competition data found.")
    st.stop()

# Filters
available_tas = sorted(comp_df['therapy_area'].unique().tolist())
filter_col1, filter_col2 = st.columns([3, 1])
with filter_col1:
    selected_tas = st.multiselect("🎯 Filter Therapy Areas", available_tas, default=available_tas)

if not selected_tas:
    st.warning("Select at least one therapy area.")
    st.stop()

filtered = comp_df[comp_df['therapy_area'].isin(selected_tas)].copy()

# Metric Calculation: Saturation Density
# Density = (Num Drugs * Num Companies) / 10 (Normalization factor)
filtered['Density_Score'] = (filtered['num_drugs'] * filtered['num_companies']) / 10

# Insight Generation
def generate_insights(df):
    insights = []
    
    # 1. Overcrowding
    if not df.empty:
        max_sat = df.loc[df['competition_intensity_score'].idxmax()]
        insights.append(f"**Red Ocean Alert**: **{max_sat['therapy_area']}** is the most overcrowded space with **{max_sat['num_companies']} active companies** and {max_sat['num_drugs']} competing assets.")
    
    # 2. Opportunity
    min_sat = df.loc[df['competition_intensity_score'].idxmin()]
    insights.append(f"**Blue Ocean Opportunity**: **{min_sat['therapy_area']}** has the lowest competition intensity ({min_sat['competition_intensity_score']:.2f}), suggesting high barrier to entry or niche focus.")
    
    # 3. Market Structure
    avg_companies = df['num_companies'].mean()
    insights.append(f"**Market Structure**: On average, each therapy area is contested by **{avg_companies:.0f}** major players.")
    
    return insights

with st.container():
    st.subheader("💡 Key Insights")
    insights = generate_insights(filtered)
    for i in insights:
        st.markdown(f"- {i}")
st.markdown("---")

# Visuals
col_left, col_right = st.columns(2)

# 1. Saturation Matrix (Scatter)
with col_left:
    st.subheader("📊 Saturation Matrix")
    
    fig = px.scatter(
        filtered,
        x='num_companies',
        y='num_drugs',
        color='market_saturation',
        size='competition_intensity_score',
        text='therapy_area',
        labels={
            'num_companies': 'Number of Competitors',
            'num_drugs': 'Number of Competing Assets'
        },
        color_discrete_map={'High': '#EF4444', 'Medium': '#F59E0B', 'Low': '#10B981', 'Very High': '#B91C1C'}
    )
    fig.update_traces(textposition='top center')
    fig.update_layout(**chart_style)
    fig.update_layout(
        title=dict(text="Market Saturation by Therapy Area", font=dict(size=22)),
        xaxis=dict(title="Number of Competitors", showgrid=True),
        yaxis=dict(showgrid=True, title="Asset Count"),
        height=500
    )
    st.plotly_chart(fig, use_container_width=True)

# 2. Intensity Score (Bar)
with col_right:
    st.subheader("⚡ Competition Intensity Index")
    
    filtered_sorted = filtered.sort_values('competition_intensity_score', ascending=True)
    
    fig = px.bar(
        filtered_sorted,
        x='competition_intensity_score',
        y='therapy_area',
        orientation='h',
        color='market_saturation',
        color_discrete_map={'High': '#EF4444', 'Medium': '#F59E0B', 'Low': '#10B981', 'Very High': '#B91C1C'},
        text='competition_intensity_score'
    )
    fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    fig.update_layout(**chart_style)
    fig.update_layout(
        height=400,
        xaxis=dict(title="Intensity Score (0-1)", range=[0, 1.1]),
        yaxis=dict(title=""),
        legend=dict(orientation="h", y=-0.2)
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Descriptive Table
st.subheader("📋 Competitive Landscape Details")

display_df = filtered[['therapy_area', 'num_companies', 'num_drugs', 'market_saturation', 'major_companies']].copy()
display_df.columns = ['Therapy Area', 'Competitors', 'Assets', 'Saturation', 'Key Players']

# Export
export_col1, export_col2 = st.columns([1, 5])
with export_col1:
    company_label = "Multi-Company"
    excel_data = export_dataframe_to_excel(display_df, company_name=company_label)
    st.download_button("📥 Excel Export", excel_data, "competitive_intel.xlsx")

def highlight_saturation(val):
    color = '#EF4444' if val in ['High', 'Very High'] else '#10B981' if val == 'Low' else '#F59E0B'
    return f'color: {color}; font-weight: bold'

st.dataframe(
    display_df.style.applymap(highlight_saturation, subset=['Saturation']),
    use_container_width=True,
    hide_index=True
)
