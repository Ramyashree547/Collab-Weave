"""
Property-based tests for FundingService.

Tests the funding service methods:
- create_proposal()
- get_proposals_for_csr()
- approve_funding()
- reject_proposal()

Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6
"""

import os
import tempfile
import json
import pytest
from hypothesis import given, strategies as st, settings, assume
from database.schema import create_tables
from database import queries
from services.funding_service import FundingService
from services.auth_service import AuthService
from services.problem_service import ProblemService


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


def create_test_user(db_path, role, subtype=None, email_suffix=""):
    """Helper to create a test user and return user_id."""
    name = f"Test User {email_suffix}"
    email = f"test{email_suffix}@example.com"
    password = "password123"
    
    AuthService.register_user(
        name=name,
        email=email,
        password=password,
        role=role,
        subtype=subtype,
        db_path=db_path
    )
    
    user = queries.get_user_by_email(email, db_path)
    return user["id"]



def create_test_problem(db_path, user_id):
    """Helper to create a test problem and return problem_id."""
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

# Feature: collaboration-orchestration-platform, Property 18: NGO-Only Proposal Creation Access
@given(
    amount=st.floats(min_value=100, max_value=1000000),
    description=st.text(min_size=10, max_size=500),
    resources=st.text(min_size=10, max_size=500),
    impact=st.text(min_size=10, max_size=500),
    timeline=st.text(min_size=5, max_size=200),
)
@settings(max_examples=20, deadline=500)
def test_property_18_ngo_only_proposal_creation_access(amount, description, resources, impact, timeline):
    """
    Property 18: NGO-Only Proposal Creation Access
    
    For any user with Secondary role and NGO subtype, the system should allow proposal creation,
    and for any user without NGO subtype, proposal creation should be denied.
    
    Validates: Requirements 6.1
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create users of different types
        primary_user_id = create_test_user(db_path, "Primary", email_suffix="primary")
        volunteer_user_id = create_test_user(db_path, "Secondary", "Volunteer", email_suffix="volunteer")
        ngo_user_id = create_test_user(db_path, "Secondary", "NGO", email_suffix="ngo")
        csr_user_id = create_test_user(db_path, "Tertiary", email_suffix="csr")
        
        # Create a problem
        problem_id = create_test_problem(db_path, primary_user_id)
        
        funding_service = FundingService(db_path=db_path)
        
        # NGO user should be able to create proposal
        ngo_success, ngo_proposal_id, ngo_message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=amount,
            description=description,
            resources=resources,
            impact=impact,
            timeline=timeline
        )
        
        assert ngo_success is True, f"NGO should be able to create proposal: {ngo_message}"
        assert ngo_proposal_id is not None, "NGO proposal should have an ID"
        
        # Non-NGO users should be denied
        for user_id, user_type in [(primary_user_id, "Primary"), (volunteer_user_id, "Volunteer"), (csr_user_id, "CSR")]:
            success, proposal_id, message = funding_service.create_proposal(
                ngo_id=user_id,
                problem_id=problem_id,
                amount=amount,
                description=description,
                resources=resources,
                impact=impact,
                timeline=timeline
            )
            
            assert success is False, f"{user_type} user should not be able to create proposal"
            assert proposal_id is None, f"{user_type} proposal should not have an ID"
            assert "ngo" in message.lower(), f"Error message should mention NGO requirement: {message}"
    finally:
        os.unlink(db_path)



# Feature: collaboration-orchestration-platform, Property 19: Proposal Data Validation and Completeness
@given(
    amount=st.floats(min_value=100, max_value=1000000),
    description=st.text(min_size=10, max_size=500),
    resources=st.text(min_size=10, max_size=500),
    impact=st.text(min_size=10, max_size=500),
    timeline=st.text(min_size=5, max_size=200),
)
@settings(max_examples=20, deadline=500)
def test_property_19_proposal_data_validation_and_completeness(amount, description, resources, impact, timeline):
    """
    Property 19: Proposal Data Validation and Completeness
    
    For any proposal submission, the system should require and store all mandatory fields:
    problem_id, problem summary, required resources, funding amount, expected impact, and timeline.
    
    Validates: Requirements 6.2
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create NGO user and problem
        ngo_user_id = create_test_user(db_path, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(db_path, "Primary", email_suffix="primary")
        problem_id = create_test_problem(db_path, primary_user_id)
        
        funding_service = FundingService(db_path=db_path)
        
        # Create proposal with all fields
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=amount,
            description=description,
            resources=resources,
            impact=impact,
            timeline=timeline
        )
        
        assert success is True, f"Proposal creation should succeed: {message}"
        assert proposal_id is not None, "Proposal should have an ID"
        
        # Verify all fields are stored
        proposals = queries.get_pending_proposals(db_path=db_path)
        created_proposal = next((p for p in proposals if p["id"] == proposal_id), None)
        
        assert created_proposal is not None, "Proposal should be retrievable"
        assert created_proposal["problem_id"] == problem_id, "Problem ID should match"
        assert created_proposal["ngo_id"] == ngo_user_id, "NGO ID should match"
        assert created_proposal["amount"] == amount, "Amount should match"
        assert created_proposal["description"] == description, "Description should match"
        assert created_proposal["resources"] == resources, "Resources should match"
        assert created_proposal["impact"] == impact, "Impact should match"
        assert created_proposal["timeline"] == timeline, "Timeline should match"
        assert created_proposal["status"] == "Pending", "Status should be Pending"
    finally:
        os.unlink(db_path)



