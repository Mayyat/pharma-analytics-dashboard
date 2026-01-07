"""
Excel Export Utility
Generates Excel files from dashboard data.
"""

import pandas as pd
from io import BytesIO
from typing import Dict, List, Optional
from datetime import datetime


def create_excel_report(
    data: Dict[str, pd.DataFrame],
    title: str = "Global Pharma Market Intelligence Report",
    company_name: str = "Multi-Company"
) -> bytes:
    """Create an Excel workbook with multiple sheets.
    
    Args:
        data: Dictionary of sheet_name -> DataFrame
        title: Report title
        company_name: Company name for header
        
    Returns:
        Excel file as bytes
    """
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Write each DataFrame to a separate sheet
        for sheet_name, df in data.items():
            if not df.empty:
                # Clean sheet name (max 31 chars, no special chars)
                clean_name = sheet_name[:31].replace('/', '-').replace('\\', '-')
                df.to_excel(writer, sheet_name=clean_name, index=False, startrow=2)
                
                # Add header
                worksheet = writer.sheets[clean_name]
                worksheet.cell(row=1, column=1, value=f"{company_name} - {title}")
                worksheet.cell(row=2, column=1, value=f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    output.seek(0)
    return output.getvalue()


def export_dataframe_to_excel(
    df: pd.DataFrame,
    filename: str = "export.xlsx",
    sheet_name: str = "Data",
    company_name: str = "Global Pharma Market Intelligence"
) -> bytes:
    """Export a single DataFrame to Excel.
    
    Args:
        df: DataFrame to export
        filename: Output filename (not used, just for reference)
        sheet_name: Name of the Excel sheet
        company_name: Company name for header
        
    Returns:
        Excel file as bytes
    """
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False, startrow=3)
        
        worksheet = writer.sheets[sheet_name]
        worksheet.cell(row=1, column=1, value=f"{company_name} - Data Export")
        worksheet.cell(row=2, column=1, value=f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        worksheet.cell(row=3, column=1, value=f"Total Records: {len(df)}")
    
    output.seek(0)
    return output.getvalue()


def format_currency_columns(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    """Format numeric columns as currency strings.
    
    Args:
        df: DataFrame to format
        columns: List of column names to format
        
    Returns:
        Formatted DataFrame (copy)
    """
    df_copy = df.copy()
    for col in columns:
        if col in df_copy.columns:
            df_copy[col] = df_copy[col].apply(lambda x: f"${x:,.0f}" if pd.notna(x) else "")
    return df_copy
