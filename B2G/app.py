"""
Collaboration Orchestration Platform - Main Application

This is the main entry point for the Streamlit application.
It handles:
- Page configuration and session state initialization
- Authentication checks and redirect logic
- Role-based sidebar navigation
- Routing to appropriate UI pages

Requirements: 10.2, 10.3, 10.4, 11.5

To run: streamlit run app.py
"""

import streamlit as st
from ui.auth_pages import render_login, render_register
from ui.primary_pages import render_submit_problem, render_my_reports, render_problem_details
from ui.secondary_pages import render_collaboration_dashboard, render_volunteer_panel, render_ngo_panel
from ui.tertiary_pages import render_csr_funding_panel


# Page configuration
st.set_page_config(
    page_title="Collaboration Orchestration Platform",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded"
)


def initialize_session_state():
    """
    Initialize session state variables if they don't exist.
    
    Session state variables:
    - authenticated: Boolean indicating if user is logged in
    - user: Dictionary containing user data (id, name, email, role, subtype)
    - current_page: String indicating current page selection
    - auth_page: String for auth page selection (login/register)
    - selected_problem_id: Integer for problem detail view
    
    Requirements: 10.4, 11.5
    """
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    
    if "user" not in st.session_state:
        st.session_state["user"] = None
    
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Login"
    
    if "auth_page" not in st.session_state:
        st.session_state["auth_page"] = "login"
    
    if "selected_problem_id" not in st.session_state:
        st.session_state["selected_problem_id"] = None


def check_authentication():
    """
    Check if user is authenticated and redirect to login if not.
    
    Returns:
        bool: True if authenticated, False otherwise
        
    Requirements: 10.4
    """
    return st.session_state.get("authenticated", False)


def render_sidebar_navigation():
    """
    Render role-based sidebar navigation menu.
    
    Shows different menu options based on user role:
    - Primary: Submit Problem, My Reports
    - Secondary (Volunteer): Collaboration Dashboard, Volunteer Panel
    - Secondary (NGO): Collaboration Dashboard, Volunteer Panel, NGO Panel
    - Tertiary: CSR Funding Panel
    
    Requirements: 10.2, 10.3
    """
    with st.sidebar:
        st.title("🤝 Collaboration Platform")
        
        if check_authentication():
            user = st.session_state["user"]
            st.write(f"Welcome, **{user['name']}**!")
            st.caption(f"Role: {user['role']}" + (f" ({user['subtype']})" if user.get('subtype') else ""))
            st.divider()
            
            # Role-based navigation
            role = user['role']
            subtype = user.get('subtype')
            
            st.subheader("Navigation")
            
            # Primary User pages
            if role == "Primary":
                if st.button("📝 Submit Problem", use_container_width=True):
                    st.session_state["current_page"] = "Submit Problem"
                    st.session_state["selected_problem_id"] = None
                    st.rerun()
                
                if st.button("📊 My Reports", use_container_width=True):
                    st.session_state["current_page"] = "My Reports"
                    st.session_state["selected_problem_id"] = None
                    st.rerun()
            
            # Secondary User pages
            elif role == "Secondary":
                if st.button("🌐 Collaboration Dashboard", use_container_width=True):
                    st.session_state["current_page"] = "Collaboration Dashboard"
                    st.session_state["selected_problem_id"] = None
                    st.rerun()
                
                if st.button("🤝 Volunteer Panel", use_container_width=True):
                    st.session_state["current_page"] = "Volunteer Panel"
                    st.session_state["selected_problem_id"] = None
                    st.rerun()
                
                # NGO-specific page
                if subtype == "NGO":
                    if st.button("🏢 NGO Panel", use_container_width=True):
                        st.session_state["current_page"] = "NGO Panel"
                        st.session_state["selected_problem_id"] = None
                        st.rerun()
            
            # Tertiary User pages
            elif role == "Tertiary":
                if st.button("💼 CSR Funding Panel", use_container_width=True):
                    st.session_state["current_page"] = "CSR Funding Panel"
                    st.session_state["selected_problem_id"] = None
                    st.rerun()
            
            st.divider()
            
            # Logout button
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state["authenticated"] = False
                st.session_state["user"] = None
                st.session_state["current_page"] = "Login"
                st.session_state["selected_problem_id"] = None
                st.rerun()
        
        else:
            st.write("Please login to access the platform")
            st.divider()
            
            if st.button("🔑 Login", use_container_width=True):
                st.session_state["auth_page"] = "login"
                st.rerun()
            
            if st.button("📝 Register", use_container_width=True):
                st.session_state["auth_page"] = "register"
                st.rerun()


def render_main_content():
    """
    Render the main content area based on current page selection.
    
    Routes to appropriate render functions based on:
    - Authentication status
    - User role
    - Current page selection
    - Selected problem ID (for detail views)
    
    Requirements: 10.3, 10.4
    """
    db_path = "collaboration_platform.db"
    
    # Authentication pages
    if not check_authentication():
        if st.session_state["auth_page"] == "login":
            render_login(db_path=db_path)
        else:
            render_register(db_path=db_path)
        return
    
    # Get user data
    user = st.session_state["user"]
    user_id = user['id']
    role = user['role']
    subtype = user.get('subtype')
    current_page = st.session_state["current_page"]
    
    # Handle problem detail view
    if st.session_state.get("selected_problem_id"):
        render_problem_details(
            problem_id=st.session_state["selected_problem_id"],
            db_path=db_path
        )
        return
    
    # Primary User pages
    if role == "Primary":
        if current_page == "Submit Problem":
            render_submit_problem(user_id=user_id, db_path=db_path)
        elif current_page == "My Reports":
            render_my_reports(user_id=user_id, db_path=db_path)
        else:
            # Default page for Primary users
            st.session_state["current_page"] = "Submit Problem"
            render_submit_problem(user_id=user_id, db_path=db_path)
    
    # Secondary User pages
    elif role == "Secondary":
        if current_page == "Collaboration Dashboard":
            render_collaboration_dashboard(db_path=db_path)
        elif current_page == "Volunteer Panel":
            render_volunteer_panel(user_id=user_id, db_path=db_path)
        elif current_page == "NGO Panel" and subtype == "NGO":
            render_ngo_panel(user_id=user_id, db_path=db_path)
        else:
            # Default page for Secondary users
            st.session_state["current_page"] = "Collaboration Dashboard"
            render_collaboration_dashboard(db_path=db_path)
    
    # Tertiary User pages
    elif role == "Tertiary":
        if current_page == "CSR Funding Panel":
            render_csr_funding_panel(user_id=user_id, db_path=db_path)
        else:
            # Default page for Tertiary users
            st.session_state["current_page"] = "CSR Funding Panel"
            render_csr_funding_panel(user_id=user_id, db_path=db_path)
    
    # Fallback for unknown roles
    else:
        st.error("Unknown user role. Please contact support.")


def main():
    """
    Main application entry point.
    
    Initializes session state, renders navigation, and displays content.
    
    Requirements: 10.2, 10.3, 10.4, 11.5
    """
    # Initialize session state
    initialize_session_state()
    
    # Render sidebar navigation
    render_sidebar_navigation()
    
    # Render main content
    render_main_content()


if __name__ == "__main__":
    main()
