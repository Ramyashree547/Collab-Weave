"""
Unit tests for proposal and funding query operations.

Tests the five functions added in task 3.4:
- create_proposal()
- get_pending_proposals()
- update_proposal_status()
- create_funding()
- update_funding_status()

Requirements: 6.3, 7.1, 7.4, 7.6
"""

import os
import sqlite3
import tempfile
import pytest
from database.schema import create_tables
from database.queries import (
    create_user,
    create_problem,
    create_proposal,
    get_pending_proposals,
    update_proposal_status,
    create_funding,
    update_funding_status
)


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


@pytest.fixture
def sample_users(test_db):
    """Create sample users for testing."""
    primary_user_id = create_user(
        name="John Doe",
        email="john@example.com",
        password="hashed_password",
        role="Primary",
        db_path=test_db
    )
    
    ngo_id = create_user(
        name="NGO Helper",
        email="ngo@example.com",
        password="hashed_password",
        role="Secondary",
        subtype="NGO",
        db_path=test_db
    )
    
    csr_id = create_user(
        name="CSR Manager",
        email="csr@example.com",
        password="hashed_password",
        role="Tertiary",
        db_path=test_db
    )
    
    return {
        "primary": primary_user_id,
        "ngo": ngo_id,
        "csr": csr_id
    }


@pytest.fixture
def sample_problem(test_db, sample_users):
    """Create a sample problem for testing."""
    problem_id = create_problem(
        user_id=sample_users["primary"],
        original_text="Need help with water supply",
        translated_text="Need help with water supply",
        db_path=test_db
    )
    return problem_id


class TestProposalOperations:
    """Test proposal creation and retrieval."""
    
    def test_create_proposal_success(self, test_db, sample_problem, sample_users):
        """Test creating a proposal successfully."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Water infrastructure improvement project",
            resources="Pipes, pumps, labor",
            impact="Clean water access for 500 families",
            timeline="3 months",
            db_path=test_db
        )
        
        assert proposal_id > 0
    
    def test_create_proposal_with_minimum_amount(self, test_db, sample_problem, sample_users):
        """Test creating a proposal with minimum valid amount."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=0.01,
            description="Small project",
            resources="Minimal resources",
            impact="Small impact",
            timeline="1 week",
            db_path=test_db
        )
        
        assert proposal_id > 0
    
    def test_create_proposal_invalid_ngo_id(self, test_db, sample_problem):
        """Test that creating a proposal with invalid ngo_id fails."""
        with pytest.raises(sqlite3.IntegrityError):
            create_proposal(
                ngo_id=99999,
                problem_id=sample_problem,
                amount=5000.0,
                description="Test proposal",
                resources="Resources",
                impact="Impact",
                timeline="Timeline",
                db_path=test_db
            )
    
    def test_create_proposal_invalid_problem_id(self, test_db, sample_users):
        """Test that creating a proposal with invalid problem_id fails."""
        with pytest.raises(sqlite3.IntegrityError):
            create_proposal(
                ngo_id=sample_users["ngo"],
                problem_id=99999,
                amount=5000.0,
                description="Test proposal",
                resources="Resources",
                impact="Impact",
                timeline="Timeline",
                db_path=test_db
            )
    
    def test_create_proposal_zero_amount_fails(self, test_db, sample_problem, sample_users):
        """Test that creating a proposal with zero amount fails."""
        with pytest.raises(sqlite3.IntegrityError):
            create_proposal(
                ngo_id=sample_users["ngo"],
                problem_id=sample_problem,
                amount=0.0,
                description="Test proposal",
                resources="Resources",
                impact="Impact",
                timeline="Timeline",
                db_path=test_db
            )
    
    def test_create_proposal_negative_amount_fails(self, test_db, sample_problem, sample_users):
        """Test that creating a proposal with negative amount fails."""
        with pytest.raises(sqlite3.IntegrityError):
            create_proposal(
                ngo_id=sample_users["ngo"],
                problem_id=sample_problem,
                amount=-1000.0,
                description="Test proposal",
                resources="Resources",
                impact="Impact",
                timeline="Timeline",
                db_path=test_db
            )
    
    def test_get_pending_proposals_empty(self, test_db):
        """Test retrieving pending proposals when none exist."""
        proposals = get_pending_proposals(db_path=test_db)
        
        assert proposals == []
    
    def test_get_pending_proposals_single(self, test_db, sample_problem, sample_users):
        """Test retrieving a single pending proposal."""
        create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Water infrastructure improvement",
            resources="Pipes, pumps",
            impact="Clean water for 500 families",
            timeline="3 months",
            db_path=test_db
        )
        
        proposals = get_pending_proposals(db_path=test_db)
        
        assert len(proposals) == 1
        assert proposals[0]["ngo_id"] == sample_users["ngo"]
        assert proposals[0]["problem_id"] == sample_problem
        assert proposals[0]["amount"] == 5000.0
        assert proposals[0]["description"] == "Water infrastructure improvement"
        assert proposals[0]["resources"] == "Pipes, pumps"
        assert proposals[0]["impact"] == "Clean water for 500 families"
        assert proposals[0]["timeline"] == "3 months"
        assert proposals[0]["status"] == "Pending"
        assert proposals[0]["ngo_name"] == "NGO Helper"
        assert proposals[0]["ngo_email"] == "ngo@example.com"
        assert proposals[0]["problem_text"] == "Need help with water supply"
        assert "created_at" in proposals[0]
    
    def test_get_pending_proposals_multiple(self, test_db, sample_users):
        """Test retrieving multiple pending proposals."""
        # Create first problem and proposal
        problem1 = create_problem(
            user_id=sample_users["primary"],
            original_text="Problem 1",
            translated_text="Problem 1",
            db_path=test_db
        )
        
        create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=problem1,
            amount=5000.0,
            description="Proposal 1",
            resources="Resources 1",
            impact="Impact 1",
            timeline="3 months",
            db_path=test_db
        )
        
        # Create second problem and proposal
        problem2 = create_problem(
            user_id=sample_users["primary"],
            original_text="Problem 2",
            translated_text="Problem 2",
            db_path=test_db
        )
        
        create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=problem2,
            amount=3000.0,
            description="Proposal 2",
            resources="Resources 2",
            impact="Impact 2",
            timeline="2 months",
            db_path=test_db
        )
        
        proposals = get_pending_proposals(db_path=test_db)
        
        assert len(proposals) == 2
    
    def test_get_pending_proposals_excludes_approved(self, test_db, sample_problem, sample_users):
        """Test that approved proposals are not included in pending proposals."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        # Update status to Approved
        update_proposal_status(
            proposal_id=proposal_id,
            status="Approved",
            db_path=test_db
        )
        
        proposals = get_pending_proposals(db_path=test_db)
        
        assert proposals == []
    
    def test_get_pending_proposals_excludes_rejected(self, test_db, sample_problem, sample_users):
        """Test that rejected proposals are not included in pending proposals."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        # Update status to Rejected
        update_proposal_status(
            proposal_id=proposal_id,
            status="Rejected",
            db_path=test_db
        )
        
        proposals = get_pending_proposals(db_path=test_db)
        
        assert proposals == []
    
    def test_update_proposal_status_to_approved(self, test_db, sample_problem, sample_users):
        """Test updating proposal status to Approved."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        update_proposal_status(
            proposal_id=proposal_id,
            status="Approved",
            db_path=test_db
        )
        
        # Verify status was updated
        proposals = get_pending_proposals(db_path=test_db)
        assert len(proposals) == 0
    
    def test_update_proposal_status_to_rejected(self, test_db, sample_problem, sample_users):
        """Test updating proposal status to Rejected."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        update_proposal_status(
            proposal_id=proposal_id,
            status="Rejected",
            db_path=test_db
        )
        
        # Verify status was updated
        proposals = get_pending_proposals(db_path=test_db)
        assert len(proposals) == 0


