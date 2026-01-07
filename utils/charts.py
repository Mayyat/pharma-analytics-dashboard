"""
Chart Components for Novartis Pharma Dashboard
Reusable Plotly chart builders with consistent styling
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict, Optional
import streamlit as st

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CHART_COLORS, THERAPY_AREA_COLORS, PHASE_COLORS, RISK_COLORS


def get_chart_layout(theme: str = "light", height: int = 450) -> Dict:
    """
    Get strict accessible chart layout.
    CRITICAL: Enforces White Background, Black Text, and High Contrast.
    """
    return {
        "template": "plotly_white",
        "paper_bgcolor": "#FFFFFF",
        "plot_bgcolor": "#FFFFFF",
        "font": {
            "family": "Inter, sans-serif",
            "color": "#000000",
            "size": 14  # Accessibility requirement
        },
        "colorway": CHART_COLORS,
        "height": height,
        "margin": {"l": 60, "r": 40, "t": 80, "b": 60},  # Explicit margins to prevent clipping
        "title": {
            "font": {"size": 22, "color": "#000000", "family": "Inter, sans-serif"},
            "y": 0.95,
            "x": 0,
            "xanchor": "left",
            "pad": {"b": 20}
        },
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": -0.25,  # Push legend below chart to prevent overlap
            "xanchor": "center",
            "x": 0.5,
            "font": {"size": 13, "color": "#000000"}  # Legend text size
        },
        "xaxis": {
            "automargin": True,
            "tickfont": {"size": 14, "color": "#000000"},
            "title": {"font": {"size": 14, "color": "#000000"}},
            "gridcolor": "#E5E5E5",
            "showgrid": True,
            "zeroline": True,
            "zerolinecolor": "#000000",
            "zerolinewidth": 1,
        },
        "yaxis": {
            "automargin": True,
            "tickfont": {"size": 14, "color": "#000000"},
            "title": {"font": {"size": 14, "color": "#000000"}},
            "gridcolor": "#E5E5E5",
            "showgrid": True,
            "zeroline": True,
            "zerolinecolor": "#E5E5E5", # Lighter zero line for Y to avoid distraction
        }
    }


def create_kpi_chart(value: float, target: float, title: str, theme: str = "light") -> go.Figure:
    """Create a KPI gauge chart."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        delta={'reference': target, 'relative': True, 'valueformat': '.1%'},
        title={'text': title, 'font': {'size': 16}},
        gauge={
            'axis': {'range': [0, max(value, target) * 1.2]},
            'bar': {'color': "#0460A9" if theme == "light" else "#3B82F6"},
            'bgcolor': "rgba(0,0,0,0.1)",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, target * 0.7], 'color': 'rgba(239, 68, 68, 0.3)'},
                {'range': [target * 0.7, target], 'color': 'rgba(251, 191, 36, 0.3)'},
                {'range': [target, max(value, target) * 1.2], 'color': 'rgba(16, 185, 129, 0.3)'}
            ],
            'threshold': {
                'line': {'color': "#E40046", 'width': 4},
                'thickness': 0.75,
                'value': target
            }
        }
    ))
    
    layout = get_chart_layout(theme, height=250)
    fig.update_layout(**layout)
    return fig


def create_revenue_bar_chart(df: pd.DataFrame, x: str, y: str, color: str, 
                             title: str, theme: str = "light") -> go.Figure:
    """Create a grouped bar chart for revenue comparison."""
    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        barmode='group',
        title=title,
        color_discrete_sequence=CHART_COLORS,
    )
    
    layout = get_chart_layout(theme)
    fig.update_layout(**layout)
    fig.update_traces(
        marker_line_width=0,
        opacity=0.9,
    )
    
    return fig


def create_therapy_pie_chart(df: pd.DataFrame, values: str, names: str, 
                             title: str, theme: str = "light") -> go.Figure:
    """Create a donut chart for therapy area distribution."""
    # Map colors based on therapy area
    colors = [THERAPY_AREA_COLORS.get(name, "#94A3B8") for name in df[names].unique()]
    
    fig = px.pie(
        df,
        values=values,
        names=names,
        title=title,
        hole=0.45,
        color_discrete_sequence=colors,
    )
    
    layout = get_chart_layout(theme)
    fig.update_layout(
        **layout,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.3,
            xanchor="center",
            x=0.5
        )
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate="<b>%{label}</b><br>$%{value:,.0f}M<br>%{percent}<extra></extra>"
    )
    
    return fig


def create_trend_line_chart(df: pd.DataFrame, x: str, y: str, color: str,
                            title: str, theme: str = "light") -> go.Figure:
    """Create a line chart for trends over time."""
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        title=title,
        color_discrete_sequence=CHART_COLORS,
        markers=True,
    )
    
    layout = get_chart_layout(theme)
    fig.update_layout(**layout)
    fig.update_traces(line_width=3, marker_size=8)
    
    return fig


