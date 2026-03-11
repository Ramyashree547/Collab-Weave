"""
Property-based tests for workflow status management.

Tests the workflow status properties:
- Property 25: Status Change Visibility
- Property 27: Valid Status Transition Flow

Requirements: 7.7, 8.2, 8.5
"""

import os
import tempfile
import pytest
from hypothesis import given, strategies as st, settings
from database.schema import create_tables, get_connection
from database import queries
from services.auth_service import AuthService
from services.problem_service import ProblemService
from services.collaboration_service import CollaborationService
from services.funding_service import FundingService


@pytest.fixture
def test_db():
    """Create a temporary test database."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    # Initialize the database schema
    create_tables(db_path)
    
    yield db_path
    
    # Cleanup
    os.unlink(db_path)


def create_test_user(db_path, role="Primary", subtype=None, email=None):
    """Helper to create a test user."""
    if email is None:
        email = f"user_{os.urandom(8).hex()}@example.com"
    
    # Handle Primary and Tertiary users (no subtype)
    if role in ["Primary", "Tertiary"]:
        subtype = None
    
    AuthService.register_user(
        name="Test User",
        email=email,
        password="password123",
        role=role,
        subtype=subtype,
        db_path=db_path
    )
    
    user = queries.get_user_by_email(email, db_path)
    return user


def create_test_problem(db_path, user_id):
    """Helper to create a test problem."""
    problem_service = ProblemService(db_path=db_path, use_mock_ai=True)
    success, problem_id, message = problem_service.submit_problem(
        user_id=user_id,
        original_text="Test problem",
        translated_text="Test problem"
    )
    return problem_id


# ============================================================================
# Property-Based Tests using Hypothesis
# ============================================================================

# Feature: collaboration-orchestration-platform, Property 25: Status Change Visibility
@given(
    problem_text=st.text(min_size=10, max_size=500).filter(lambda x: x.strip()),
)
@settings(max_examples=20, deadline=None)
def test_property_25_status_change_visibility(problem_text):
    """
    Property 25: Status Change Visibility

    For any status change to a problem or proposal, subsequent queries should
    reflect the updated status immediately.

    Validates: Requirements 7.7, 8.2
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)

    try:
        # Create users
        primary_user = create_test_user(db_path, role="Primary", email="primary@example.com")
        secondary_user = create_test_user(db_path, role="Secondary", subtype="Volunteer", email="secondary@example.com")
        ngo_user = create_test_user(db_path, role="Secondary", subtype="NGO", email="ngo@example.com")
        csr_user = create_test_user(db_path, role="Tertiary", email="csr@example.com")

        # Create a problem
        problem_service = ProblemService(db_path=db_path, use_mock_ai=True)
        success, problem_id, message = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text=problem_text,
            translated_text=problem_text
        )
        assert success, f"Problem submission failed: {message}"
        
        # Verify initial status is "Reported"
        problem = problem_service.get_problem_details(problem_id)
        assert problem is not None, "Problem should exist"
        assert problem["status"] == "Reported", "Initial status should be Reported"
        
        # Test status change visibility: Reported -> Coordinating
        collaboration_service = CollaborationService(db_path=db_path)
        success, message = collaboration_service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role="Volunteer"
        )
        assert success, f"Participation claim failed: {message}"
        
        # Verify status change is immediately visible
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Coordinating", "Status should be updated to Coordinating immediately"
        
        # Test proposal status visibility: Create proposal
        funding_service = FundingService(db_path=db_path)
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user["id"],
            problem_id=problem_id,
            amount=5000.0,
            description="Test proposal",
            resources="Test resources",
            impact="Test impact",
            timeline="3 months"
        )
        assert success, f"Proposal creation failed: {message}"
        
        # Verify problem status changed to "Fund Requested"
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Fund Requested", "Status should be updated to Fund Requested immediately"
        
        # Verify proposal status is "Pending"
        proposals = funding_service.get_proposals_for_csr()
        matching_proposals = [p for p in proposals if p["id"] == proposal_id]
        assert len(matching_proposals) == 1, "Proposal should be visible"
        assert matching_proposals[0]["status"] == "Pending", "Proposal status should be Pending"
        
        # Test funding approval status visibility
        success, message = funding_service.approve_funding(
            csr_id=csr_user["id"],
            proposal_id=proposal_id,
            amount=5000.0
        )
        assert success, f"Funding approval failed: {message}"
        
        # Verify problem status changed to "Funded"
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Funded", "Status should be updated to Funded immediately"
        
        # Verify proposal status changed to "Approved"
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM proposals WHERE id = ?", (proposal_id,))
        row = cursor.fetchone()
        conn.close()
        assert row is not None, "Proposal should exist"
        assert row["status"] == "Approved", "Proposal status should be Approved immediately"
        
    finally:
        # Cleanup
        os.unlink(db_path)


