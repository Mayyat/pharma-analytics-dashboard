"""
Premium Theme Styling for Novartis Pharma Dashboard
Strict High Contrast Mode (Visual Correction)
MANDATORY: PURE WHITE (#FFFFFF) Background, PURE BLACK (#000000) Text
"""

import streamlit as st
from config import CHART_COLORS

# Strict High Contrast Theme
STRICT_THEME = """
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    /* Root Variables - Forced High Contrast */
    :root {
        --primary: #0460A9;
        --secondary: #00A3E0;
        --background: #FFFFFF;
        --surface: #FFFFFF;
        --text-primary: #000000;
        --text-secondary: #000000;
        --border: #E5E5E5;
    }
    
    /* Global Styles - Force White Background */
    .stApp {
        background: #FFFFFF !important;
        color: #000000 !important;
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }
    
    /* HEADERS - Strict Black */
    h1, h2, h3, h4, h5, h6 {
        color: #000000 !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
    }
    
    h1 {
        font-size: 2.2rem !important;
        margin-bottom: 1.5rem !important;
    }
    
    h2, h3 {
        font-size: 1.5rem !important;
    }
    
    /* TEXT - Strict Black */
    p, span, label, div, .stMarkdown, .stMarkdown * {
        color: #000000 !important;
    }
    
    .stCaption {
        color: #333333 !important;
        font-size: 0.9rem !important;
    }
    
    /* METRIC CARDS - White with Border */
    [data-testid="stMetric"] {
        background: #FFFFFF !important;
        border: 1px solid #E5E5E5 !important;
        box-shadow: none !important;
        border-radius: 8px !important;
        padding: 10px !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #000000 !important;
        font-size: 14px !important;
        font-weight: 600 !important;
    }
    
    [data-testid="stMetricValue"] {
        color: #000000 !important;
        font-size: 24px !important;
    }
    
    /* SIDEBAR - White with border */
    [data-testid="stSidebar"] {
        background: #FFFFFF !important;
        border-right: 1px solid #E5E5E5 !important;
    }
    
    [data-testid="stSidebar"] * {
        color: #000000 !important;
    }
    
    /* DATAFRAMES - Clean White */
    .stDataFrame {
        border: 1px solid #E5E5E5 !important;
    }
    
    /* BUTTONS */
    .stButton > button {
        background: #0460A9 !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
    }
    
    /* TABS */
    .stTabs [data-baseweb="tab-list"] {
        background: #FFFFFF !important;
        border-bottom: 1px solid #E5E5E5 !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: #0460A9 !important;
        color: #FFFFFF !important;
    }
    
    /* EXCEL/PDF EXPORT BUTTONS */
    div[data-testid="stDownloadButton"] > button {
        border: 1px solid #0460A9 !important;
        background: #FFFFFF !important;
        color: #0460A9 !important;
    }
    div[data-testid="stDownloadButton"] > button:hover {
        background: #F0F4F8 !important;
    }
</style>
"""

LIGHT_THEME = STRICT_THEME
DARK_THEME = STRICT_THEME


def apply_theme(theme: str = "light"):
    """
    Apply the strict theme to the Streamlit app.
    Ignores strict theme selection to enforce visual requirements.
    """
    st.markdown(STRICT_THEME, unsafe_allow_html=True)


def create_theme_toggle():
    """
    Layout placeholder for theme toggle (Disabled).
    Returns 'light' to ensure compatibility.
    """
    if "theme" not in st.session_state:
        st.session_state.theme = "light"
    return "light"


def get_plotly_template(theme: str = "light"):
    """
    Get strict accessible Plotly template.
    CRITICAL: Ignores 'theme' argument. Returns only White/Black template.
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
        "margin": {"l": 60, "r": 40, "t": 80, "b": 60},
        "xaxis": {
            "automargin": True,
            "tickfont": {"size": 14, "color": "#000000"},
            "title": {"font": {"size": 14, "color": "#000000"}},
            "gridcolor": "#E5E5E5",
            "zerolinecolor": "#000000",
        },
        "yaxis": {
            "automargin": True,
            "tickfont": {"size": 14, "color": "#000000"},
            "title": {"font": {"size": 14, "color": "#000000"}},
            "gridcolor": "#E5E5E5",
        }
    }


def render_sidebar_logo():
    """Render the Novartis logo in the sidebar."""
    st.sidebar.markdown("""
        <div style="text-align: center; padding: 1.5rem 0; margin-bottom: 1rem;">
            <div style="font-size: 1.2rem; font-weight: 700; color: #000000; line-height: 1.4;">
                💊 Global Pharma<br>Market Intelligence<br>Dashboard
            </div>
        </div>
    """, unsafe_allow_html=True)


def create_metric_card(title: str, value: str, delta: str = None, delta_color: str = "normal"):
    """Create a custom metric card with enhanced styling (Strict White)."""
    delta_html = ""
    if delta:
        color = "#10B981" if delta_color == "normal" else "#EF4444" if delta_color == "inverse" else "#94A3B8"
        arrow = "↑" if delta_color == "normal" else "↓" if delta_color == "inverse" else ""
        delta_html = f'<div style="color: {color}; font-size: 14px; font-weight: 500;">{arrow} {delta}</div>'
    
    st.markdown(f"""
        <div style="
            background: #FFFFFF;
            border: 1px solid #E5E5E5;
            border-radius: 8px;
            padding: 1.5rem;
            margin-bottom: 1rem;
        ">
            <div style="color: #666666; font-size: 14px; text-transform: uppercase; font-weight: 600; margin-bottom: 0.5rem;">
                {title}
            </div>
            <div style="font-size: 24px; font-weight: 700; color: #000000;">
                {value}
            </div>
            {delta_html}
        </div>
    """, unsafe_allow_html=True)
