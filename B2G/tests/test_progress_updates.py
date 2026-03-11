"""
Unit tests for progress update query operations.

Tests the two functions added in task 3.5:
- add_progress_update()
- get_progress_updates()

Requirements: 5.6, 8.3
"""

import os
import sqlite3
import tempfile
import pytest
from database.schema import create_tables
from database.queries import (
    create_user,
    create_problem,
    add_progress_update,
    get_progress_updates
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
    
    volunteer_id = create_user(
        name="Jane Volunteer",
        email="jane@example.com",
        password="hashed_password",
        role="Secondary",
        subtype="Volunteer",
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
        "volunteer": volunteer_id,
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


class TestProgressUpdateOperations:
    """Test progress update creation and retrieval."""
    
    def test_add_progress_update_success(self, test_db, sample_problem, sample_users):
        """Test adding a progress update successfully."""
        update_id = add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="Started initial assessment of water infrastructure",
            db_path=test_db
        )
        
        assert update_id > 0
    
    def test_add_progress_update_by_different_users(self, test_db, sample_problem, sample_users):
        """Test that different users can add progress updates."""
        # Volunteer adds update
        update1_id = add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="Volunteer update",
            db_path=test_db
        )
        
        # NGO adds update
        update2_id = add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            update_text="NGO update",
            db_path=test_db
        )
        
        assert update1_id > 0
        assert update2_id > 0
        assert update1_id != update2_id
    
    def test_add_progress_update_invalid_problem_id(self, test_db, sample_users):
        """Test that adding update with invalid problem_id fails."""
        with pytest.raises(sqlite3.IntegrityError):
            add_progress_update(
                problem_id=99999,
                user_id=sample_users["volunteer"],
                update_text="Test update",
                db_path=test_db
            )
    
    def test_add_progress_update_invalid_user_id(self, test_db, sample_problem):
        """Test that adding update with invalid user_id fails."""
        with pytest.raises(sqlite3.IntegrityError):
            add_progress_update(
                problem_id=sample_problem,
                user_id=99999,
                update_text="Test update",
                db_path=test_db
            )
    
    def test_get_progress_updates_empty(self, test_db, sample_problem):
        """Test retrieving progress updates when none exist."""
        updates = get_progress_updates(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        assert updates == []
    
    def test_get_progress_updates_single(self, test_db, sample_problem, sample_users):
        """Test retrieving a single progress update."""
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="Started initial assessment",
            db_path=test_db
        )
        
        updates = get_progress_updates(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        assert len(updates) == 1
        assert updates[0]["problem_id"] == sample_problem
        assert updates[0]["user_id"] == sample_users["volunteer"]
        assert updates[0]["update_text"] == "Started initial assessment"
        assert updates[0]["user_name"] == "Jane Volunteer"
        assert updates[0]["user_email"] == "jane@example.com"
        assert updates[0]["user_role"] == "Secondary"
        assert "timestamp" in updates[0]
    
    def test_get_progress_updates_multiple(self, test_db, sample_problem, sample_users):
        """Test retrieving multiple progress updates."""
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="First update",
            db_path=test_db
        )
        
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            update_text="Second update",
            db_path=test_db
        )
        
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="Third update",
            db_path=test_db
        )
        
        updates = get_progress_updates(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        assert len(updates) == 3
    
    def test_get_progress_updates_ordered_chronologically(self, test_db, sample_problem, sample_users):
        """Test that progress updates are returned in chronological order (oldest first)."""
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="First update",
            db_path=test_db
        )
        
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            update_text="Second update",
            db_path=test_db
        )
        
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="Third update",
            db_path=test_db
        )
        
        updates = get_progress_updates(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        # Verify chronological order
        assert updates[0]["update_text"] == "First update"
        assert updates[1]["update_text"] == "Second update"
        assert updates[2]["update_text"] == "Third update"
        
        # Verify timestamps are in ascending order
        assert updates[0]["timestamp"] <= updates[1]["timestamp"]
        assert updates[1]["timestamp"] <= updates[2]["timestamp"]
    
    def test_get_progress_updates_includes_user_info(self, test_db, sample_problem, sample_users):
        """Test that progress updates include complete user information."""
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            update_text="NGO progress update",
            db_path=test_db
        )
        
        updates = get_progress_updates(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        assert len(updates) == 1
        assert updates[0]["user_name"] == "NGO Helper"
        assert updates[0]["user_email"] == "ngo@example.com"
        assert updates[0]["user_role"] == "Secondary"
    
    def test_get_progress_updates_isolated_by_problem(self, test_db, sample_users):
        """Test that progress updates are isolated by problem."""
        # Create two problems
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
        
        # Add updates to problem1
        add_progress_update(
            problem_id=problem1,
            user_id=sample_users["volunteer"],
            update_text="Update for problem 1",
            db_path=test_db
        )
        
        # Add updates to problem2
        add_progress_update(
            problem_id=problem2,
            user_id=sample_users["volunteer"],
            update_text="Update for problem 2",
            db_path=test_db
        )
        
        # Verify isolation
        updates1 = get_progress_updates(problem_id=problem1, db_path=test_db)
        updates2 = get_progress_updates(problem_id=problem2, db_path=test_db)
        
        assert len(updates1) == 1
        assert len(updates2) == 1
        assert updates1[0]["update_text"] == "Update for problem 1"
        assert updates2[0]["update_text"] == "Update for problem 2"
    
    def test_add_progress_update_with_long_text(self, test_db, sample_problem, sample_users):
        """Test adding a progress update with long text."""
        long_text = "This is a very long progress update. " * 50
        
        update_id = add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text=long_text,
            db_path=test_db
        )
        
        assert update_id > 0
        
        updates = get_progress_updates(problem_id=sample_problem, db_path=test_db)
        assert len(updates) == 1
        assert updates[0]["update_text"] == long_text
    
    def test_add_progress_update_with_special_characters(self, test_db, sample_problem, sample_users):
        """Test adding a progress update with special characters."""
        special_text = "Update with special chars: @#$%^&*()[]{}|\\;:'\",.<>?/`~"
        
        update_id = add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text=special_text,
            db_path=test_db
        )
        
        assert update_id > 0
        
        updates = get_progress_updates(problem_id=sample_problem, db_path=test_db)
        assert len(updates) == 1
        assert updates[0]["update_text"] == special_text


