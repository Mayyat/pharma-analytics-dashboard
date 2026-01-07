"""
Data Loader Utilities for Novartis Pharma Dashboard
Handles CSV/XLSX file uploads, validation, and data processing
"""

import streamlit as st
import pandas as pd
from typing import Tuple, Optional, Dict, List
from pathlib import Path


def load_uploaded_file(uploaded_file) -> Optional[pd.DataFrame]:
    """Load data from an uploaded file (CSV or XLSX)."""
    if uploaded_file is None:
        return None
    
    try:
        file_extension = Path(uploaded_file.name).suffix.lower()
        
        if file_extension == '.csv':
            df = pd.read_csv(uploaded_file)
        elif file_extension in ['.xlsx', '.xls']:
            df = pd.read_excel(uploaded_file, engine='openpyxl')
        else:
            st.error(f"Unsupported file format: {file_extension}. Please upload CSV or XLSX files.")
            return None
        
        return df
    
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return None


def detect_data_type(df: pd.DataFrame) -> str:
    """Detect the type of pharma data based on column names."""
    columns_lower = [col.lower() for col in df.columns]
    
    # Sales data detection
    sales_keywords = ['sales', 'revenue', 'product', 'region', 'quarter', 'therapy']
    if sum(any(kw in col for kw in sales_keywords) for col in columns_lower) >= 2:
        return "sales"
    
    # Pipeline data detection
    pipeline_keywords = ['asset', 'phase', 'indication', 'submission', 'pipeline']
    if sum(any(kw in col for kw in pipeline_keywords) for col in columns_lower) >= 2:
        return "pipeline"
    
    # Competitor data detection
    competitor_keywords = ['competitor', 'market_share', 'company']
    if sum(any(kw in col for kw in competitor_keywords) for col in columns_lower) >= 2:
        return "competitor"
    
    # Disease/Effectiveness data detection
    disease_keywords = ['disease', 'effectiveness', 'efficacy', 'trial', 'patient']
    if sum(any(kw in col for kw in disease_keywords) for col in columns_lower) >= 2:
        return "clinical"
    
    return "generic"


