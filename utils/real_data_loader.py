"""
Real Data Loader for Global Pharma Intelligence Dashboard
Loads verified Novartis data from real_data/ folder
"""

import pandas as pd
import os
from pathlib import Path


def get_real_data_path():
    """Get path to real_data folder."""
    return Path(__file__).parent.parent / "real_data"


def load_company_financials():
    """Load company financials data.
    
    Returns DataFrame with columns:
    - company, fiscal_year, total_revenue_usd_b, yoy_growth_pct
    - operating_income_usd_b, net_income_usd_b, rd_spend_usd_b
    - rd_pct_of_revenue, us_revenue_pct, europe_revenue_pct, row_revenue_pct
    - validation_flag
    """
    path = get_real_data_path() / "company_financials.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def load_product_sales():
    """Load product sales data.
    
    Returns DataFrame with columns:
    - product_name, us_brand_name, company, product_type, therapy_area
    - indication, fy2022_sales_usd_m, fy2023_sales_usd_m, fy2024_sales_usd_m
    - pct_of_company_revenue, patent_expiry_year, biosimilar_generic_risk
    - key_competitors, data_confidence
    """
    path = get_real_data_path() / "product_sales.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def load_patent_risk():
    """Load patent risk data.
    
    Returns DataFrame with columns:
    - product_name, company, patent_region, patent_expiry_year
    - years_to_expiry, fy2024_revenue_usd_m, revenue_at_risk_usd_m
    - biosimilar_approved, generic_competition
    """
    path = get_real_data_path() / "patent_risk.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def load_competition_landscape():
    """Load competition landscape data.
    
    Returns DataFrame with columns:
    - therapy_area, num_drugs, num_companies, major_companies
    - market_saturation, competition_definition, data_basis
    - competition_intensity_score
    """
    path = get_real_data_path() / "competition_landscape.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def load_patient_impact():
    """Load patient impact data.
    
    Returns DataFrame with columns:
    - therapy_area, disease_type, disease_severity, global_patient_pop_millions
    - population_basis, treatment_type, total_revenue_usd_b, revenue_per_million_patients
    """
    path = get_real_data_path() / "patient_impact.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()



def load_risk_scores():
    """Load risk scores data.
    
    Returns DataFrame with columns:
    - company, revenue_concentration_ratio, competition_intensity_avg
    - patent_risk_score, composite_risk_score
    """
    path = get_real_data_path() / "risk_scores.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def load_pipeline_drugs():
    """Load pipeline drugs data.
    
    Returns DataFrame with columns:
    - drug_name, company, phase, therapy_area, indication
    - target_approval_year, probability_of_success, peak_sales_estimate_usd_b
    """
    path = get_real_data_path() / "pipeline_drugs.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def load_all_real_data():
    """Load all real data datasets.
    
    Returns:
        dict: Dictionary with all datasets
    """
    return {
        'company_financials': load_company_financials(),
        'product_sales': load_product_sales(),
        'patent_risk': load_patent_risk(),
        'competition_landscape': load_competition_landscape(),
        'patient_impact': load_patient_impact(),
        'risk_scores': load_risk_scores(),
        'pipeline_drugs': load_pipeline_drugs(),
    }


def transform_for_dashboard(data: dict) -> dict:
    """Transform real data for dashboard compatibility.
    
    Args:
        data: Dictionary from load_all_real_data()
    
    Returns:
        dict: Transformed data ready for dashboard visualizations
    """
    transformed = {}
    
    # Product sales - pivot for multi-year view with regional breakdown
    product_sales = data['product_sales'].copy()
    financials = data['company_financials'].copy()
    
    if not product_sales.empty:
        # Create long format for time series with regional breakdown
        products_long = []
        for _, row in product_sales.iterrows():
            company = row['company']
            
            # Get regional percentages from financials (use 2024 data)
            company_fin = financials[(financials['company'] == company) & (financials['fiscal_year'] == 2024)]
            if not company_fin.empty:
                us_pct = company_fin['us_revenue_pct'].values[0] / 100
                eu_pct = company_fin['europe_revenue_pct'].values[0] / 100
                row_pct = company_fin['row_revenue_pct'].values[0] / 100
            else:
                us_pct, eu_pct, row_pct = 0.42, 0.28, 0.30  # Default Novartis split
            
            for year in [2022, 2023, 2024]:
                sales = row[f'fy{year}_sales_usd_m']
                
                # Add global entry
                products_long.append({
                    'Product': row['product_name'],
                    'Company': row['company'],
                    'Therapy_Area': row['therapy_area'],
                    'Year': year,
                    'Sales_USD_m': sales,
                    'Period': 'FY',
                    'Region': 'Global',
                    'Product_Type': row['product_type'],
                    'Patent_Expiry': row['patent_expiry_year'],
                    'Data_Confidence': row['data_confidence'],
                })
                
                # Add regional entries
                for region, pct in [('US', us_pct), ('Europe', eu_pct), ('Rest of World', row_pct)]:
                    products_long.append({
                        'Product': row['product_name'],
                        'Company': row['company'],
                        'Therapy_Area': row['therapy_area'],
                        'Year': year,
                        'Sales_USD_m': sales * pct,
                        'Period': f'{region}',
                        'Region': region,
                        'Product_Type': row['product_type'],
                        'Patent_Expiry': row['patent_expiry_year'],
                        'Data_Confidence': row['data_confidence'],
                    })
                    
        transformed['sales_df'] = pd.DataFrame(products_long)
    
    # Company financials
    if not data['company_financials'].empty:
        transformed['financials_df'] = data['company_financials'].copy()
    
    # Patent risk
    if not data['patent_risk'].empty:
        transformed['patent_df'] = data['patent_risk'].copy()
    
    # Competition
    if not data['competition_landscape'].empty:
        transformed['competition_df'] = data['competition_landscape'].copy()
    
    # Patient impact
    if not data['patient_impact'].empty:
        transformed['patient_df'] = data['patient_impact'].copy()
    
    # Risk scores
    if not data['risk_scores'].empty:
        transformed['risk_df'] = data['risk_scores'].copy()
    
    return transformed


def check_data_quality(data: dict) -> dict:
    """Check data quality and return summary.
    
    Returns:
        dict: Quality metrics for each dataset
    """
    quality = {}
    
    for name, df in data.items():
        if df is not None and not df.empty:
            quality[name] = {
                'rows': len(df),
                'columns': len(df.columns),
                'missing_pct': df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100,
                'status': 'OK'
            }
        else:
            quality[name] = {
                'rows': 0,
                'columns': 0,
                'missing_pct': 100,
                'status': 'MISSING'
            }
    
    return quality
