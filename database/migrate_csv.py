"""
Migrate CSV data to SQLite database.
Run this once to initialize the database with existing CSV data.
"""

import pandas as pd
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from database.db_manager import get_db


def migrate_all_csvs():
    """Migrate all CSV files to SQLite database."""
    csv_dir = Path(__file__).parent.parent / "real_data"
    db = get_db()
    
    # Mapping of CSV files to table names
    csv_to_table = {
        'company_financials.csv': 'company_financials',
        'product_sales.csv': 'product_sales',
        'patent_risk.csv': 'patent_risk',
        'competition_landscape.csv': 'competition_landscape',
        'patient_impact.csv': 'patient_impact',
        'risk_scores.csv': 'risk_scores',
    }
    
    results = {}
    
    for csv_file, table_name in csv_to_table.items():
        csv_path = csv_dir / csv_file
        
        if csv_path.exists():
            try:
                df = pd.read_csv(csv_path)
                row_count = db.import_csv_to_table(table_name, df)
                results[csv_file] = f"Success: {row_count} rows"
                print(f"[OK] {csv_file} -> {table_name}: {row_count} rows")
            except Exception as e:
                results[csv_file] = f"Error: {str(e)}"
                print(f"[ERROR] {csv_file}: {str(e)}")
        else:
            results[csv_file] = "File not found"
            print(f"[SKIP] {csv_file}: File not found")
    
    return results


def check_database_status():
    """Check the status of all tables."""
    db = get_db()
    tables = [
        'users', 'company_financials', 'product_sales', 
        'patent_risk', 'competition_landscape', 'patient_impact',
        'risk_scores', 'pipeline_drugs'
    ]
    
    print("\n=== Database Status ===")
    for table in tables:
        try:
            count = db.get_table_row_count(table)
            print(f"{table}: {count} rows")
        except Exception as e:
            print(f"{table}: Error - {str(e)}")


if __name__ == "__main__":
    print("Starting CSV to SQLite migration...")
    print("=" * 50)
    
    migrate_all_csvs()
    check_database_status()
    
    print("\n" + "=" * 50)
    print("Migration complete!")
