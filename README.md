# 💊 Global Pharma Market Intelligence Dashboard

A strategic, high-precision competitive intelligence platform designed for pharmaceutical executives. This dashboard aggregates financial, pipeline, and risk data across major global pharma players (Novartis, Pfizer, Merck, Sanofi, Roche, AstraZeneca, GSK) into a single, cohesive view.

---

## 🚀 Key Features

### 🏢 Multi-Company Intelligence
- **Unified Data Model**: Standardized schema for Financials, Products, and Pipelines across 7+ major companies.
- **Dynamic Filtering**: Global filters for Company, Year, and Therapy Area instantly update all analysis modules.

### 📊 Strategic Modules (Pages)
1.  **💰 Financial Analysis**: Revenue trends, R&D efficiency, and regional revenue composition. includes a dynamic "Key Insights" engine.
2.  **💊 Product Portfolio**: Concentration risk analysis (Top N vs. Rest), revenue share, and product lifecycle tracking.
3.  **🔬 Pipeline Innovation**: Deep dive into R&D assets by Phase (I-III), Therapy Area diversity, and "Portfolio Heatmaps".
4.  **🏆 Competitive Intel**: Market saturation analysis using "Intensity Scores" and overcrowding metrics per therapy area.
5.  **⚠️ Risk Analytics**: Patent expiry timelines (Loss of Exclusivity) and revenue-at-risk quantification ($B impact).
6.  **📈 Scenario Analysis**: "What-If" forecasting tools to modeling pricing pressure, generic entry, and market growth scenarios.

### 🎨 Visual & UX Excellence
- **Strict "Executive" Theme**: Enforced pure white background and high-contrast black text for maximum readability in boardrooms.
- **Accessibility**: No low-contrast grey text; standardized font sizes (Titles 22px, Axes 14px).
- **Interactive Charts**: Fully interactive Plotly visualizations with drill-down capabilities.

### 🔒 Enterprise-Grade Foundation
- **Authentication**: Secure login system with role-based access control (Admin/User).
- **Database**: Cloud-hosted **Supabase (PostgreSQL)** for real-time data persistence.
- **Real-Data Integration**: Ingestion engine for CSV/Excel data from the `real_data/` repository.

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- pip
- Supabase Account (Free Tier)

### Quick Start

1.  **Clone the repository**
    ```bash
    git clone <repository_url>
    cd NovartisProject
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setup Secrets**
    Create `.streamlit/secrets.toml` with your Supabase credentials:
    ```toml
    [supabase]
    ACC_URL = "your_project_url"
    ACC_KEY = "your_anon_key"
    ```

4.  **Run the Application**
    ```bash
    streamlit run app.py
    ```

5.  **Access the Dashboard**
    Open your browser to `http://localhost:8501`.

---

## 📂 Project Structure

```
├── app.py                  # Main Entry Point & Executive Dashboard
├── config.py               # Global Configuration (Colors, Settings)
├── requirements.txt        # Python Dependencies
├── pages/                  # Strategic Modules
│   ├── 01_💰_Financial_Analysis.py
│   ├── 02_💊_Product_Portfolio.py
│   ├── 03_🔬_Pipeline_Innovation.py
│   ├── 04_🏆_Competitive_Intel.py
│   ├── 05_⚠️_Risk_Analytics.py
│   ├── 06_📈_Forecasting.py
│   └── 07_⚙️_Admin.py
├── utils/                  # Shared Utilities
│   ├── charts.py           # Standardized Plotly Chart Builders
│   ├── theme.py            # Strict Visual Theme Enforcement
│   ├── real_data_loader.py # Data Ingestion Logic
│   └── ...
├── real_data/              # Source Data (CSVs)
└── database/
    ├── supabase_schema.sql # SQL Init Script
    ├── seed_supabase.py    # Data Uploader Script
    └── db_manager.py       # Supabase REST Connector
```

---

## 🛡️ License & Disclaimer

**Confidential - Internal Use Only**
This dashboard is a prototype for strategic analysis. While it is capable of processing real-world data, the default dataset may contain simulated figures for demonstration purposes.

---

*Powered by Streamlit & Plotly*