# Feature: collaboration-orchestration-platform, Property 27: Valid Status Transition Flow
@given(
    problem_text=st.text(min_size=10, max_size=500).filter(lambda x: x.strip()),
)
@settings(max_examples=20, deadline=None)
def test_property_27_valid_status_transition_flow(problem_text):
    """
    Property 27: Valid Status Transition Flow

    For any problem status update, the new status should follow a valid transition
    in the workflow: Reported → Coordinating → Fund Requested → Funded → Resolved.

    Validates: Requirements 8.5
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)

    try:
        # Create a test user and problem
        primary_user = create_test_user(db_path, role="Primary")
        problem_service = ProblemService(db_path=db_path, use_mock_ai=True)
        
        success, problem_id, message = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text=problem_text,
            translated_text=problem_text
        )
        assert success, f"Problem submission failed: {message}"
        
        # Test valid transition: Reported -> Coordinating
        success, message = problem_service.update_status(problem_id, "Coordinating")
        assert success, f"Valid transition Reported->Coordinating should succeed: {message}"
        
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Coordinating", "Status should be Coordinating"
        
        # Test invalid transition: Coordinating -> Funded (skipping Fund Requested)
        success, message = problem_service.update_status(problem_id, "Funded")
        assert not success, "Invalid transition Coordinating->Funded should fail"
        assert "Invalid transition" in message or "Allowed" in message, "Error message should indicate invalid transition"
        
        # Verify status hasn't changed
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Coordinating", "Status should remain Coordinating after invalid transition"
        
        # Test valid transition: Coordinating -> Fund Requested
        success, message = problem_service.update_status(problem_id, "Fund Requested")
        assert success, f"Valid transition Coordinating->Fund Requested should succeed: {message}"
        
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Fund Requested", "Status should be Fund Requested"
        
        # Test invalid transition: Fund Requested -> Resolved (skipping Funded)
        success, message = problem_service.update_status(problem_id, "Resolved")
        assert not success, "Invalid transition Fund Requested->Resolved should fail"
        
        # Test valid transition: Fund Requested -> Funded
        success, message = problem_service.update_status(problem_id, "Funded")
        assert success, f"Valid transition Fund Requested->Funded should succeed: {message}"
        
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Funded", "Status should be Funded"
        
        # Test valid transition: Funded -> Resolved
        success, message = problem_service.update_status(problem_id, "Resolved")
        assert success, f"Valid transition Funded->Resolved should succeed: {message}"
        
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Resolved", "Status should be Resolved"
        
        # Test invalid transition from terminal state: Resolved -> Coordinating
        success, message = problem_service.update_status(problem_id, "Coordinating")
        assert not success, "Transition from terminal state Resolved should fail"
        assert "terminal" in message.lower() or "cannot transition" in message.lower(), "Error message should indicate terminal state"
        
        # Verify status remains Resolved
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Resolved", "Status should remain Resolved"
        
        # Test that same status is allowed (no-op)
        success, message = problem_service.update_status(problem_id, "Resolved")
        assert success, "Updating to same status should succeed as no-op"
        
    finally:
        # Cleanup
        os.unlink(db_path)