def create_waterfall_chart(labels: List[str], values: List[float], 
                           title: str, theme: str = "light") -> go.Figure:
    """Create a waterfall chart for financial analysis."""
    # Determine measure type for each bar
    measures = []
    for i, label in enumerate(labels):
        if i == 0:
            measures.append("absolute")
        elif i == len(labels) - 1:
            measures.append("total")
        else:
            measures.append("relative")
    
    fig = go.Figure(go.Waterfall(
        name="Revenue",
        orientation="v",
        measure=measures,
        x=labels,
        y=values,
        textposition="outside",
        text=[f"${v:,.0f}M" if v >= 0 else f"-${abs(v):,.0f}M" for v in values],
        connector={"line": {"color": "rgba(0,0,0,0.3)"}},
        increasing={"marker": {"color": "#10B981"}},
        decreasing={"marker": {"color": "#EF4444"}},
        totals={"marker": {"color": "#0460A9" if theme == "light" else "#3B82F6"}},
    ))
    
    layout = get_chart_layout(theme)
    fig.update_layout(
        **layout,
        title=title,
        showlegend=False,
    )
    
    return fig


def create_pipeline_sankey(df: pd.DataFrame, theme: str = "light") -> go.Figure:
    """Create a Sankey diagram for pipeline flow visualization."""
    # Get unique values
    phases = df['Phase'].unique().tolist()
    therapy_areas = df['Therapy_Area'].unique().tolist()
    
    # Create node labels
    all_nodes = phases + therapy_areas
    node_indices = {node: i for i, node in enumerate(all_nodes)}
    
    # Create links
    links = df.groupby(['Phase', 'Therapy_Area']).size().reset_index(name='count')
    
    source = [node_indices[phase] for phase in links['Phase']]
    target = [node_indices[ta] for ta in links['Therapy_Area']]
    values = links['count'].tolist()
    
    # Node colors
    node_colors = [PHASE_COLORS.get(phase, "#94A3B8") for phase in phases]
    node_colors += [THERAPY_AREA_COLORS.get(ta, "#94A3B8") for ta in therapy_areas]
    
    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="rgba(0,0,0,0.3)", width=0.5),
            label=all_nodes,
            color=node_colors,
        ),
        link=dict(
            source=source,
            target=target,
            value=values,
            color="rgba(100, 100, 100, 0.2)",
        )
    )])
    
    layout = get_chart_layout(theme, height=500)
    fig.update_layout(
        **layout,
        title="Pipeline Flow: Phase to Therapy Area",
    )
    
    return fig


def create_risk_heatmap(df: pd.DataFrame, theme: str = "light") -> go.Figure:
    """Create a risk heatmap visualization."""
    # Pivot data for heatmap
    if 'Product' in df.columns and 'Risk Level' in df.columns:
        products = df['Product'].tolist()
        risk_levels = df['Risk Level'].tolist()
        values = df['2024 Sales ($M)'].tolist() if '2024 Sales ($M)' in df.columns else [1] * len(df)
        
        # Map risk levels to numeric values
        risk_map = {'Critical': 3, 'High': 2, 'Low': 1, 'Realized': 0}
        risk_numeric = [risk_map.get(r, 0) for r in risk_levels]
        
        fig = go.Figure(data=go.Bar(
            x=products,
            y=values,
            marker=dict(
                color=risk_numeric,
                colorscale=[[0, '#6B7280'], [0.33, '#10B981'], [0.66, '#F59E0B'], [1, '#EF4444']],
                showscale=True,
                colorbar=dict(
                    title="Risk Level",
                    tickvals=[0, 1, 2, 3],
                    ticktext=['Realized', 'Low', 'High', 'Critical']
                )
            ),
        ))
        
        layout = get_chart_layout(theme)
        fig.update_layout(
            **layout,
            title="Revenue at Risk by Product",
            xaxis_title="Product",
            yaxis_title="Revenue ($M)",
        )
        
        return fig
    
    return None


