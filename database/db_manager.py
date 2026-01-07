"""
SQLite Database Manager for Pharma Analytics Dashboard.
Handles all database operations including user management and data storage.
"""

import sqlite3
import os
from pathlib import Path
from typing import Optional, Dict, List, Any
import pandas as pd


class DatabaseManager:
    """Manages SQLite database connections and operations."""
    
    def __init__(self, db_path: str = None):
        """Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file. Defaults to database/pharma_data.db
        """
        if db_path is None:
            db_path = Path(__file__).parent / "pharma_data.db"
        self.db_path = str(db_path)
        self._init_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """Initialize database tables if they don't exist."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        # Company financials
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS company_financials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                fiscal_year INTEGER NOT NULL,
                total_revenue_usd_b REAL,
                yoy_growth_pct REAL,
                operating_income_usd_b REAL,
                net_income_usd_b REAL,
                rd_spend_usd_b REAL,
                rd_pct_of_revenue REAL,
                us_revenue_pct REAL,
                europe_revenue_pct REAL,
                row_revenue_pct REAL,
                validation_flag BOOLEAN,
                UNIQUE(company, fiscal_year)
            )
        ''')
        
        # Product sales
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS product_sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                us_brand_name TEXT,
                company TEXT NOT NULL,
                product_type TEXT,
                therapy_area TEXT,
                indication TEXT,
                fy2022_sales_usd_m REAL,
                fy2023_sales_usd_m REAL,
                fy2024_sales_usd_m REAL,
                pct_of_company_revenue REAL,
                patent_expiry_year INTEGER,
                biosimilar_generic_risk TEXT,
                key_competitors TEXT,
                data_confidence TEXT,
                UNIQUE(product_name, company)
            )
        ''')
        
        # Patent risk
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patent_risk (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                company TEXT NOT NULL,
                patent_region TEXT,
                patent_expiry_year INTEGER,
                years_to_expiry INTEGER,
                fy2024_revenue_usd_m REAL,
                revenue_at_risk_usd_m REAL,
                biosimilar_approved BOOLEAN,
                generic_competition BOOLEAN,
                UNIQUE(product_name, company)
            )
        ''')
        
        # Competition landscape
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS competition_landscape (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                therapy_area TEXT UNIQUE NOT NULL,
                num_drugs INTEGER,
                num_companies INTEGER,
                major_companies TEXT,
                market_saturation TEXT,
                competition_definition TEXT,
                data_basis TEXT,
                competition_intensity_score REAL
            )
        ''')
        
        # Patient impact
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patient_impact (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                therapy_area TEXT UNIQUE NOT NULL,
                disease_type TEXT,
                disease_severity TEXT,
                global_patient_pop_millions REAL,
                population_basis TEXT,
                treatment_type TEXT,
                total_revenue_usd_b REAL,
                revenue_per_million_patients REAL
            )
        ''')
        
        # Risk scores
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS risk_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT UNIQUE NOT NULL,
                revenue_concentration_ratio REAL,
                competition_intensity_avg REAL,
                patent_risk_score REAL,
                composite_risk_score REAL
            )
        ''')
        
        # Pipeline drugs (NEW)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pipeline_drugs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                drug_name TEXT NOT NULL,
                company TEXT NOT NULL,
                phase TEXT NOT NULL,
                therapy_area TEXT,
                indication TEXT,
                target_approval_year INTEGER,
                probability_of_success REAL,
                peak_sales_estimate_usd_b REAL,
                UNIQUE(drug_name, company)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # User Management
    def create_user(self, username: str, password_hash: str, role: str = 'user') -> bool:
        """Create a new user."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                (username, password_hash, role)
            )
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user by username."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def update_last_login(self, username: str):
        """Update user's last login timestamp."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE username = ?',
            (username,)
        )
        conn.commit()
        conn.close()
    
    def get_all_users(self) -> List[Dict]:
        """Get all users."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, role, created_at, last_login FROM users')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    # Data Operations
    def import_csv_to_table(self, table_name: str, df: pd.DataFrame) -> int:
        """Import DataFrame to database table, replacing existing data.
        
        Returns:
            Number of rows imported
        """
        conn = self._get_connection()
        
        # Clear existing data
        cursor = conn.cursor()
        cursor.execute(f'DELETE FROM {table_name}')
        
        # Import new data
        df.to_sql(table_name, conn, if_exists='append', index=False)
        
        conn.commit()
        row_count = len(df)
        conn.close()
        return row_count
    
    def get_table_as_dataframe(self, table_name: str) -> pd.DataFrame:
        """Get entire table as DataFrame."""
        conn = self._get_connection()
        df = pd.read_sql_query(f'SELECT * FROM {table_name}', conn)
        conn.close()
        return df
    
    def get_table_row_count(self, table_name: str) -> int:
        """Get row count for a table."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
        count = cursor.fetchone()[0]
        conn.close()
        return count


# Singleton instance
_db_manager = None

def get_db() -> DatabaseManager:
    """Get database manager singleton."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager
