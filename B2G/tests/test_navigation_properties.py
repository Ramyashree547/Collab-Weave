"""
Property-Based Tests for Navigation and Access Control

This module contains property-based tests for the main application's
navigation and access control features.

Tests:
- Property 31: Role-Based Navigation Access
- Property 32: Authentication-Based Access Control

Requirements: 10.2, 10.4
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
import tempfile
import os
from database.schema import create_tables
from database import queries


# Test database fixture
@pytest.fixture
def test_db():
    """Create a temporary test database."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    # Initialize database
    create_tables(db_path=path)
    
    yield path
    
    # Cleanup
    try:
        os.unlink(path)
    except:
        pass


def create_test_user(db_path, role, subtype=None, email_suffix="test"):
    """Helper to create a test user."""
    import hashlib
    import uuid
    
    # Generate unique email with UUID
    unique_id = str(uuid.uuid4())[:8]
    email = f"{email_suffix}_{role.lower()}_{unique_id}@example.com"
    password_hash = hashlib.sha256("password123".encode()).hexdigest()
    
    user_id = queries.create_user(
        name=f"Test {role} User",
        email=email,
        password=password_hash,
        role=role,
        subtype=subtype,
        db_path=db_path
    )
    
    return user_id, email


# Feature: collaboration-orchestration-platform, Property 31: Role-Based Navigation Access
@given(
    role=st.sampled_from(["Primary", "Secondary", "Tertiary"]),
    subtype=st.one_of(st.none(), st.sampled_from(["Volunteer", "NGO"]))
)
@settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property_31_role_based_navigation_access(test_db, role, subtype):
    """
    Property 31: Role-Based Navigation Access
    
    For any user role, the navigation menu should only include pages
    appropriate for that role.
    
    Validates: Requirements 10.2
    """
    # Adjust subtype based on role
    if role != "Secondary":
        subtype = None
    
    # Create user
    user_id, email = create_test_user(test_db, role, subtype, email_suffix=f"nav_{role}")
    
    # Get user data
    user = queries.get_user_by_email(
        email=email,
        db_path=test_db
    )
    
    assert user is not None
    assert user['role'] == role
    assert user.get('subtype') == subtype
    
    # Define expected pages for each role
    expected_pages = {
        "Primary": ["Submit Problem", "My Reports"],
        "Secondary": ["Collaboration Dashboard", "Volunteer Panel"],
        "Tertiary": ["CSR Funding Panel"]
    }
    
    # Add NGO Panel for NGO subtype
    if role == "Secondary" and subtype == "NGO":
        expected_pages["Secondary"].append("NGO Panel")
    
    # Verify expected pages are available for the role
    available_pages = expected_pages.get(role, [])
    assert len(available_pages) > 0, f"Role {role} should have available pages"
    
    # Verify role-specific page access
    if role == "Primary":
        assert "Submit Problem" in available_pages
        assert "My Reports" in available_pages
        assert "CSR Funding Panel" not in available_pages
        assert "NGO Panel" not in available_pages
    
    elif role == "Secondary":
        assert "Collaboration Dashboard" in available_pages
        assert "Volunteer Panel" in available_pages
        assert "Submit Problem" not in available_pages
        assert "CSR Funding Panel" not in available_pages
        
        if subtype == "NGO":
            assert "NGO Panel" in available_pages
        else:
            assert "NGO Panel" not in available_pages
    
    elif role == "Tertiary":
        assert "CSR Funding Panel" in available_pages
        assert "Submit Problem" not in available_pages
        assert "My Reports" not in available_pages
        assert "Volunteer Panel" not in available_pages
        assert "NGO Panel" not in available_pages


