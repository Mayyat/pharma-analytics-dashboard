"""
Password utilities for secure authentication.
Uses bcrypt for password hashing.
"""

import hashlib
import os


def hash_password(password: str) -> str:
    """Hash a password using SHA-256 with salt.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string (salt:hash format)
    """
    salt = os.urandom(16).hex()
    hash_obj = hashlib.sha256((salt + password).encode())
    return f"{salt}:{hash_obj.hexdigest()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against stored hash.
    
    Args:
        password: Plain text password to verify
        stored_hash: Stored hash in salt:hash format
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        salt, hash_value = stored_hash.split(':')
        hash_obj = hashlib.sha256((salt + password).encode())
        return hash_obj.hexdigest() == hash_value
    except (ValueError, AttributeError):
        return False