def validate_sales_data(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """Validate sales data structure."""
    required_columns = ['Product', 'Year', 'Sales_USD_m', 'Therapy_Area']
    alternative_columns = {
        'Product': ['product', 'drug', 'medicine', 'brand'],
        'Year': ['year', 'fiscal_year', 'fy'],
        'Sales_USD_m': ['sales', 'revenue', 'sales_usd', 'total_sales'],
        'Therapy_Area': ['therapy_area', 'therapeutic_area', 'category', 'segment']
    }
    
    errors = []
    columns_lower = {col.lower(): col for col in df.columns}
    
    for req_col in required_columns:
        found = False
        if req_col.lower() in columns_lower:
            found = True
        else:
            for alt in alternative_columns.get(req_col, []):
                if alt in columns_lower:
                    found = True
                    break
        
        if not found:
            errors.append(f"Missing column: {req_col}")
    
    return len(errors) == 0, errors


def standardize_columns(df: pd.DataFrame, data_type: str) -> pd.DataFrame:
    """Standardize column names based on data type."""
    df = df.copy()
    
    column_mapping = {
        'sales': {
            'product': 'Product',
            'drug': 'Product',
            'medicine': 'Product',
            'brand': 'Product',
            'year': 'Year',
            'fiscal_year': 'Year',
            'fy': 'Year',
            'sales': 'Sales_USD_m',
            'revenue': 'Sales_USD_m',
            'sales_usd': 'Sales_USD_m',
            'total_sales': 'Sales_USD_m',
            'therapy_area': 'Therapy_Area',
            'therapeutic_area': 'Therapy_Area',
            'category': 'Therapy_Area',
            'segment': 'Therapy_Area',
            'region': 'Region',
            'geography': 'Region',
            'market': 'Region',
            'period': 'Period',
            'quarter': 'Quarter',
        },
        'pipeline': {
            'asset': 'Asset',
            'drug': 'Asset',
            'compound': 'Asset',
            'indication': 'Indication',
            'disease': 'Indication',
            'phase': 'Phase',
            'stage': 'Phase',
            'therapy_area': 'Therapy_Area',
            'therapeutic_area': 'Therapy_Area',
            'est_submission': 'Est_Submission',
            'submission_date': 'Est_Submission',
            'expected_date': 'Est_Submission',
        }
    }
    
    mapping = column_mapping.get(data_type, {})
    
    # Create case-insensitive mapping
    new_columns = {}
    for col in df.columns:
        col_lower = col.lower().replace(' ', '_')
        if col_lower in mapping:
            new_columns[col] = mapping[col_lower]
        else:
            new_columns[col] = col
    
    df = df.rename(columns=new_columns)
    return df


@st.cache_data
def load_sample_data() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load sample data from CSV files."""
    try:
        sales_df = pd.read_csv("product_sales_cleaned.csv")
        pipeline_df = pd.read_csv("pipeline_assets.csv")
        
        # Generate competitor data if not exists
        competitor_df = generate_competitor_data()
        
        return sales_df, pipeline_df, competitor_df
    except FileNotFoundError as e:
        st.warning(f"Sample data not found: {e}. Please generate data first.")
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()


def generate_competitor_data() -> pd.DataFrame:
    """Generate sample competitor market share data."""
    import random
    
    competitor_data = []
    therapy_areas = ['Cardiovascular', 'Immunology', 'Oncology', 'Neuroscience', 'Ophthalmology']
    companies = ['Novartis', 'Pfizer', 'Roche', 'Merck', 'Bristol-Myers Squibb', 'AstraZeneca']
    
    for ta in therapy_areas:
        shares = [random.uniform(10, 30) for _ in range(len(companies))]
        total = sum(shares)
        shares = [s / total * 100 for s in shares]
        
        for company, share in zip(companies, shares):
            competitor_data.append({
                'Company': company,
                'Therapy_Area': ta,
                'Market_Share': round(share, 1),
                'Revenue_B': round(random.uniform(1, 15), 2),
                'YoY_Growth': round(random.uniform(-5, 15), 1),
            })
    
    return pd.DataFrame(competitor_data)


def get_data_summary(df: pd.DataFrame) -> Dict:
    """Get summary statistics for the uploaded data."""
    summary = {
        'rows': len(df),
        'columns': len(df.columns),
        'column_names': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'numeric_columns': df.select_dtypes(include=['number']).columns.tolist(),
        'categorical_columns': df.select_dtypes(include=['object', 'category']).columns.tolist(),
    }
    return summary


def create_file_uploader() -> Tuple[Optional[pd.DataFrame], Optional[pd.DataFrame]]:
    """Create file upload interface in the sidebar."""
    st.sidebar.markdown("### 📤 Data Upload")
    
    with st.sidebar.expander("Upload Custom Data", expanded=False):
        sales_file = st.file_uploader(
            "Upload Sales Data",
            type=['csv', 'xlsx'],
            key="sales_upload",
            help="Upload your sales data in CSV or XLSX format"
        )
        
        pipeline_file = st.file_uploader(
            "Upload Pipeline Data",
            type=['csv', 'xlsx'],
            key="pipeline_upload",
            help="Upload your pipeline/R&D data in CSV or XLSX format"
        )
        
        sales_df = None
        pipeline_df = None
        
        if sales_file:
            sales_df = load_uploaded_file(sales_file)
            if sales_df is not None:
                st.success(f"✅ Sales data loaded: {len(sales_df)} rows")
                sales_df = standardize_columns(sales_df, 'sales')
        
        if pipeline_file:
            pipeline_df = load_uploaded_file(pipeline_file)
            if pipeline_df is not None:
                st.success(f"✅ Pipeline data loaded: {len(pipeline_df)} rows")
                pipeline_df = standardize_columns(pipeline_df, 'pipeline')
        
        return sales_df, pipeline_df


def initialize_data() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Initialize data - load from uploads or use sample data."""
    # Check if custom data is uploaded in session state
    if 'custom_sales_df' in st.session_state and st.session_state.custom_sales_df is not None:
        sales_df = st.session_state.custom_sales_df
    else:
        sales_df = None
    
    if 'custom_pipeline_df' in st.session_state and st.session_state.custom_pipeline_df is not None:
        pipeline_df = st.session_state.custom_pipeline_df
    else:
        pipeline_df = None
    
    # Load sample data if no custom data
    sample_sales, sample_pipeline, competitor_df = load_sample_data()
    
    if sales_df is None:
        sales_df = sample_sales
    if pipeline_df is None:
        pipeline_df = sample_pipeline
    
    return sales_df, pipeline_df, competitor_df
