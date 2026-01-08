import streamlit as st
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import get_db
from utils.real_data_loader import load_all_real_data

def seed_data():
    print("Initializing Supabase connection...")
    db = get_db()
    
    if not db.is_connected:
        print("ERROR: Could not connect to Supabase. Check .streamlit/secrets.toml")
        return

    print("Loading local data from CSVs...")
    all_data = load_all_real_data()
    
    # Map CSV data keys to Table names
    mapping = {
        'company_financials': 'company_financials',
        'product_sales': 'product_sales',
        'patent_risk': 'patent_risk',
        'competition_landscape': 'competition_landscape',
        'patient_impact': 'patient_impact',
        'risk_scores': 'risk_scores',
        'pipeline_drugs': 'pipeline_drugs'
    }
    
    for data_key, table_name in mapping.items():
        df = all_data.get(data_key)
        if df is not None and not df.empty:
            print(f"Uploading {len(df)} rows to '{table_name}'...")
            count = db.import_csv_to_table(table_name, df)
            print(f"  -> Success: {count} rows")
        else:
            print(f"  -> Skipping '{table_name}' (No data)")
            
    print("\n-------------------------------------------")
    print("[OK] Seed Complete!")
    print("If you saw success messages, your cloud database is populated.")

if __name__ == "__main__":
    seed_data()
