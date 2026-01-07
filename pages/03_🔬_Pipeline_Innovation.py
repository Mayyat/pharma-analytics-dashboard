"""
Pipeline Innovation Page
Primary Question: How diversified and mature is each company’s pipeline?
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CHART_COLORS, THERAPY_AREA_COLORS, PHASE_COLORS
from utils.theme import apply_theme, create_theme_toggle, render_sidebar_logo, get_plotly_template
from utils.real_data_loader import load_all_real_data
from auth.login import require_auth, show_user_info
from utils.export_excel import export_dataframe_to_excel

# Page config
st.set_page_config(
    page_title="Pipeline Innovation",
    page_icon="🔬",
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

st.title("🔬 Pipeline Maturity & Diversity")
st.markdown("*Primary Question: How diversified and mature is each company’s pipeline?*")

# Load Data
@st.cache_data
def load_data():
    from database.db_manager import get_db
    db = get_db()
    return db.get_table_as_dataframe('pipeline_drugs')

pipeline_df = load_data()

if pipeline_df.empty:
    st.error("No pipeline data found.")
    st.stop()

# Filters
available_companies = sorted(pipeline_df['company'].unique().tolist())
filter_col1, filter_col2 = st.columns([3, 1])
with filter_col1:
    selected_companies = st.multiselect("🏢 Compare Companies", available_companies, default=available_companies[:2])

if not selected_companies:
    st.warning("Select at least one company.")
    st.stop()

filtered = pipeline_df[pipeline_df['company'].isin(selected_companies)].copy()

# Insight Generation
def generate_insights(df):
    insights = []
    
    # 1. Maturity
    phase3 = df[df['phase'] == 'Phase 3']
    if not phase3.empty:
        leader = phase3['company'].value_counts().idxmax()
        count = phase3['company'].value_counts().max()
        insights.append(f"**Late-Stage Maturity**: **{leader}** leads with **{count}** assets in Phase 3.")
    
    # 2. Volume
    vol_leader = df['company'].value_counts().idxmax()
    vol_count = df['company'].value_counts().max()
    insights.append(f"**Pipeline Volume**: **{vol_leader}** has the largest total pipeline ({vol_count} assets).")
    
    # 3. Focus Area
    top_ta = df['therapy_area'].value_counts().idxmax()
    insights.append(f"**Therapeutic Focus**: The combined pipeline is heavily weighted towards **{top_ta}**.")
    
    return insights

with st.container():
    st.subheader("💡 Key Insights")
    insights = generate_insights(filtered)
    for i in insights:
        st.markdown(f"- {i}")
st.markdown("---")

# Visuals
col_left, col_right = st.columns(2)

# 1. Pipeline by Stage (Bar)
with col_left:
    st.subheader("📊 Pipeline Stage Distribution")
    
    stage_data = filtered.groupby(['company', 'phase']).size().reset_index(name='Count')
    
    # Order phases
    phase_order = ['Phase 1', 'Phase 2', 'Phase 3']
    stage_data['phase'] = pd.Categorical(stage_data['phase'], categories=phase_order, ordered=True)
    stage_data = stage_data.sort_values('phase')
    
    fig = px.bar(
        stage_data,
        x='company',
        y='Count',
        color='phase',
        color_discrete_map={'Phase 1': '#94A3B8', 'Phase 2': '#F59E0B', 'Phase 3': '#10B981'},
        text='Count'
    )
    fig.update_traces(textposition='inside')
    fig.update_layout(**chart_style)
    fig.update_layout(height=400, yaxis=dict(title="Number of Assets"), legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, use_container_width=True)

# 2. Therapy Area Distribution (Horizontal Bar - REPLACEMENT)
with col_right:
    st.subheader("🎯 Therapeutic Area Diversity")
    
    ta_data = filtered.groupby(['therapy_area', 'company']).size().reset_index(name='Count')
    
    fig = px.bar(
        ta_data,
        y='therapy_area',
        x='Count',
        color='company',
        orientation='h',
        barmode='group'
    )
    fig.update_layout(**chart_style)
    fig.update_layout(
        height=400, 
        yaxis=dict(title=""), 
        xaxis=dict(title="Number of Assets"),
        legend=dict(orientation="h", y=-0.2)
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# 3. Diversity Heatmap
st.subheader("🌡️ Heatmap: Portfolio Density")

heatmap_data = filtered.groupby(['company', 'therapy_area']).size().unstack(fill_value=0)

fig = px.imshow(
    heatmap_data,
    labels=dict(x="Therapy Area", y="Company", color="Count"),
    x=heatmap_data.columns,
    y=heatmap_data.index,
    color_continuous_scale="Blues"
)
fig.update_layout(**chart_style)
fig.update_layout(height=400)
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Descriptive Table
st.subheader("📋 Pipeline Asset List")

display_df = filtered[['company', 'drug_name', 'phase', 'therapy_area', 'indication']].copy()
display_df.columns = ['Company', 'Drug', 'Phase', 'Therapy Area', 'Indication']

# Export
export_col1, export_col2 = st.columns([1, 5])
with export_col1:
    company_label = "Multi-Company"
    excel_data = export_dataframe_to_excel(display_df, company_name=company_label)
    st.download_button("📥 Excel Export", excel_data, "pipeline_inventory.xlsx")

st.button("Total Assets: " + str(len(display_df)), disabled=True)
st.dataframe(display_df, use_container_width=True, hide_index=True)
