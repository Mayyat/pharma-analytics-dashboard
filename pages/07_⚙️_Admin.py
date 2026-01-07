"""
Admin Page - Data Management
Admin-only page for managing data uploads, user management, and system settings.
"""

import streamlit as st
import pandas as pd
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.theme import apply_theme, create_theme_toggle, render_sidebar_logo, get_plotly_template
from auth.login import require_auth, is_admin, show_user_info, get_current_user
from database.db_manager import get_db
from utils.data_validator import validate_csv, get_csv_stats, SCHEMAS

# Page config
st.set_page_config(
    page_title="Admin | Market Intelligence",
    page_icon="⚙️",
    layout="wide",
)

# Theme
theme = create_theme_toggle()
apply_theme(theme)

render_sidebar_logo()
show_user_info()

# Require authentication
if not require_auth():
    st.stop()

# Check admin access
if not is_admin():
    st.error("⛔ Access Denied. Admin privileges required.")
    st.stop()

st.title("⚙️ Admin Dashboard")
st.markdown("### Data Management & System Settings")

st.markdown("---")

# Tabs for different admin functions
tab1, tab2, tab3, tab4 = st.tabs(["📤 Data Upload", "👥 User Management", "📊 Database Status", "🔄 Backup/Restore"])

# =============================================================================
# TAB 1: DATA UPLOAD
# =============================================================================
with tab1:
    st.subheader("Upload Data Files")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Select data type
        data_type = st.selectbox(
            "Select Data Type",
            options=list(SCHEMAS.keys()),
            format_func=lambda x: x.replace('_', ' ').title()
        )
        
        # Show expected schema
        with st.expander("📋 Expected Schema"):
            schema = SCHEMAS[data_type]
            st.markdown("**Required columns:**")
            st.code(", ".join(schema['required_columns']))
            st.markdown("**Optional columns:**")
            st.code(", ".join(schema['optional_columns']))
        
        # File upload
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=['csv'],
            help="Upload a CSV file matching the selected data type schema"
        )
        
        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                
                # Validate
                is_valid, errors = validate_csv(df, data_type)
                
                if is_valid:
                    st.success("✅ Validation passed!")
                    
                    # Preview
                    st.markdown("**Preview (first 5 rows):**")
                    st.dataframe(df.head(), use_container_width=True)
                    
                    # Stats
                    stats = get_csv_stats(df)
                    st.markdown(f"**Total rows:** {stats['rows']} | **Columns:** {stats['columns']}")
                    
                    # Import button
                    if st.button("📥 Import to Database", type="primary"):
                        try:
                            db = get_db()
                            row_count = db.import_csv_to_table(data_type, df)
                            st.success(f"✅ Successfully imported {row_count} rows to {data_type}!")
                            st.balloons()
                        except Exception as e:
                            st.error(f"❌ Import failed: {str(e)}")
                else:
                    st.error("❌ Validation failed:")
                    for error in errors:
                        st.warning(f"• {error}")
                        
            except Exception as e:
                st.error(f"❌ Error reading file: {str(e)}")
    
    with col2:
        st.markdown("### Quick Actions")
        
        st.markdown("""
        **Tips:**
        - Always backup before importing
        - Check schema requirements
        - Preview data before import
        """)
        
        if st.button("📥 Download Template", use_container_width=True):
            schema = SCHEMAS[data_type]
            all_cols = schema['required_columns'] + schema['optional_columns']
            template_df = pd.DataFrame(columns=all_cols)
            
            csv = template_df.to_csv(index=False)
            st.download_button(
                label="💾 Save Template CSV",
                data=csv,
                file_name=f"{data_type}_template.csv",
                mime="text/csv",
                use_container_width=True
            )

# =============================================================================
# TAB 2: USER MANAGEMENT
# =============================================================================
with tab2:
    st.subheader("User Management")
    
    db = get_db()
    users = db.get_all_users()
    
    # Display users
    if users:
        users_df = pd.DataFrame(users)
        users_df = users_df[['username', 'role', 'created_at', 'last_login']]
        st.dataframe(users_df, use_container_width=True, hide_index=True)
    else:
        st.info("No users found.")
    
    st.markdown("---")
    
    # Add new user
    st.markdown("### Add New User")
    
    with st.form("add_user_form"):
        new_username = st.text_input("Username")
        new_password = st.text_input("Password", type="password")
        new_role = st.selectbox("Role", ["user", "admin"])
        
        if st.form_submit_button("Add User"):
            if new_username and new_password:
                from auth.password_utils import hash_password
                password_hash = hash_password(new_password)
                
                if db.create_user(new_username, password_hash, new_role):
                    st.success(f"✅ User '{new_username}' created successfully!")
                    st.rerun()
                else:
                    st.error("❌ Username already exists.")
            else:
                st.error("Please fill in all fields.")

# =============================================================================
# TAB 3: DATABASE STATUS
# =============================================================================
with tab3:
    st.subheader("Database Status")
    
    db = get_db()
    
    tables = [
        'users', 'company_financials', 'product_sales', 
        'patent_risk', 'competition_landscape', 'patient_impact',
        'risk_scores', 'pipeline_drugs'
    ]
    
    status_data = []
    for table in tables:
        try:
            count = db.get_table_row_count(table)
            status_data.append({
                'Table': table.replace('_', ' ').title(),
                'Rows': count,
                'Status': '✅ OK' if count > 0 else '⚠️ Empty'
            })
        except Exception as e:
            status_data.append({
                'Table': table.replace('_', ' ').title(),
                'Rows': 0,
                'Status': f'❌ Error'
            })
    
    status_df = pd.DataFrame(status_data)
    st.dataframe(status_df, use_container_width=True, hide_index=True)
    
    # Database file info
    # Database info
    st.markdown("---")
    if getattr(db, 'is_connected', False):
         # Mask URL for security
        masked_url = db.base_url.split('.')[0] + "..." if hasattr(db, 'base_url') else "Supabase"
        st.success(f"✅ Connected to Cloud Database ({masked_url})")
    else:
        st.error("❌ Cloud Connection Failed")

# =============================================================================
# TAB 4: BACKUP/RESTORE
# =============================================================================
with tab4:
    st.subheader("Backup & Restore")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📤 Export Data")
        
        export_type = st.selectbox(
            "Select table to export",
            options=['company_financials', 'product_sales', 'patent_risk', 
                    'competition_landscape', 'patient_impact', 'risk_scores', 'pipeline_drugs']
        )
        
        if st.button("Export to CSV"):
            try:
                db = get_db()
                df = db.get_table_as_dataframe(export_type)
                
                csv = df.to_csv(index=False)
                st.download_button(
                    label="💾 Download CSV",
                    data=csv,
                    file_name=f"{export_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            except Exception as e:
                st.error(f"Export failed: {str(e)}")
    
    with col2:
        st.markdown("### 📊 Quick Stats")
        
        db = get_db()
        
        try:
            companies = db.get_table_as_dataframe('company_financials')['company'].nunique()
            products = db.get_table_row_count('product_sales')
            pipeline = db.get_table_row_count('pipeline_drugs')
            
            st.metric("Companies", companies)
            st.metric("Products", products)
            st.metric("Pipeline Drugs", pipeline)
        except:
            st.info("Database not fully populated yet.")