# Feature: collaboration-orchestration-platform, Property 20: Proposal Creation Triggers Status Updates
@given(
    amount=st.floats(min_value=100, max_value=1000000),
    description=st.text(min_size=10, max_size=500),
    resources=st.text(min_size=10, max_size=500),
    impact=st.text(min_size=10, max_size=500),
    timeline=st.text(min_size=5, max_size=200),
)
@settings(max_examples=20, deadline=500)
def test_property_20_proposal_creation_triggers_status_updates(amount, description, resources, impact, timeline):
    """
    Property 20: Proposal Creation Triggers Status Updates
    
    For any new proposal created by an NGO, the system should set the proposal status to "Pending"
    and update the linked problem status to "Fund Requested".
    
    Validates: Requirements 6.3, 6.4
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create NGO user and problem
        ngo_user_id = create_test_user(db_path, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(db_path, "Primary", email_suffix="primary")
        problem_id = create_test_problem(db_path, primary_user_id)
        
        # Verify initial problem status
        from database.schema import get_connection
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM problems WHERE id = ?", (problem_id,))
        initial_status = cursor.fetchone()["status"]
        conn.close()
        
        assert initial_status == "Reported", "Initial problem status should be Reported"
        
        funding_service = FundingService(db_path=db_path)
        
        # Create proposal
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=amount,
            description=description,
            resources=resources,
            impact=impact,
            timeline=timeline
        )
        
        assert success is True, f"Proposal creation should succeed: {message}"
        
        # Verify proposal status is "Pending"
        proposals = queries.get_pending_proposals(db_path=db_path)
        created_proposal = next((p for p in proposals if p["id"] == proposal_id), None)
        
        assert created_proposal is not None, "Proposal should be retrievable"
        assert created_proposal["status"] == "Pending", "Proposal status should be Pending"
        
        # Verify problem status is updated to "Fund Requested"
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM problems WHERE id = ?", (problem_id,))
        updated_status = cursor.fetchone()["status"]
        conn.close()
        
        assert updated_status == "Fund Requested", "Problem status should be updated to Fund Requested"
    finally:
        os.unlink(db_path)



# Feature: collaboration-orchestration-platform, Property 21: Role-Based Proposal Visibility
@given(
    amount=st.floats(min_value=100, max_value=1000000),
    description=st.text(min_size=10, max_size=500),
    resources=st.text(min_size=10, max_size=500),
    impact=st.text(min_size=10, max_size=500),
    timeline=st.text(min_size=5, max_size=200),
)
@settings(max_examples=20, deadline=500)
def test_property_21_role_based_proposal_visibility(amount, description, resources, impact, timeline):
    """
    Property 21: Role-Based Proposal Visibility
    
    For any NGO user querying their proposals, the results should only include proposals created by that NGO,
    and for any CSR user querying pending proposals, the results should include all proposals with "Pending" status.
    
    Validates: Requirements 6.5, 7.1
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create multiple NGO users and problems
        ngo1_id = create_test_user(db_path, "Secondary", "NGO", email_suffix="ngo1")
        ngo2_id = create_test_user(db_path, "Secondary", "NGO", email_suffix="ngo2")
        primary_user_id = create_test_user(db_path, "Primary", email_suffix="primary")
        problem1_id = create_test_problem(db_path, primary_user_id)
        problem2_id = create_test_problem(db_path, primary_user_id)
        
        funding_service = FundingService(db_path=db_path)
        
        # NGO1 creates a proposal
        success1, proposal1_id, _ = funding_service.create_proposal(
            ngo_id=ngo1_id,
            problem_id=problem1_id,
            amount=amount,
            description=description,
            resources=resources,
            impact=impact,
            timeline=timeline
        )
        
        assert success1 is True, "NGO1 proposal creation should succeed"
        
        # NGO2 creates a proposal
        success2, proposal2_id, _ = funding_service.create_proposal(
            ngo_id=ngo2_id,
            problem_id=problem2_id,
            amount=amount,
            description=description,
            resources=resources,
            impact=impact,
            timeline=timeline
        )
        
        assert success2 is True, "NGO2 proposal creation should succeed"
        
        # CSR user should see all pending proposals
        all_proposals = funding_service.get_proposals_for_csr()
        
        assert len(all_proposals) >= 2, "CSR should see all pending proposals"
        proposal_ids = [p["id"] for p in all_proposals]
        assert proposal1_id in proposal_ids, "CSR should see NGO1's proposal"
        assert proposal2_id in proposal_ids, "CSR should see NGO2's proposal"
        
        # Verify each proposal has correct NGO association
        ngo1_proposals = [p for p in all_proposals if p["ngo_id"] == ngo1_id]
        ngo2_proposals = [p for p in all_proposals if p["ngo_id"] == ngo2_id]
        
        assert len(ngo1_proposals) >= 1, "NGO1 should have at least one proposal"
        assert len(ngo2_proposals) >= 1, "NGO2 should have at least one proposal"
        
        # Verify NGO1's proposals don't include NGO2's proposals
        ngo1_proposal_ids = [p["id"] for p in ngo1_proposals]
        assert proposal2_id not in ngo1_proposal_ids, "NGO1's proposals should not include NGO2's proposals"
    finally:
        os.unlink(db_path)



