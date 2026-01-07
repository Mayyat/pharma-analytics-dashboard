# Novartis Pharma Dashboard Configuration

# Novartis Official Brand Colors
NOVARTIS_COLORS = {
    "primary": "#0460A9",       # Novartis Blue
    "secondary": "#00A3E0",     # Novartis Cyan
    "accent": "#E40046",        # Novartis Red/Magenta
    "success": "#00A651",       # Green
    "warning": "#F7941D",       # Orange
    "danger": "#E40046",        # Red
    "info": "#00A3E0",          # Cyan
}

# Extended Color Palette for Charts
CHART_COLORS = [
    "#0460A9",  # Primary Blue
    "#00A3E0",  # Cyan
    "#E40046",  # Magenta
    "#00A651",  # Green
    "#F7941D",  # Orange
    "#7B68EE",  # Purple
    "#20B2AA",  # Teal
    "#FF6B6B",  # Coral
    "#4ECDC4",  # Turquoise
    "#95E1D3",  # Mint
]

# Therapy Area Colors
THERAPY_AREA_COLORS = {
    "Cardiovascular": "#E40046",
    "Immunology": "#00A3E0",
    "Oncology": "#0460A9",
    "Neuroscience": "#7B68EE",
    "Ophthalmology": "#00A651",
    "Cardio-Renal": "#F7941D",
    "Hematology": "#FF6B6B",
    "Dermatology": "#4ECDC4",
}

# Phase Colors for Pipeline
PHASE_COLORS = {
    "Phase I": "#94A3B8",
    "Phase II": "#60A5FA",
    "Phase III": "#34D399",
    "Registration": "#FBBF24",
    "Approved": "#10B981",
}

# Risk Level Colors
RISK_COLORS = {
    "Critical": "#EF4444",
    "High": "#F59E0B",
    "Medium": "#FBBF24",
    "Low": "#10B981",
    "Realized": "#6B7280",
}

# App Configuration
APP_CONFIG = {
    "title": "Global Pharma Market Intelligence Dashboard",
    "icon": "💊",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}

# Default Filters
DEFAULT_FILTERS = {
    "years": [2023, 2024],
    "regions": ["US", "Europe", "International"],
    "therapy_areas": list(THERAPY_AREA_COLORS.keys()),
}

# Chart Configuration
CHART_CONFIG = {
    "height": 400,
    "margin": {"l": 40, "r": 40, "t": 60, "b": 40},
    "font_family": "'Inter', 'Segoe UI', sans-serif",
    "template": "plotly_white",
}

# Forecast Configuration
FORECAST_CONFIG = {
    "horizon_years": 3,
    "confidence_interval": 0.95,
    "seasonality_mode": "multiplicative",
}
