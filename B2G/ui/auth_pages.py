"""
Authentication UI Pages for the Collaboration Orchestration Platform.

This module provides UI components for user authentication:
- Login interface with email/password form
- Registration interface with role selection and conditional subtype field
- Session state management for authentication tracking

Requirements: 1.1, 1.2, 1.5, 1.6
"""

import streamlit as st
from services.auth_service import AuthService


def render_login(db_path: str = "collaboration_platform.db"):
    """
    Render the login interface with email/password form.
    
    Uses Streamlit session state to track authentication status.
    On successful login, stores user data in session state and triggers rerun.
    
    Args:
        db_path: Path to the SQLite database
        
    Requirements: 1.5, 1.6
    """
    st.title("Login")
    st.write("Sign in to access the Collaboration Orchestration Platform")
    
    # Login form
    with st.form("login_form"):
        email = st.text_input(
            "Email",
            placeholder="your.email@example.com"
        )
        
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password"
        )
        
        submit_button = st.form_submit_button("Login", type="primary")
        
        if submit_button:
            # Validate inputs
            if not email or not email.strip():
                st.error("Email is required")
            elif not password:
                st.error("Password is required")
            else:
                # Attempt login
                success, user_data, message = AuthService.login_user(
                    email=email.strip(),
                    password=password,
                    db_path=db_path
                )
                
                if success:
                    # Store user data in session state
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = user_data
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
    
    st.divider()
    st.write("Don't have an account?")
    if st.button("Go to Registration"):
        st.session_state["auth_page"] = "register"
        st.rerun()


def render_register(db_path: str = "collaboration_platform.db"):
    """
    Render the registration interface with role selection and conditional subtype field.
    
    Collects user information including name, email, password, role, and subtype
    (for Secondary users). Uses Streamlit session state for form management.
    
    Args:
        db_path: Path to the SQLite database
        
    Requirements: 1.1, 1.2
    """
    st.title("Register")
    st.write("Create a new account to join the platform")
    
    # Registration form
    with st.form("register_form"):
        name = st.text_input(
            "Full Name",
            placeholder="Enter your full name"
        )
        
        email = st.text_input(
            "Email",
            placeholder="your.email@example.com"
        )
        
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Minimum 8 characters",
            help="Password must be at least 8 characters long"
        )
        
        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Re-enter your password"
        )
        
        st.divider()
        
        # Role selection
        role = st.selectbox(
            "Select Your Role",
            options=["", "Primary", "Secondary", "Tertiary"],
            format_func=lambda x: "-- Select a role --" if x == "" else x,
            help="Primary: Report problems | Secondary: Volunteer/NGO | Tertiary: CSR/Company"
        )
        
        # Show role descriptions
        if role == "Primary":
            st.info("📝 Primary Users report community problems and track their resolution")
        elif role == "Secondary":
            st.info("🤝 Secondary Users participate in problem resolution as Volunteers or NGOs")
        elif role == "Tertiary":
            st.info("💼 Tertiary Users provide funding through CSR initiatives")
        
        # Conditional subtype field for Secondary users
        subtype = None
        if role == "Secondary":
            subtype = st.radio(
                "Select Subtype",
                options=["Volunteer", "NGO"],
                horizontal=True,
                help="Volunteers participate individually, NGOs can create funding proposals"
            )
        
        submit_button = st.form_submit_button("Register", type="primary")
        
        if submit_button:
            # Validate inputs
            if not name or not name.strip():
                st.error("Name is required")
            elif not email or not email.strip():
                st.error("Email is required")
            elif not password:
                st.error("Password is required")
            elif len(password) < 8:
                st.error("Password must be at least 8 characters long")
            elif password != confirm_password:
                st.error("Passwords do not match")
            elif not role or role == "":
                st.error("Please select a role")
            elif role == "Secondary" and not subtype:
                st.error("Please select a subtype for Secondary users")
            else:
                # Attempt registration
                success, message = AuthService.register_user(
                    name=name.strip(),
                    email=email.strip(),
                    password=password,
                    role=role,
                    subtype=subtype,
                    db_path=db_path
                )
                
                if success:
                    st.success(message)
                    st.success("You can now login with your credentials")
                    st.balloons()
                    # Set flag to show login button outside form
                    st.session_state["registration_success"] = True
                else:
                    st.error(message)
    
    # Show "Go to Login" button outside the form if registration was successful
    if st.session_state.get("registration_success", False):
        if st.button("Go to Login"):
            st.session_state["auth_page"] = "login"
            st.session_state["registration_success"] = False
            st.rerun()
    
    st.divider()
    st.write("Already have an account?")
    if st.button("Go to Login"):
        st.session_state["auth_page"] = "login"
        st.rerun()
