"""
Shared utilities for multi-company data handling across dashboard pages.
"""

import streamlit as st
import pandas as pd
from utils.real_data_loader import load_all_real_data, transform_for_dashboard


def get_company_selector(data_df, column_name='company', default_company='Novartis'):
    """
    Create a company selector in the sidebar and return selected companies.
    
    Args:
        data_df: DataFrame containing company column
        column_name: Name of the company column
        default_company: Default company to select
    
    Returns:
        list: Selected companies
    """
    st.sidebar.markdown("### 🏢 Company Selection")
    
    if column_name in data_df.columns:
        available_companies = sorted(data_df[column_name].unique().tolist())
    else:
        available_companies = [default_company]
    
    selected_companies = st.sidebar.multiselect(
        "Select Companies",
        options=available_companies,
        default=[default_company] if default_company in available_companies else available_companies[:1],
        help="Select one or more companies to analyze"
    )
    
    if not selected_companies:
        st.warning("Please select at least one company.")
        st.stop()
    
    st.sidebar.success(f"📊 Real Data ({len(selected_companies)} companies)")
    
    return selected_companies


def filter_by_companies(df, selected_companies, company_column='company'):
    """
    Filter a DataFrame by the selected companies.
    
    Args:
        df: DataFrame to filter
        selected_companies: List of selected company names
        company_column: Name of the company column
    
    Returns:
        Filtered DataFrame
    """
    if company_column in df.columns:
        return df[df[company_column].isin(selected_companies)]
    elif 'Company' in df.columns:
        return df[df['Company'].isin(selected_companies)]
    return df


def get_dynamic_title(selected_companies, base_title):
    """
    Generate a dynamic page title based on selected companies.
    
    Args:
        selected_companies: List of selected company names
        base_title: Base title for the page
    
    Returns:
        str: Dynamic title
    """
    if len(selected_companies) == 1:
        return f"{base_title} | {selected_companies[0]}"
    else:
        return f"{base_title} | {len(selected_companies)} Companies"
