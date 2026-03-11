"""
Authentication Service for the Collaboration Orchestration Platform.

This module handles user registration, login, and password management.
Uses simple hashing (hashlib) for prototype purposes.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6
"""

import hashlib
import sqlite3
from typing import Tuple, Optional, Dict, Any
from database.queries import create_user, get_user_by_email


class AuthService:
    """
    Service class for user authentication and registration.
    
    This class provides methods for user registration, login, and password
    management using simple SHA-256 hashing for the prototype.
    """
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a password using SHA-256.
        
        Args:
            password: Plain text password to hash
            
        Returns:
            Hexadecimal string representation of the hashed password
            
        Note:
            This is a simple hashing approach for prototype purposes.
            Production systems should use bcrypt, argon2, or similar
            with salt and multiple iterations.
        """
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """
        Verify a password against its hash.
        
        Args:
            password: Plain text password to verify
            hashed: Hashed password to compare against
            
        Returns:
            True if password matches the hash, False otherwise
        """
        return AuthService.hash_password(password) == hashed
    
    @staticmethod
    def register_user(
        name: str,
        email: str,
        password: str,
        role: str,
        subtype: Optional[str] = None,
        db_path: str = "collaboration_platform.db"
    ) -> Tuple[bool, str]:
        """
        Register a new user account.
        
        Validates input, checks for duplicate email, hashes password,
        and creates user record in the database.
        
        Args:
            name: User's full name (required, non-empty)
            email: User's email address (required, must be unique)
            password: Plain text password (required, min 8 characters)
            role: User role ('Primary', 'Secondary', or 'Tertiary')
            subtype: User subtype ('Volunteer' or 'NGO' for Secondary users)
            db_path: Path to the SQLite database file
            
        Returns:
            Tuple of (success: bool, message: str)
            - success: True if registration succeeded, False otherwise
            - message: Success message or error description
            
        Requirements: 1.1, 1.2, 1.3, 1.4
        """
        # Validate input
        if not name or not name.strip():
            return False, "Name is required"
        
        if not email or not email.strip():
            return False, "Email is required"
        
        if not password or len(password) < 8:
            return False, "Password must be at least 8 characters"
        
        if role not in ["Primary", "Secondary", "Tertiary"]:
            return False, "Role must be Primary, Secondary, or Tertiary"
        
        # Validate subtype for Secondary users
        if role == "Secondary":
            if not subtype or subtype not in ["Volunteer", "NGO"]:
                return False, "Secondary users must have subtype Volunteer or NGO"
        else:
            # Non-Secondary users should not have a subtype
            if subtype is not None:
                return False, f"{role} users cannot have a subtype"
        
        # Check for duplicate email
        existing_user = get_user_by_email(email, db_path)
        if existing_user:
            return False, "Email already exists"
        
        # Hash password
        hashed_password = AuthService.hash_password(password)
        
        # Create user record
        try:
            user_id = create_user(name, email, hashed_password, role, subtype, db_path)
            return True, f"User registered successfully with ID {user_id}"
        except sqlite3.IntegrityError as e:
            # This should be caught by the duplicate check above,
            # but handle it just in case
            return False, f"Registration failed: {str(e)}"
        except Exception as e:
            return False, f"Registration failed: {str(e)}"
    
    @staticmethod
    def login_user(
        email: str,
        password: str,
        db_path: str = "collaboration_platform.db"
    ) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        """
        Authenticate a user with email and password.
        
        Args:
            email: User's email address
            password: Plain text password
            db_path: Path to the SQLite database file
            
        Returns:
            Tuple of (success: bool, user_data: dict | None, message: str)
            - success: True if authentication succeeded, False otherwise
            - user_data: Dictionary containing user information (without password)
                        if authentication succeeded, None otherwise
            - message: Success message or error description
            
        Requirements: 1.5, 1.6
        """
        # Validate input
        if not email or not email.strip():
            return False, None, "Email is required"
        
        if not password:
            return False, None, "Password is required"
        
        # Hash the provided password
        hashed_password = AuthService.hash_password(password)
        
        # Retrieve user by email
        user = get_user_by_email(email, db_path)
        
        if not user:
            return False, None, "Invalid email or password"
        
        # Verify password
        if not AuthService.verify_password(password, user["password"]):
            return False, None, "Invalid email or password"
        
        # Remove password from user data before returning
        user_data = {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
            "subtype": user["subtype"],
            "created_at": user["created_at"]
        }
        
        return True, user_data, "Login successful"
