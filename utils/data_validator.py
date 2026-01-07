"""
CSV Validation Module
Validates uploaded CSV files against expected schemas.
"""

import pandas as pd
from typing import Dict, List, Tuple, Optional


# Expected schemas for each CSV type
SCHEMAS = {
    'company_financials': {
        'required_columns': ['company', 'fiscal_year', 'total_revenue_usd_b'],
        'optional_columns': ['yoy_growth_pct', 'operating_income_usd_b', 'net_income_usd_b', 
                            'rd_spend_usd_b', 'rd_pct_of_revenue', 'us_revenue_pct', 
                            'europe_revenue_pct', 'row_revenue_pct', 'validation_flag'],
        'column_types': {
            'company': 'string',
            'fiscal_year': 'integer',
            'total_revenue_usd_b': 'numeric',
            'yoy_growth_pct': 'numeric',
        }
    },
    'product_sales': {
        'required_columns': ['product_name', 'company', 'therapy_area'],
        'optional_columns': ['us_brand_name', 'product_type', 'indication', 
                            'fy2022_sales_usd_m', 'fy2023_sales_usd_m', 'fy2024_sales_usd_m',
                            'pct_of_company_revenue', 'patent_expiry_year', 
                            'biosimilar_generic_risk', 'key_competitors', 'data_confidence'],
        'column_types': {
            'product_name': 'string',
            'company': 'string',
            'therapy_area': 'string',
        }
    },
    'patent_risk': {
        'required_columns': ['product_name', 'company', 'patent_expiry_year'],
        'optional_columns': ['patent_region', 'years_to_expiry', 'fy2024_revenue_usd_m',
                            'revenue_at_risk_usd_m', 'biosimilar_approved', 'generic_competition'],
        'column_types': {
            'product_name': 'string',
            'company': 'string',
            'patent_expiry_year': 'integer',
        }
    },
    'competition_landscape': {
        'required_columns': ['therapy_area', 'num_drugs', 'num_companies'],
        'optional_columns': ['major_companies', 'market_saturation', 'competition_definition',
                            'data_basis', 'competition_intensity_score'],
        'column_types': {
            'therapy_area': 'string',
            'num_drugs': 'integer',
            'num_companies': 'integer',
        }
    },
    'patient_impact': {
        'required_columns': ['therapy_area', 'disease_type'],
        'optional_columns': ['disease_severity', 'global_patient_pop_millions', 
                            'population_basis', 'treatment_type', 'total_revenue_usd_b',
                            'revenue_per_million_patients'],
        'column_types': {
            'therapy_area': 'string',
            'disease_type': 'string',
        }
    },
    'risk_scores': {
        'required_columns': ['company'],
        'optional_columns': ['revenue_concentration_ratio', 'competition_intensity_avg',
                            'patent_risk_score', 'composite_risk_score'],
        'column_types': {
            'company': 'string',
        }
    },
    'pipeline_drugs': {
        'required_columns': ['drug_name', 'company', 'phase', 'therapy_area'],
        'optional_columns': ['indication', 'target_approval_year', 'probability_of_success',
                            'peak_sales_estimate_usd_b'],
        'column_types': {
            'drug_name': 'string',
            'company': 'string',
            'phase': 'string',
            'therapy_area': 'string',
        }
    },
}


def validate_csv(df: pd.DataFrame, csv_type: str) -> Tuple[bool, List[str]]:
    """Validate a DataFrame against expected schema.
    
    Args:
        df: DataFrame to validate
        csv_type: Type of CSV (key in SCHEMAS dict)
        
    Returns:
        Tuple of (is_valid, list of error messages)
    """
    errors = []
    
    if csv_type not in SCHEMAS:
        return False, [f"Unknown CSV type: {csv_type}"]
    
    schema = SCHEMAS[csv_type]
    
    # Check required columns
    missing_cols = [col for col in schema['required_columns'] if col not in df.columns]
    if missing_cols:
        errors.append(f"Missing required columns: {', '.join(missing_cols)}")
    
    # Check for empty DataFrame
    if df.empty:
        errors.append("CSV file is empty")
    
    # Check for duplicate rows (based on unique key)
    if not errors:
        if csv_type == 'company_financials':
            dupes = df.duplicated(subset=['company', 'fiscal_year'], keep=False)
        elif csv_type == 'product_sales':
            dupes = df.duplicated(subset=['product_name', 'company'], keep=False)
        elif csv_type == 'patent_risk':
            dupes = df.duplicated(subset=['product_name', 'company'], keep=False)
        elif csv_type == 'competition_landscape':
            dupes = df.duplicated(subset=['therapy_area'], keep=False)
        elif csv_type == 'patient_impact':
            dupes = df.duplicated(subset=['therapy_area'], keep=False)
        elif csv_type == 'risk_scores':
            dupes = df.duplicated(subset=['company'], keep=False)
        elif csv_type == 'pipeline_drugs':
            dupes = df.duplicated(subset=['drug_name', 'company'], keep=False)
        else:
            dupes = pd.Series([False] * len(df))
        
        if dupes.any():
            errors.append(f"Found {dupes.sum()} duplicate rows")
    
    # Check column types
    if not errors:
        for col, expected_type in schema.get('column_types', {}).items():
            if col in df.columns:
                if expected_type == 'numeric':
                    non_numeric = pd.to_numeric(df[col], errors='coerce').isna() & df[col].notna()
                    if non_numeric.any():
                        errors.append(f"Column '{col}' has non-numeric values")
                elif expected_type == 'integer':
                    try:
                        valid = df[col].apply(lambda x: pd.isna(x) or float(x) == int(float(x)))
                        if not valid.all():
                            errors.append(f"Column '{col}' should contain integers")
                    except (ValueError, TypeError):
                        errors.append(f"Column '{col}' has invalid integer values")
    
    return len(errors) == 0, errors


def get_csv_preview(df: pd.DataFrame, rows: int = 5) -> pd.DataFrame:
    """Get a preview of the DataFrame."""
    return df.head(rows)


def get_csv_stats(df: pd.DataFrame) -> Dict:
    """Get statistics about the DataFrame."""
    return {
        'rows': len(df),
        'columns': len(df.columns),
        'column_names': df.columns.tolist(),
        'null_counts': df.isnull().sum().to_dict(),
    }