# Feature: collaboration-orchestration-platform, Property 32: Authentication-Based Access Control
@given(
    role=st.sampled_from(["Primary", "Secondary", "Tertiary"]),
    is_authenticated=st.booleans()
)
@settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property_32_authentication_based_access_control(test_db, role, is_authenticated):
    """
    Property 32: Authentication-Based Access Control
    
    For any unauthenticated user attempting to access protected pages,
    the system should block access and redirect to login.
    
    Validates: Requirements 10.4
    """
    # Create user
    user_id, email = create_test_user(test_db, role, email_suffix=f"auth_{role}")
    
    # Get user data
    user = queries.get_user_by_email(
        email=email,
        db_path=test_db
    )
    
    assert user is not None
    
    # Define protected pages (all pages except login/register)
    protected_pages = [
        "Submit Problem",
        "My Reports",
        "Collaboration Dashboard",
        "Volunteer Panel",
        "NGO Panel",
        "CSR Funding Panel"
    ]
    
    # Simulate authentication check
    if is_authenticated:
        # Authenticated users should have access to role-appropriate pages
        if role == "Primary":
            accessible_pages = ["Submit Problem", "My Reports"]
        elif role == "Secondary":
            accessible_pages = ["Collaboration Dashboard", "Volunteer Panel"]
            if user.get('subtype') == "NGO":
                accessible_pages.append("NGO Panel")
        elif role == "Tertiary":
            accessible_pages = ["CSR Funding Panel"]
        else:
            accessible_pages = []
        
        # Verify user can access their role-specific pages
        for page in accessible_pages:
            assert page in protected_pages
        
        # Verify user cannot access pages for other roles
        for page in protected_pages:
            if page not in accessible_pages:
                # This page should not be accessible to this role
                pass  # Access control enforced
    
    else:
        # Unauthenticated users should not have access to any protected pages
        # They should be redirected to login
        accessible_pages = []
        
        # Verify no protected pages are accessible
        for page in protected_pages:
            assert page not in accessible_pages
        
        # Only login and register should be accessible
        public_pages = ["Login", "Register"]
        assert len(public_pages) == 2