class TestIntegration:
    """Integration tests for progress update operations."""
    
    def test_complete_timeline_workflow(self, test_db, sample_problem, sample_users):
        """Test a complete timeline workflow with multiple stakeholders."""
        # Primary user submits problem (already done in fixture)
        
        # Volunteer claims participation and adds update
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="Claimed participation and started assessment",
            db_path=test_db
        )
        
        # NGO joins and adds update
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            update_text="NGO joined to coordinate funding",
            db_path=test_db
        )
        
        # Volunteer adds progress
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            update_text="Completed site assessment",
            db_path=test_db
        )
        
        # NGO submits proposal
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            update_text="Submitted funding proposal",
            db_path=test_db
        )
        
        # CSR approves funding
        add_progress_update(
            problem_id=sample_problem,
            user_id=sample_users["csr"],
            update_text="Approved funding for $5000",
            db_path=test_db
        )
        
        # Retrieve complete timeline
        updates = get_progress_updates(problem_id=sample_problem, db_path=test_db)
        
        assert len(updates) == 5
        
        # Verify chronological order
        assert "Claimed participation" in updates[0]["update_text"]
        assert "NGO joined" in updates[1]["update_text"]
        assert "Completed site assessment" in updates[2]["update_text"]
        assert "Submitted funding proposal" in updates[3]["update_text"]
        assert "Approved funding" in updates[4]["update_text"]
        
        # Verify different users
        user_ids = [u["user_id"] for u in updates]
        assert sample_users["volunteer"] in user_ids
        assert sample_users["ngo"] in user_ids
        assert sample_users["csr"] in user_ids
    
    def test_multiple_problems_with_updates(self, test_db, sample_users):
        """Test multiple problems each with their own progress updates."""
        # Create three problems
        problem1 = create_problem(
            user_id=sample_users["primary"],
            original_text="Water supply issue",
            translated_text="Water supply issue",
            db_path=test_db
        )
        
        problem2 = create_problem(
            user_id=sample_users["primary"],
            original_text="Road repair needed",
            translated_text="Road repair needed",
            db_path=test_db
        )
        
        problem3 = create_problem(
            user_id=sample_users["primary"],
            original_text="School renovation",
            translated_text="School renovation",
            db_path=test_db
        )
        
        # Add updates to each problem
        add_progress_update(problem1, sample_users["volunteer"], "Water: Update 1", test_db)
        add_progress_update(problem1, sample_users["volunteer"], "Water: Update 2", test_db)
        
        add_progress_update(problem2, sample_users["ngo"], "Road: Update 1", test_db)
        add_progress_update(problem2, sample_users["volunteer"], "Road: Update 2", test_db)
        add_progress_update(problem2, sample_users["ngo"], "Road: Update 3", test_db)
        
        add_progress_update(problem3, sample_users["volunteer"], "School: Update 1", test_db)
        
        # Verify each problem has correct updates
        updates1 = get_progress_updates(problem1, test_db)
        updates2 = get_progress_updates(problem2, test_db)
        updates3 = get_progress_updates(problem3, test_db)
        
        assert len(updates1) == 2
        assert len(updates2) == 3
        assert len(updates3) == 1
        
        assert all("Water" in u["update_text"] for u in updates1)
        assert all("Road" in u["update_text"] for u in updates2)
        assert all("School" in u["update_text"] for u in updates3)