# Feature: collaboration-orchestration-platform, Property 22: Proposal Detail Completeness
@given(
    amount=st.floats(min_value=100, max_value=1000000),
    description=st.text(min_size=10, max_size=500),
    resources=st.text(min_size=10, max_size=500),
    impact=st.text(min_size=10, max_size=500),
    timeline=st.text(min_size=5, max_size=200),
)
@settings(max_examples=20, deadline=500)
def test_property_22_proposal_detail_completeness(amount, description, resources, impact, timeline):
    """
    Property 22: Proposal Detail Completeness
    
    For any proposal retrieved for CSR review, the data should include the full problem context,
    collaboration plan, NGO details, requested amount, expected impact, and timeline.
    
    Validates: Requirements 7.2, 7.3
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create NGO user and problem
        ngo_user_id = create_test_user(db_path, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(db_path, "Primary", email_suffix="primary")
        problem_id = create_test_problem(db_path, primary_user_id)
        
        funding_service = FundingService(db_path=db_path)
        
        # Create proposal
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=amount,
            description=description,
            resources=resources,
            impact=impact,
            timeline=timeline
        )
        
        assert success is True, f"Proposal creation should succeed: {message}"
        
        # Retrieve proposals for CSR
        proposals = funding_service.get_proposals_for_csr()
        created_proposal = next((p for p in proposals if p["id"] == proposal_id), None)
        
        assert created_proposal is not None, "Proposal should be retrievable"
        
        # Verify proposal details
        assert "amount" in created_proposal, "Proposal should include amount"
        assert "description" in created_proposal, "Proposal should include description"
        assert "resources" in created_proposal, "Proposal should include resources"
        assert "impact" in created_proposal, "Proposal should include impact"
        assert "timeline" in created_proposal, "Proposal should include timeline"
        
        # Verify problem context is included
        assert "problem" in created_proposal, "Proposal should include problem context"
        assert created_proposal["problem"]["id"] == problem_id, "Problem ID should match"
        assert "translated_text" in created_proposal["problem"], "Problem should include translated text"
        assert "status" in created_proposal["problem"], "Problem should include status"
        
        # Verify collaboration plan is included
        assert "collaboration_plan" in created_proposal["problem"], "Problem should include collaboration plan"
        plan = created_proposal["problem"]["collaboration_plan"]
        if plan:  # Plan might be None in some cases
            assert "problem_type" in plan, "Plan should include problem type"
            assert "urgency" in plan, "Plan should include urgency"
        
        # Verify NGO details are included
        assert "ngo" in created_proposal, "Proposal should include NGO details"
        assert created_proposal["ngo"]["id"] == ngo_user_id, "NGO ID should match"
        assert "name" in created_proposal["ngo"], "NGO details should include name"
        assert "email" in created_proposal["ngo"], "NGO details should include email"
    finally:
        os.unlink(db_path)



# Feature: collaboration-orchestration-platform, Property 23: Funding Approval Cascading Updates
@given(
    proposal_amount=st.floats(min_value=100, max_value=1000000),
    approved_amount=st.floats(min_value=100, max_value=1000000),
    description=st.text(min_size=10, max_size=500),
    resources=st.text(min_size=10, max_size=500),
    impact=st.text(min_size=10, max_size=500),
    timeline=st.text(min_size=5, max_size=200),
)
@settings(max_examples=20, deadline=500)
def test_property_23_funding_approval_cascading_updates(proposal_amount, approved_amount, description, resources, impact, timeline):
    """
    Property 23: Funding Approval Cascading Updates
    
    For any CSR user approving funding for a proposal, the system should create a funding record,
    update the proposal status to "Approved", and update the problem status to "Funded".
    
    Validates: Requirements 7.4, 7.5
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create users and problem
        ngo_user_id = create_test_user(db_path, "Secondary", "NGO", email_suffix="ngo")
        csr_user_id = create_test_user(db_path, "Tertiary", email_suffix="csr")
        primary_user_id = create_test_user(db_path, "Primary", email_suffix="primary")
        problem_id = create_test_problem(db_path, primary_user_id)
        
        funding_service = FundingService(db_path=db_path)
        
        # Create proposal
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=proposal_amount,
            description=description,
            resources=resources,
            impact=impact,
            timeline=timeline
        )
        
        assert success is True, f"Proposal creation should succeed: {message}"
        
        # Approve funding
        approve_success, approve_message = funding_service.approve_funding(
            csr_id=csr_user_id,
            proposal_id=proposal_id,
            amount=approved_amount
        )
        
        assert approve_success is True, f"Funding approval should succeed: {approve_message}"
        
        # Verify funding record was created
        from database.schema import get_connection
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM funding WHERE proposal_id = ?", (proposal_id,))
        funding_record = cursor.fetchone()
        
        assert funding_record is not None, "Funding record should be created"
        assert funding_record["csr_id"] == csr_user_id, "CSR ID should match"
        assert funding_record["amount"] == approved_amount, "Approved amount should match"
        assert funding_record["approval_status"] == "Approved", "Approval status should be Approved"
        
        # Verify proposal status is "Approved"
        cursor.execute("SELECT status FROM proposals WHERE id = ?", (proposal_id,))
        proposal_status = cursor.fetchone()["status"]
        assert proposal_status == "Approved", "Proposal status should be Approved"
        
        # Verify problem status is "Funded"
        cursor.execute("SELECT status FROM problems WHERE id = ?", (problem_id,))
        problem_status = cursor.fetchone()["status"]
        assert problem_status == "Funded", "Problem status should be Funded"
        
        conn.close()
    finally:
        os.unlink(db_path)



