"""
Supabase Database Manager for Global Pharma Intelligence Dashboard.
Handles connector to Supabase Cloud PostgreSQL via REST API (Lightweight).
"""

import streamlit as st
import pandas as pd
import requests
import json
from typing import Optional, Dict, List, Any
import datetime

# Singleton instance
_db_manager = None

class DatabaseManager:
    """Manages Supabase connection and operations via REST API."""
    
    def __init__(self):
        """Initialize Supabase client configuration."""
        try:
            self.base_url = st.secrets["supabase"]["ACC_URL"].rstrip("/")
            self.key = st.secrets["supabase"]["ACC_KEY"]
            self.headers = {
                "apikey": self.key,
                "Authorization": f"Bearer {self.key}",
                "Content-Type": "application/json",
                "Prefer": "return=representation" # Return data after insert
            }
            self.is_connected = True
        except Exception as e:
            st.error(f"Failed to configure Supabase: {e}")
            self.is_connected = False

    def _init_database(self):
        """No-op. Tables managed via SQL Editor."""
        pass
    
    def _get_url(self, table: str) -> str:
        return f"{self.base_url}/rest/v1/{table}"

    # User Management
    def create_user(self, username: str, password_hash: str, role: str = 'user') -> bool:
        """Create a new user."""
        if not self.is_connected: return False
        try:
            data = {
                "username": username,
                "password_hash": password_hash,
                "role": role,
                "last_login": None
            }
            resp = requests.post(
                self._get_url("users"), 
                headers=self.headers, 
                json=data
            )
            return resp.status_code in (200, 201)
        except Exception:
            return False
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user by username."""
        if not self.is_connected: return None
        try:
            # ?username=eq.value
            url = f"{self._get_url('users')}?username=eq.{username}&select=*"
            resp = requests.get(url, headers=self.headers)
            data = resp.json()
            if data and len(data) > 0:
                return data[0]
            return None
        except Exception:
            return None
    
    def update_last_login(self, username: str):
        """Update user's last login timestamp."""
        if not self.is_connected: return
        try:
            now = datetime.datetime.now().isoformat()
            url = f"{self._get_url('users')}?username=eq.{username}"
            requests.patch(url, headers=self.headers, json={"last_login": now})
        except Exception:
            pass
    
    def get_all_users(self) -> List[Dict]:
        """Get all users."""
        if not self.is_connected: return []
        try:
            url = f"{self._get_url('users')}?select=id,username,role,created_at,last_login"
            resp = requests.get(url, headers=self.headers)
            return resp.json()
        except Exception:
            return []
    
    # Data Operations
    def import_csv_to_table(self, table_name: str, df: pd.DataFrame) -> int:
        """Import DataFrame to database table (Upsert).
        
        Returns:
            Number of rows imported
        """
        if not self.is_connected: return 0
        try:
            records = df.to_dict('records')
            # Clean records (fix NaNs)
            cleaned_records = []
            for r in records:
                clean_r = {}
                for k, v in r.items():
                    if pd.isna(v):
                        clean_r[k] = None
                    else:
                        clean_r[k] = v
                cleaned_records.append(clean_r)

            # Chunking
            chunk_size = 1000
            total = 0
            
            # Upsert header: Prefer: resolution=merge-duplicates? 
            # Or just insert? upsert in PostgREST requires ON CONFLICT logic.
            # We assume Unique constraints exist (defined in SQL).
            # Header "Prefer: resolution=merge-duplicates" performs upsert.
            
            upsert_headers = self.headers.copy()
            upsert_headers["Prefer"] = "resolution=merge-duplicates"

            for i in range(0, len(cleaned_records), chunk_size):
                chunk = cleaned_records[i:i + chunk_size]
                resp = requests.post(
                    self._get_url(table_name),
                    headers=upsert_headers,
                    json=chunk
                )
                if resp.status_code in (200, 201):
                    total += len(chunk)
                else:
                    print(f"Error inserting chunk: {resp.text}")
                    
            return total
        except Exception as e:
            st.error(f"Import failed for {table_name}: {e}")
            return 0
    
    def get_table_as_dataframe(self, table_name: str) -> pd.DataFrame:
        """Get entire table as DataFrame."""
        if not self.is_connected: return pd.DataFrame()
        try:
            # Default PostgREST limit is often 1000. Need to handle pagination or set high limit?
            # Or just ?select=* - PostgREST respects max-rows config usually.
            # Adding generic high limit just in case.
            # Range header?
            # For this app, let's assume < 10000 rows.
            url = f"{self._get_url(table_name)}?select=*"
            # We can use headers for Range
            # Range: 0-9999
            
            headers = self.headers.copy()
            # headers["Range-Unit"] = "items"
            # headers["Range"] = "0-9999" # Not always supported by simple requests without configuring exact headers
            
            resp = requests.get(url, headers=headers)
            data = resp.json()
            return pd.DataFrame(data)
        except Exception as e:
            # st.error(f"Read table failed: {e}")
            return pd.DataFrame()
    
    def get_table_row_count(self, table_name: str) -> int:
        """Get row count for a table."""
        if not self.is_connected: return 0
        try:
            # Head request with Prefer: count=exact
            url = f"{self._get_url(table_name)}"
            headers = self.headers.copy()
            headers["Prefer"] = "count=exact"
            resp = requests.head(url, headers=headers)
            
            # Content-Range: 0-5/6  -> total is 6
            # Or Access-Control-Expose-Headers: Content-Range
            content_range = resp.headers.get("Content-Range")
            if content_range:
                # Format "0-0/123" or "*/123"
                return int(content_range.split('/')[-1])
            return 0
        except Exception:
            return 0


def get_db() -> DatabaseManager:
    """Get database manager singleton."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager
