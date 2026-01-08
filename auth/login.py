"""
Authentication module for Pharma Analytics Dashboard.
Provides login/logout functionality using Streamlit session state.
"""

import streamlit as st
from typing import Optional, Tuple
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth.password_utils import hash_password, verify_password
from database.db_manager import get_db


def init_auth():
    """Initialize authentication session state."""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None


def create_default_users():
    """Create default admin and analyst users if they don't exist."""
    db = get_db()
    
    # Admin user
    if not db.get_user('Adarsh'):
        admin_hash = hash_password('Password@6969')
        db.create_user('Adarsh', admin_hash, 'admin')
    
    # Analyst user
    if not db.get_user('analyst'):
        analyst_hash = hash_password('analyst123')
        db.create_user('analyst', analyst_hash, 'user')


def authenticate(username: str, password: str) -> Tuple[bool, Optional[str]]:
    """Authenticate user credentials.
    
    Args:
        username: Username
        password: Password
        
    Returns:
        Tuple of (success, role or error message)
    """
    db = get_db()
    user = db.get_user(username)
    
    if not user:
        return False, "Invalid username or password"
    
    if verify_password(password, user['password_hash']):
        db.update_last_login(username)
        return True, user['role']
    else:
        return False, "Invalid username or password"


def login(username: str, password: str) -> bool:
    """Login user and set session state.
    
    Returns:
        True if login successful, False otherwise
    """
    success, result = authenticate(username, password)
    
    if success:
        st.session_state.authenticated = True
        st.session_state.username = username
        st.session_state.user_role = result
        return True
    else:
        st.error(result)
        return False


def logout():
    """Logout user and clear session state."""
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.user_role = None


def is_authenticated() -> bool:
    """Check if user is authenticated."""
    return st.session_state.get('authenticated', False)


def is_admin() -> bool:
    """Check if authenticated user is admin."""
    return st.session_state.get('user_role') == 'admin'


def get_current_user() -> Optional[str]:
    """Get current logged in username."""
    return st.session_state.get('username')


def require_auth():
    """Decorator-like function to require authentication.
    Shows login form if not authenticated.
    
    Returns:
        True if authenticated, shows login form and returns False otherwise
    """
    init_auth()
    
    if is_authenticated():
        return True
        
    # Only verify default users once per session
    if 'defaults_checked' not in st.session_state:
        create_default_users()
        st.session_state.defaults_checked = True
    
    # Show login form
    st.markdown("""
    <style>
        .login-container {
            max-width: 400px;
            margin: 100px auto;
            padding: 2rem;
            background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
            border-radius: 16px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.3);
        }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("## 💊 Global Pharma Market Intelligence")
        st.markdown("### Login to Continue")
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if username and password:
                    if login(username, password):
                        st.rerun()
                else:
                    st.error("Please enter both username and password")
        
        st.markdown("---")
        
        if st.button("👀 Continue as Guest", use_container_width=True):
            st.session_state.authenticated = True
            st.session_state.username = "Guest"
            st.session_state.user_role = "guest"
            st.rerun()

        st.caption("Default users: admin or analyst")
    
    return False


def show_user_info():
    """Show current user info in sidebar."""
    if is_authenticated():
        username = get_current_user()
        role = st.session_state.get('user_role', 'user')
        
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"👤 **{username}** ({role.title()})")
        
        if st.sidebar.button("Logout", use_container_width=True):
            logout()
            st.rerun()