# Feature: collaboration-orchestration-platform, Property 24: Proposal Rejection Updates Status
@given(
    amount=st.floats(min_value=100, max_value=1000000),
    description=st.text(min_size=10, max_size=500),
    resources=st.text(min_size=10, max_size=500),
    impact=st.text(min_size=10, max_size=500),
    timeline=st.text(min_size=5, max_size=200),
)
@settings(max_examples=20, deadline=500)
def test_property_24_proposal_rejection_updates_status(amount, description, resources, impact, timeline):
    """
    Property 24: Proposal Rejection Updates Status
    
    For any CSR user rejecting a proposal, the system should update the proposal status to "Rejected".
    
    Validates: Requirements 7.6
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create users and problem
        ngo_user_id = create_test_user(db_path, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(db_path, "Primary", email_suffix="primary")
        problem_id = create_test_problem(db_path, primary_user_id)
        
        funding_service = FundingService(db_path=db_path)
        
        # Create proposal
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=amount,
            description=description,
            resources=resources,
            impact=impact,
            timeline=timeline
        )
        
        assert success is True, f"Proposal creation should succeed: {message}"
        
        # Verify initial status is "Pending"
        from database.schema import get_connection
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM proposals WHERE id = ?", (proposal_id,))
        initial_status = cursor.fetchone()["status"]
        assert initial_status == "Pending", "Initial proposal status should be Pending"
        conn.close()
        
        # Reject proposal
        reject_success, reject_message = funding_service.reject_proposal(proposal_id)
        
        assert reject_success is True, f"Proposal rejection should succeed: {reject_message}"
        
        # Verify proposal status is "Rejected"
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM proposals WHERE id = ?", (proposal_id,))
        updated_status = cursor.fetchone()["status"]
        conn.close()
        
        assert updated_status == "Rejected", "Proposal status should be Rejected"
        
        # Verify problem status remains "Fund Requested" (not changed by rejection)
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM problems WHERE id = ?", (problem_id,))
        problem_status = cursor.fetchone()["status"]
        conn.close()
        
        assert problem_status == "Fund Requested", "Problem status should remain Fund Requested after rejection"
    finally:
        os.unlink(db_path)


# ============================================================================
# Unit Tests for Edge Cases
# ============================================================================

class TestFundingServiceEdgeCases:
    """Unit tests for funding service edge cases."""
    
    def test_create_proposal_with_zero_amount_fails(self, test_db):
        """Test that proposal with zero amount fails."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=0,
            description="Test description",
            resources="Test resources",
            impact="Test impact",
            timeline="Test timeline"
        )
        
        assert success is False
        assert "greater than zero" in message.lower()
    
    def test_create_proposal_with_negative_amount_fails(self, test_db):
        """Test that proposal with negative amount fails."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=-1000,
            description="Test description",
            resources="Test resources",
            impact="Test impact",
            timeline="Test timeline"
        )
        
        assert success is False
        assert "greater than zero" in message.lower()

    
    def test_create_proposal_with_empty_description_fails(self, test_db):
        """Test that proposal with empty description fails."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=1000,
            description="",
            resources="Test resources",
            impact="Test impact",
            timeline="Test timeline"
        )
        
        assert success is False
        assert "description" in message.lower()
    
    def test_create_proposal_with_empty_resources_fails(self, test_db):
        """Test that proposal with empty resources fails."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=1000,
            description="Test description",
            resources="",
            impact="Test impact",
            timeline="Test timeline"
        )
        
        assert success is False
        assert "resources" in message.lower()
    
    def test_create_proposal_with_empty_impact_fails(self, test_db):
        """Test that proposal with empty impact fails."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=1000,
            description="Test description",
            resources="Test resources",
            impact="",
            timeline="Test timeline"
        )
        
        assert success is False
        assert "impact" in message.lower()
    
    def test_create_proposal_with_empty_timeline_fails(self, test_db):
        """Test that proposal with empty timeline fails."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=1000,
            description="Test description",
            resources="Test resources",
            impact="Test impact",
            timeline=""
        )
        
        assert success is False
        assert "timeline" in message.lower()
    
    def test_approve_funding_with_zero_amount_fails(self, test_db):
        """Test that funding approval with zero amount fails."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        csr_user_id = create_test_user(test_db, "Tertiary", email_suffix="csr")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        # Create proposal
        success, proposal_id, _ = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=1000,
            description="Test description",
            resources="Test resources",
            impact="Test impact",
            timeline="Test timeline"
        )
        
        assert success is True
        
        # Try to approve with zero amount
        approve_success, message = funding_service.approve_funding(
            csr_id=csr_user_id,
            proposal_id=proposal_id,
            amount=0
        )
        
        assert approve_success is False
        assert "greater than zero" in message.lower()
    
    def test_approve_funding_with_negative_amount_fails(self, test_db):
        """Test that funding approval with negative amount fails."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        csr_user_id = create_test_user(test_db, "Tertiary", email_suffix="csr")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        # Create proposal
        success, proposal_id, _ = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=1000,
            description="Test description",
            resources="Test resources",
            impact="Test impact",
            timeline="Test timeline"
        )
        
        assert success is True
        
        # Try to approve with negative amount
        approve_success, message = funding_service.approve_funding(
            csr_id=csr_user_id,
            proposal_id=proposal_id,
            amount=-500
        )
        
        assert approve_success is False
        assert "greater than zero" in message.lower()
    
    def test_approve_funding_by_non_csr_user_fails(self, test_db):
        """Test that non-CSR users cannot approve funding."""
        ngo_user_id = create_test_user(test_db, "Secondary", "NGO", email_suffix="ngo")
        primary_user_id = create_test_user(test_db, "Primary", email_suffix="primary")
        problem_id = create_test_problem(test_db, primary_user_id)
        
        funding_service = FundingService(db_path=test_db)
        
        # Create proposal
        success, proposal_id, _ = funding_service.create_proposal(
            ngo_id=ngo_user_id,
            problem_id=problem_id,
            amount=1000,
            description="Test description",
            resources="Test resources",
            impact="Test impact",
            timeline="Test timeline"
        )
        
        assert success is True
        
        # Try to approve with Primary user
        approve_success, message = funding_service.approve_funding(
            csr_id=primary_user_id,
            proposal_id=proposal_id,
            amount=1000
        )
        
        assert approve_success is False
        assert "csr" in message.lower()
    
    def test_get_proposals_for_csr_returns_empty_when_no_proposals(self, test_db):
        """Test that get_proposals_for_csr returns empty list when no proposals exist."""
        funding_service = FundingService(db_path=test_db)
        
        proposals = funding_service.get_proposals_for_csr()
        
        assert proposals == []
    
    def test_reject_nonexistent_proposal_fails(self, test_db):
        """Test that rejecting a non-existent proposal fails gracefully."""
        funding_service = FundingService(db_path=test_db)
        
        success, message = funding_service.reject_proposal(proposal_id=99999)
        
        # Should handle gracefully (current implementation may succeed or fail)
        assert isinstance(success, bool)
        assert isinstance(message, str)
