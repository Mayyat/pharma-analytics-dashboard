"""
Product Portfolio Page
Primary Question: How dependent is each company on a small number of products?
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
    page_title="Product Portfolio",
    page_icon="💊",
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

st.title("💊 Product Portfolio Strategy")
st.markdown("*Primary Question: How dependent is each company on a small number of products?*")

# Load Data
@st.cache_data
def load_data():
    real_data = load_all_real_data()
    sales_df = real_data.get('product_sales', pd.DataFrame())
    financials_df = real_data.get('company_financials', pd.DataFrame())
    return sales_df, financials_df

sales_df, financials_df = load_data()

if sales_df.empty:
    st.error("No product data found.")
    st.stop()

# Filters
available_companies = sorted(sales_df['company'].unique().tolist())
filter_col1, filter_col2 = st.columns([3, 1])
with filter_col1:
    selected_companies = st.multiselect("🏢 Compare Companies", available_companies, default=available_companies[:2])

if not selected_companies:
    st.warning("Select at least one company.")
    st.stop()

# Filter Data
filtered_sales = sales_df[sales_df['company'].isin(selected_companies)].copy()
# Get latest year revenue for calculation
latest_year = financials_df['fiscal_year'].max()
filtered_financials = financials_df[
    (financials_df['company'].isin(selected_companies)) & 
    (financials_df['fiscal_year'] == latest_year)
].set_index('company')

# Calculate Metrics
company_metrics = []
all_products_data = []

for company in selected_companies:
    company_products = filtered_sales[filtered_sales['company'] == company].copy()
    if company in filtered_financials.index:
        total_rev = filtered_financials.loc[company, 'total_revenue_usd_b'] * 1000 # Convert to M
    else:
        total_rev = company_products['fy2024_sales_usd_m'].sum() # Fallback

    # Calculate % contribution
    company_products['revenue_share_pct'] = (company_products['fy2024_sales_usd_m'] / total_rev) * 100
    
    # Sort by share
    company_products = company_products.sort_values('revenue_share_pct', ascending=False)
    
    # Top 3 Concentration
    top_3_share = company_products.head(3)['revenue_share_pct'].sum()
    top_product = company_products.iloc[0]
    
    company_metrics.append({
        'Company': company,
        'Top_3_Concentration': top_3_share,
        'Top_Product': top_product['product_name'],
        'Top_Product_Share': top_product['revenue_share_pct'],
        'Product_Count': len(company_products)
    })
    
    all_products_data.append(company_products)

combined_products = pd.concat(all_products_data)
metrics_df = pd.DataFrame(company_metrics).set_index('Company')

# Insight Generation
def generate_insights(metrics):
    insights = []
    
    # concentration risk
    high_risk_co = metrics['Top_3_Concentration'].idxmax()
    high_risk_val = metrics.loc[high_risk_co, 'Top_3_Concentration']
    insights.append(f"**Concentration Risk**: **{high_risk_co}** is highly dependent on its top 3 products, which generate **{high_risk_val:.1f}%** of total revenue.")
    
    # top product dependency
    top_dep_co = metrics['Top_Product_Share'].idxmax()
    top_dep_prod = metrics.loc[top_dep_co, 'Top_Product']
    top_dep_val = metrics.loc[top_dep_co, 'Top_Product_Share']
    insights.append(f"**Single Product Exposure**: **{top_dep_co}** relies on **{top_dep_prod}** for **{top_dep_val:.1f}%** of its business.")
    
    # Diversification
    low_risk_co = metrics['Top_3_Concentration'].idxmin()
    insights.append(f"**Best Diversification**: **{low_risk_co}** has the most balanced portfolio, with top 3 products only contributing **{metrics.loc[low_risk_co, 'Top_3_Concentration']:.1f}%**.")
    
    return insights

with st.container():
    st.subheader("💡 Key Insights")
    insights = generate_insights(metrics_df)
    for i in insights:
        st.markdown(f"- {i}")
st.markdown("---")

# Visuals
col_left, col_right = st.columns(2)

# 1. Concentration Ratio
with col_left:
    st.subheader("⚠️ Concentration Risk (Top 3 Products)")
    
    fig = px.bar(
        metrics_df.reset_index(),
        x='Company',
        y='Top_3_Concentration',
        color='Top_3_Concentration',
        color_continuous_scale='Reds',
        text='Top_3_Concentration'
    )
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.update_layout(**chart_style)
    fig.update_layout(
        title=dict(text="Revenue Share by Product", font=dict(size=22)),
        xaxis=dict(title="Product", showgrid=False),
        yaxis=dict(title="Revenue Share (%)", range=[0, 100]),
        height=400, # Preserve height
        showlegend=False # Preserve showlegend
    )
    st.plotly_chart(fig, use_container_width=True)

# 2. Portfolio Compostion
with col_right:
    st.subheader("📊 Portfolio Composition (Top 5 vs Rest)")
    
    composition_data = []
    for company in selected_companies:
        prods = combined_products[combined_products['company'] == company]
        top5 = prods.head(5).copy()
        top5['Category'] = top5['product_name']
        
        rest_share = 100 - top5['revenue_share_pct'].sum()
        
        # Add top 5
        for _, row in top5.iterrows():
            composition_data.append({
                'Company': company,
                'Category': row['product_name'],
                'Share': row['revenue_share_pct']
            })
            
        # Add Rest
        composition_data.append({
            'Company': company,
            'Category': 'Rest of Portfolio',
            'Share': max(0, rest_share)
        })
        
    comp_df_viz = pd.DataFrame(composition_data)
    
    fig = px.bar(
        comp_df_viz,
        x='Company',
        y='Share',
        color='Category',
        color_discrete_sequence=px.colors.qualitative.Prism
    )
    fig.update_layout(**chart_style)
    fig.update_layout(
        height=400,
        yaxis=dict(title="Revenue Contribution (%)"),
        legend=dict(orientation="h", y=-0.2)
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Top Products Table (Relative Only)
st.subheader("📋 Key Revenue Drivers (% of Company Sales)")

display_df = combined_products[['company', 'product_name', 'therapy_area', 'revenue_share_pct']].copy()
display_df = display_df.head(20) # Show top 20 across selected companies
display_df.columns = ['Company', 'Product', 'Therapy Area', 'Revenue Share (%)']

# Export
export_col1, export_col2 = st.columns([1, 5])
with export_col1:
    company_label = "Multi-Company"
    excel_data = export_dataframe_to_excel(display_df, company_name=company_label)
    st.download_button("📥 Excel Export", excel_data, "portfolio_concentration.xlsx")

st.dataframe(
    display_df.style.format({'Revenue Share (%)': '{:.1f}%'}).background_gradient(subset=['Revenue Share (%)'], cmap='Reds'),
    use_container_width=True,
    hide_index=True
)