class TestFundingOperations:
    """Test funding creation and status updates."""
    
    def test_create_funding_approved(self, test_db, sample_problem, sample_users):
        """Test creating an approved funding record."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        funding_id = create_funding(
            csr_id=sample_users["csr"],
            proposal_id=proposal_id,
            amount=5000.0,
            approval_status="Approved",
            db_path=test_db
        )
        
        assert funding_id > 0
    
    def test_create_funding_rejected(self, test_db, sample_problem, sample_users):
        """Test creating a rejected funding record."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        # Note: Even for rejected funding, amount must be positive per schema constraint
        # This represents the requested amount that was rejected
        funding_id = create_funding(
            csr_id=sample_users["csr"],
            proposal_id=proposal_id,
            amount=5000.0,
            approval_status="Rejected",
            db_path=test_db
        )
        
        assert funding_id > 0
    
    def test_create_funding_invalid_csr_id(self, test_db, sample_problem, sample_users):
        """Test that creating funding with invalid csr_id fails."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        with pytest.raises(sqlite3.IntegrityError):
            create_funding(
                csr_id=99999,
                proposal_id=proposal_id,
                amount=5000.0,
                approval_status="Approved",
                db_path=test_db
            )
    
    def test_create_funding_invalid_proposal_id(self, test_db, sample_users):
        """Test that creating funding with invalid proposal_id fails."""
        with pytest.raises(sqlite3.IntegrityError):
            create_funding(
                csr_id=sample_users["csr"],
                proposal_id=99999,
                amount=5000.0,
                approval_status="Approved",
                db_path=test_db
            )
    
    def test_create_duplicate_funding_fails(self, test_db, sample_problem, sample_users):
        """Test that creating duplicate funding for the same proposal fails."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        create_funding(
            csr_id=sample_users["csr"],
            proposal_id=proposal_id,
            amount=5000.0,
            approval_status="Approved",
            db_path=test_db
        )
        
        # Attempting to create another funding for the same proposal should fail
        with pytest.raises(sqlite3.IntegrityError):
            create_funding(
                csr_id=sample_users["csr"],
                proposal_id=proposal_id,
                amount=5000.0,
                approval_status="Approved",
                db_path=test_db
            )
    
    def test_update_funding_status_to_approved(self, test_db, sample_problem, sample_users):
        """Test updating funding status to Approved."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        funding_id = create_funding(
            csr_id=sample_users["csr"],
            proposal_id=proposal_id,
            amount=5000.0,
            approval_status="Rejected",
            db_path=test_db
        )
        
        update_funding_status(
            funding_id=funding_id,
            status="Approved",
            db_path=test_db
        )
        
        # Verify the update succeeded (no exception thrown)
        assert True
    
    def test_update_funding_status_to_rejected(self, test_db, sample_problem, sample_users):
        """Test updating funding status to Rejected."""
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        funding_id = create_funding(
            csr_id=sample_users["csr"],
            proposal_id=proposal_id,
            amount=5000.0,
            approval_status="Approved",
            db_path=test_db
        )
        
        update_funding_status(
            funding_id=funding_id,
            status="Rejected",
            db_path=test_db
        )
        
        # Verify the update succeeded (no exception thrown)
        assert True


class TestIntegration:
    """Integration tests for proposal and funding operations."""
    
    def test_complete_funding_workflow(self, test_db, sample_problem, sample_users):
        """Test a complete workflow: create proposal, approve funding."""
        # Create proposal
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Water infrastructure improvement",
            resources="Pipes, pumps, labor",
            impact="Clean water for 500 families",
            timeline="3 months",
            db_path=test_db
        )
        
        # Verify proposal is pending
        proposals = get_pending_proposals(db_path=test_db)
        assert len(proposals) == 1
        assert proposals[0]["id"] == proposal_id
        
        # Create funding
        funding_id = create_funding(
            csr_id=sample_users["csr"],
            proposal_id=proposal_id,
            amount=5000.0,
            approval_status="Approved",
            db_path=test_db
        )
        
        assert funding_id > 0
        
        # Update proposal status
        update_proposal_status(
            proposal_id=proposal_id,
            status="Approved",
            db_path=test_db
        )
        
        # Verify proposal is no longer pending
        proposals = get_pending_proposals(db_path=test_db)
        assert len(proposals) == 0
    
    def test_rejection_workflow(self, test_db, sample_problem, sample_users):
        """Test a rejection workflow: create proposal, reject it."""
        # Create proposal
        proposal_id = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=sample_problem,
            amount=5000.0,
            description="Test proposal",
            resources="Resources",
            impact="Impact",
            timeline="3 months",
            db_path=test_db
        )
        
        # Verify proposal is pending
        proposals = get_pending_proposals(db_path=test_db)
        assert len(proposals) == 1
        
        # Update proposal status to rejected
        update_proposal_status(
            proposal_id=proposal_id,
            status="Rejected",
            db_path=test_db
        )
        
        # Verify proposal is no longer pending
        proposals = get_pending_proposals(db_path=test_db)
        assert len(proposals) == 0
    
    def test_multiple_proposals_different_statuses(self, test_db, sample_users):
        """Test multiple proposals with different statuses."""
        # Create three problems
        problem1 = create_problem(
            user_id=sample_users["primary"],
            original_text="Problem 1",
            translated_text="Problem 1",
            db_path=test_db
        )
        
        problem2 = create_problem(
            user_id=sample_users["primary"],
            original_text="Problem 2",
            translated_text="Problem 2",
            db_path=test_db
        )
        
        problem3 = create_problem(
            user_id=sample_users["primary"],
            original_text="Problem 3",
            translated_text="Problem 3",
            db_path=test_db
        )
        
        # Create three proposals
        proposal1 = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=problem1,
            amount=5000.0,
            description="Proposal 1",
            resources="Resources 1",
            impact="Impact 1",
            timeline="3 months",
            db_path=test_db
        )
        
        proposal2 = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=problem2,
            amount=3000.0,
            description="Proposal 2",
            resources="Resources 2",
            impact="Impact 2",
            timeline="2 months",
            db_path=test_db
        )
        
        proposal3 = create_proposal(
            ngo_id=sample_users["ngo"],
            problem_id=problem3,
            amount=7000.0,
            description="Proposal 3",
            resources="Resources 3",
            impact="Impact 3",
            timeline="4 months",
            db_path=test_db
        )
        
        # Update statuses
        update_proposal_status(proposal1, "Approved", db_path=test_db)
        update_proposal_status(proposal3, "Rejected", db_path=test_db)
        
        # Only proposal2 should be pending
        proposals = get_pending_proposals(db_path=test_db)
        assert len(proposals) == 1
        assert proposals[0]["id"] == proposal2