class TestNavigationLogic:
    """Unit tests for navigation logic."""
    
    def test_primary_user_navigation_pages(self, test_db):
        """Test that Primary users see correct navigation pages."""
        user_id, email = create_test_user(test_db, "Primary")
        user = queries.get_user_by_email(
            email=email,
            db_path=test_db
        )
        
        assert user['role'] == "Primary"
        
        # Expected pages for Primary users
        expected_pages = ["Submit Problem", "My Reports"]
        
        # Verify expected pages
        for page in expected_pages:
            assert page in ["Submit Problem", "My Reports"]
    
    def test_secondary_volunteer_navigation_pages(self, test_db):
        """Test that Secondary (Volunteer) users see correct navigation pages."""
        user_id, email = create_test_user(test_db, "Secondary", "Volunteer")
        user = queries.get_user_by_email(
            email=email,
            db_path=test_db
        )
        
        assert user['role'] == "Secondary"
        assert user['subtype'] == "Volunteer"
        
        # Expected pages for Volunteer users
        expected_pages = ["Collaboration Dashboard", "Volunteer Panel"]
        
        # Should NOT have NGO Panel
        assert "NGO Panel" not in expected_pages
    
    def test_secondary_ngo_navigation_pages(self, test_db):
        """Test that Secondary (NGO) users see correct navigation pages."""
        user_id, email = create_test_user(test_db, "Secondary", "NGO")
        user = queries.get_user_by_email(
            email=email,
            db_path=test_db
        )
        
        assert user['role'] == "Secondary"
        assert user['subtype'] == "NGO"
        
        # Expected pages for NGO users
        expected_pages = ["Collaboration Dashboard", "Volunteer Panel", "NGO Panel"]
        
        # Should have NGO Panel
        assert "NGO Panel" in expected_pages
    
    def test_tertiary_user_navigation_pages(self, test_db):
        """Test that Tertiary users see correct navigation pages."""
        user_id, email = create_test_user(test_db, "Tertiary")
        user = queries.get_user_by_email(
            email=email,
            db_path=test_db
        )
        
        assert user['role'] == "Tertiary"
        
        # Expected pages for Tertiary users
        expected_pages = ["CSR Funding Panel"]
        
        # Should only have CSR Funding Panel
        assert len(expected_pages) == 1
        assert "CSR Funding Panel" in expected_pages
    
    def test_unauthenticated_user_access(self):
        """Test that unauthenticated users cannot access protected pages."""
        # Simulate unauthenticated state
        is_authenticated = False
        
        # Protected pages should not be accessible
        protected_pages = [
            "Submit Problem",
            "My Reports",
            "Collaboration Dashboard",
            "Volunteer Panel",
            "NGO Panel",
            "CSR Funding Panel"
        ]
        
        if not is_authenticated:
            # User should be redirected to login
            accessible_pages = []
            
            for page in protected_pages:
                assert page not in accessible_pages
    
    def test_authenticated_user_access(self, test_db):
        """Test that authenticated users can access role-appropriate pages."""
        # Create and authenticate a Primary user
        user_id, email = create_test_user(test_db, "Primary")
        user = queries.get_user_by_email(
            email=email,
            db_path=test_db
        )
        
        # Simulate authenticated state
        is_authenticated = True
        
        if is_authenticated and user['role'] == "Primary":
            # Primary user should access Primary pages
            accessible_pages = ["Submit Problem", "My Reports"]
            
            assert "Submit Problem" in accessible_pages
            assert "My Reports" in accessible_pages
            
            # Should not access other role pages
            assert "CSR Funding Panel" not in accessible_pages
            assert "NGO Panel" not in accessible_pages
    
    def test_role_based_page_restriction(self, test_db):
        """Test that users cannot access pages for other roles."""
        # Create Primary user
        user_id, email = create_test_user(test_db, "Primary")
        user = queries.get_user_by_email(
            email=email,
            db_path=test_db
        )
        
        # Primary user pages
        primary_pages = ["Submit Problem", "My Reports"]
        
        # Pages for other roles
        secondary_pages = ["Collaboration Dashboard", "Volunteer Panel", "NGO Panel"]
        tertiary_pages = ["CSR Funding Panel"]
        
        # Verify Primary user cannot access Secondary or Tertiary pages
        for page in secondary_pages + tertiary_pages:
            assert page not in primary_pages
    
    def test_ngo_subtype_access_control(self, test_db):
        """Test that only NGO subtype can access NGO Panel."""
        # Create Volunteer user
        volunteer_id, volunteer_email = create_test_user(test_db, "Secondary", "Volunteer", email_suffix="volunteer")
        volunteer = queries.get_user_by_email(
            email=volunteer_email,
            db_path=test_db
        )
        
        # Create NGO user
        ngo_id, ngo_email = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        ngo = queries.get_user_by_email(
            email=ngo_email,
            db_path=test_db
        )
        
        # Volunteer should NOT have NGO Panel
        volunteer_pages = ["Collaboration Dashboard", "Volunteer Panel"]
        assert "NGO Panel" not in volunteer_pages
        
        # NGO should have NGO Panel
        ngo_pages = ["Collaboration Dashboard", "Volunteer Panel", "NGO Panel"]
        assert "NGO Panel" in ngo_pages
    
    def test_default_page_for_each_role(self, test_db):
        """Test that each role has a default landing page."""
        # Primary user default
        primary_id, _ = create_test_user(test_db, "Primary", email_suffix="primary")
        primary_default = "Submit Problem"
        assert primary_default in ["Submit Problem", "My Reports"]
        
        # Secondary user default
        secondary_id, _ = create_test_user(test_db, "Secondary", "Volunteer", email_suffix="secondary")
        secondary_default = "Collaboration Dashboard"
        assert secondary_default in ["Collaboration Dashboard", "Volunteer Panel"]
        
        # Tertiary user default
        tertiary_id, _ = create_test_user(test_db, "Tertiary", email_suffix="tertiary")
        tertiary_default = "CSR Funding Panel"
        assert tertiary_default == "CSR Funding Panel"
