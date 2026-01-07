"""
PDF Export Utility
Generates PDF reports from dashboard data and charts.
"""

import pandas as pd
from io import BytesIO
from typing import Dict, List, Optional, Any
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def create_pdf_report(
    data: Dict[str, pd.DataFrame],
    title: str = "Global Pharma Market Intelligence Report",
    company_name: str = "Multi-Company",
    charts: Optional[List[bytes]] = None
) -> bytes:
    """Create a PDF report with data tables.
    
    Args:
        data: Dictionary of section_name -> DataFrame
        title: Report title
        company_name: Company name for header
        charts: Optional list of chart images as bytes
        
    Returns:
        PDF file as bytes
    """
    output = BytesIO()
    
    doc = SimpleDocTemplate(
        output,
        pagesize=landscape(letter),
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=12,
        textColor=colors.HexColor('#0460A9'),
        alignment=TA_CENTER
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=24,
        textColor=colors.gray,
        alignment=TA_CENTER
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontSize=16,
        spaceBefore=20,
        spaceAfter=12,
        textColor=colors.HexColor('#1E293B')
    )
    
    # Title page
    elements.append(Paragraph(f"💊 {company_name}", title_style))
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(
        f"Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}",
        subtitle_style
    ))
    elements.append(Spacer(1, 36))
    
    # Add data tables
    for section_name, df in data.items():
        if df.empty:
            continue
            
        elements.append(Paragraph(section_name, section_style))
        
        # Convert DataFrame to table data
        table_data = [df.columns.tolist()] + df.head(50).values.tolist()  # Limit to 50 rows
        
        # Create table
        table = Table(table_data, repeatRows=1)
        
        # Style the table
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0460A9')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8FAFC')),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F1F5F9')]),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 24))
        
        if len(df) > 50:
            elements.append(Paragraph(
                f"Note: Showing first 50 of {len(df)} rows",
                styles['Italic']
            ))
    
    # Build PDF
    doc.build(elements)
    
    output.seek(0)
    return output.getvalue()


def export_simple_pdf(
    df: pd.DataFrame,
    title: str = "Data Export",
    company_name: str = "Global Pharma Market Intelligence"
) -> bytes:
    """Export a single DataFrame to PDF.
    
    Args:
        df: DataFrame to export
        title: Report title
        company_name: Company name for header
        
    Returns:
        PDF file as bytes
    """
    return create_pdf_report(
        data={title: df},
        title=title,
        company_name=company_name
    )