def create_forecast_chart(historical: pd.DataFrame, forecast: pd.DataFrame,
                          x: str, y: str, title: str, theme: str = "light") -> go.Figure:
    """Create a forecast chart with confidence intervals."""
    fig = go.Figure()
    
    # Historical data
    fig.add_trace(go.Scatter(
        x=historical[x],
        y=historical[y],
        mode='lines+markers',
        name='Historical',
        line=dict(color="#0460A9" if theme == "light" else "#3B82F6", width=3),
        marker=dict(size=8),
    ))
    
    # Forecast data
    if 'yhat' in forecast.columns:
        fig.add_trace(go.Scatter(
            x=forecast[x],
            y=forecast['yhat'],
            mode='lines+markers',
            name='Forecast',
            line=dict(color="#00A651", width=3, dash='dash'),
            marker=dict(size=8),
        ))
        
        # Confidence interval
        if 'yhat_lower' in forecast.columns and 'yhat_upper' in forecast.columns:
            fig.add_trace(go.Scatter(
                x=list(forecast[x]) + list(forecast[x])[::-1],
                y=list(forecast['yhat_upper']) + list(forecast['yhat_lower'])[::-1],
                fill='toself',
                fillcolor='rgba(0, 166, 81, 0.2)',
                line=dict(color='rgba(0,0,0,0)'),
                name='95% Confidence',
                showlegend=True,
            ))
    
    layout = get_chart_layout(theme, height=450)
    fig.update_layout(
        **layout,
        title=title,
        xaxis_title="Year",
        yaxis_title="Revenue ($M)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    
    return fig


def create_geographic_chart(df: pd.DataFrame, theme: str = "light") -> go.Figure:
    """Create a geographic distribution chart."""
    if 'Region' not in df.columns or 'Sales_USD_m' not in df.columns:
        return None
    
    region_data = df.groupby('Region')['Sales_USD_m'].sum().reset_index()
    
    fig = px.bar(
        region_data,
        x='Region',
        y='Sales_USD_m',
        title='Sales by Region',
        color='Region',
        color_discrete_sequence=CHART_COLORS,
    )
    
    layout = get_chart_layout(theme)
    fig.update_layout(**layout, showlegend=False)
    
    return fig


def create_treemap(df: pd.DataFrame, path: List[str], values: str, 
                   title: str, theme: str = "light") -> go.Figure:
    """Create a treemap for hierarchical data visualization."""
    fig = px.treemap(
        df,
        path=path,
        values=values,
        title=title,
        color_discrete_sequence=CHART_COLORS,
    )
    
    layout = get_chart_layout(theme, height=500)
    fig.update_layout(**layout)
    fig.update_traces(
        textinfo="label+value+percent entry",
        hovertemplate="<b>%{label}</b><br>$%{value:,.0f}M<br>%{percentEntry:.1%}<extra></extra>"
    )
    
    return fig


def create_market_share_chart(df: pd.DataFrame, therapy_area: str, 
                               theme: str = "light") -> go.Figure:
    """Create a market share comparison chart."""
    filtered = df[df['Therapy_Area'] == therapy_area] if 'Therapy_Area' in df.columns else df
    
    # Highlight Novartis
    colors = ['#0460A9' if company == 'Novartis' else '#94A3B8' 
              for company in filtered['Company']]
    
    fig = go.Figure(data=[go.Bar(
        x=filtered['Company'],
        y=filtered['Market_Share'],
        marker_color=colors,
        text=[f"{v:.1f}%" for v in filtered['Market_Share']],
        textposition='outside',
    )])
    
    layout = get_chart_layout(theme)
    fig.update_layout(
        **layout,
        title=f"Market Share - {therapy_area}",
        xaxis_title="Company",
        yaxis_title="Market Share (%)",
        showlegend=False,
    )
    
    return fig


def create_phase_distribution_chart(df: pd.DataFrame, theme: str = "light") -> go.Figure:
    """Create a phase distribution bar chart for pipeline."""
    phase_counts = df.groupby('Phase').size().reset_index(name='Count')
    
    # Order phases
    phase_order = ['Phase I', 'Phase II', 'Phase III', 'Registration', 'Approved']
    phase_counts['Phase'] = pd.Categorical(phase_counts['Phase'], categories=phase_order, ordered=True)
    phase_counts = phase_counts.sort_values('Phase')
    
    colors = [PHASE_COLORS.get(phase, "#94A3B8") for phase in phase_counts['Phase']]
    
    fig = go.Figure(data=[go.Bar(
        x=phase_counts['Phase'],
        y=phase_counts['Count'],
        marker_color=colors,
        text=phase_counts['Count'],
        textposition='outside',
    )])
    
    layout = get_chart_layout(theme)
    fig.update_layout(
        **layout,
        title="Pipeline by Development Phase",
        xaxis_title="Phase",
        yaxis_title="Number of Assets",
        showlegend=False,
    )
    
    return fig


def create_timeline_chart(df: pd.DataFrame, theme: str = "light") -> go.Figure:
    """Create a timeline scatter chart for pipeline submissions."""
    fig = px.scatter(
        df,
        x='Est_Submission',
        y='Therapy_Area',
        color='Phase',
        size=[25] * len(df),
        hover_name='Asset',
        hover_data=['Indication'],
        title='Pipeline Submission Timeline',
        color_discrete_map=PHASE_COLORS,
    )
    
    layout = get_chart_layout(theme, height=400)
    fig.update_layout(
        **layout,
        legend=dict(orientation="h", yanchor="bottom", y=-0.3),
    )
    fig.update_xaxes(dtick=1)
    
    return fig
