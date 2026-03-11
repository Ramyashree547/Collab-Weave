"""
Unit tests for collaboration and participation query operations.

Tests the four functions added in task 3.3:
- create_collaboration_plan()
- get_collaboration_plan()
- create_participation()
- get_participants()

Requirements: 3.4, 5.4
"""

import json
import os
import sqlite3
import tempfile
import pytest
from database.schema import create_tables
from database.queries import (
    create_user,
    create_problem,
    create_collaboration_plan,
    get_collaboration_plan,
    create_participation,
    get_participants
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
    
    return {
        "primary": primary_user_id,
        "volunteer": volunteer_id,
        "ngo": ngo_id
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


class TestCollaborationPlanOperations:
    """Test collaboration plan creation and retrieval."""
    
    def test_create_collaboration_plan_success(self, test_db, sample_problem):
        """Test creating a collaboration plan successfully."""
        plan_data = json.dumps({
            "problem_type": "Infrastructure",
            "urgency": "High",
            "affected_stakeholders": ["Community", "Local Government"],
            "required_actions": ["Assess water source", "Install pipes"],
            "dependencies": ["Funding approval"],
            "action_phases": [
                {
                    "phase": "Assessment",
                    "description": "Evaluate current water infrastructure",
                    "suggested_actors": ["Engineers", "Volunteers"]
                }
            ],
            "suggested_roles": {
                "volunteers": ["Site survey", "Community outreach"],
                "ngo": ["Project management", "Funding coordination"],
                "csr": ["Financial support"]
            },
            "coordination_sequence": ["Form team", "Assess site", "Plan installation"],
            "checkpoints": ["Initial assessment complete", "Funding secured"]
        })
        
        plan_id = create_collaboration_plan(
            problem_id=sample_problem,
            plan_data=plan_data,
            db_path=test_db
        )
        
        assert plan_id > 0
    
    def test_get_collaboration_plan_success(self, test_db, sample_problem):
        """Test retrieving a collaboration plan successfully."""
        plan_data = json.dumps({
            "problem_type": "Infrastructure",
            "urgency": "High"
        })
        
        create_collaboration_plan(
            problem_id=sample_problem,
            plan_data=plan_data,
            db_path=test_db
        )
        
        retrieved_plan = get_collaboration_plan(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        assert retrieved_plan is not None
        assert retrieved_plan["problem_id"] == sample_problem
        assert retrieved_plan["plan_data"] == plan_data
        assert "created_at" in retrieved_plan
    
    def test_get_collaboration_plan_not_found(self, test_db):
        """Test retrieving a non-existent collaboration plan."""
        retrieved_plan = get_collaboration_plan(
            problem_id=99999,
            db_path=test_db
        )
        
        assert retrieved_plan is None
    
    def test_create_duplicate_collaboration_plan_fails(self, test_db, sample_problem):
        """Test that creating a duplicate plan for the same problem fails."""
        plan_data = json.dumps({"problem_type": "Infrastructure"})
        
        create_collaboration_plan(
            problem_id=sample_problem,
            plan_data=plan_data,
            db_path=test_db
        )
        
        # Attempting to create another plan for the same problem should fail
        with pytest.raises(sqlite3.IntegrityError):
            create_collaboration_plan(
                problem_id=sample_problem,
                plan_data=plan_data,
                db_path=test_db
            )
    
    def test_create_collaboration_plan_invalid_problem_id(self, test_db):
        """Test that creating a plan with invalid problem_id fails."""
        plan_data = json.dumps({"problem_type": "Infrastructure"})
        
        with pytest.raises(sqlite3.IntegrityError):
            create_collaboration_plan(
                problem_id=99999,
                plan_data=plan_data,
                db_path=test_db
            )


class TestParticipationOperations:
    """Test participation creation and retrieval."""
    
    def test_create_participation_volunteer(self, test_db, sample_problem, sample_users):
        """Test creating a volunteer participation record."""
        participation_id = create_participation(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            role="Volunteer",
            db_path=test_db
        )
        
        assert participation_id > 0
    
    def test_create_participation_ngo(self, test_db, sample_problem, sample_users):
        """Test creating an NGO participation record."""
        participation_id = create_participation(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            role="NGO",
            db_path=test_db
        )
        
        assert participation_id > 0
    
    def test_get_participants_empty(self, test_db, sample_problem):
        """Test retrieving participants when none exist."""
        participants = get_participants(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        assert participants == []
    
    def test_get_participants_single(self, test_db, sample_problem, sample_users):
        """Test retrieving a single participant."""
        create_participation(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            role="Volunteer",
            db_path=test_db
        )
        
        participants = get_participants(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        assert len(participants) == 1
        assert participants[0]["user_id"] == sample_users["volunteer"]
        assert participants[0]["role"] == "Volunteer"
        assert participants[0]["user_name"] == "Jane Volunteer"
        assert participants[0]["user_email"] == "jane@example.com"
        assert "joined_at" in participants[0]
    
    def test_get_participants_multiple(self, test_db, sample_problem, sample_users):
        """Test retrieving multiple participants."""
        create_participation(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            role="Volunteer",
            db_path=test_db
        )
        
        create_participation(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            role="NGO",
            db_path=test_db
        )
        
        participants = get_participants(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        assert len(participants) == 2
        
        # Verify both participants are present
        user_ids = [p["user_id"] for p in participants]
        assert sample_users["volunteer"] in user_ids
        assert sample_users["ngo"] in user_ids
    
    def test_create_duplicate_participation_fails(self, test_db, sample_problem, sample_users):
        """Test that a user cannot participate in the same problem twice."""
        create_participation(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            role="Volunteer",
            db_path=test_db
        )
        
        # Attempting to create duplicate participation should fail
        with pytest.raises(sqlite3.IntegrityError):
            create_participation(
                problem_id=sample_problem,
                user_id=sample_users["volunteer"],
                role="Volunteer",
                db_path=test_db
            )
    
    def test_create_participation_invalid_problem_id(self, test_db, sample_users):
        """Test that creating participation with invalid problem_id fails."""
        with pytest.raises(sqlite3.IntegrityError):
            create_participation(
                problem_id=99999,
                user_id=sample_users["volunteer"],
                role="Volunteer",
                db_path=test_db
            )
    
    def test_create_participation_invalid_user_id(self, test_db, sample_problem):
        """Test that creating participation with invalid user_id fails."""
        with pytest.raises(sqlite3.IntegrityError):
            create_participation(
                problem_id=sample_problem,
                user_id=99999,
                role="Volunteer",
                db_path=test_db
            )
    
    def test_get_participants_ordered_by_join_time(self, test_db, sample_problem, sample_users):
        """Test that participants are returned in order of joining."""
        # Create participations in specific order
        create_participation(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            role="Volunteer",
            db_path=test_db
        )
        
        create_participation(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            role="NGO",
            db_path=test_db
        )
        
        participants = get_participants(
            problem_id=sample_problem,
            db_path=test_db
        )
        
        # First participant should be the volunteer (joined first)
        assert participants[0]["user_id"] == sample_users["volunteer"]
        assert participants[1]["user_id"] == sample_users["ngo"]


class TestIntegration:
    """Integration tests for collaboration and participation operations."""
    
    def test_complete_workflow(self, test_db, sample_problem, sample_users):
        """Test a complete workflow: create plan, add participants, retrieve all."""
        # Create collaboration plan
        plan_data = json.dumps({
            "problem_type": "Infrastructure",
            "urgency": "High",
            "action_phases": [{"phase": "Assessment", "description": "Evaluate"}]
        })
        
        create_collaboration_plan(
            problem_id=sample_problem,
            plan_data=plan_data,
            db_path=test_db
        )
        
        # Add participants
        create_participation(
            problem_id=sample_problem,
            user_id=sample_users["volunteer"],
            role="Volunteer",
            db_path=test_db
        )
        
        create_participation(
            problem_id=sample_problem,
            user_id=sample_users["ngo"],
            role="NGO",
            db_path=test_db
        )
        
        # Retrieve and verify
        plan = get_collaboration_plan(problem_id=sample_problem, db_path=test_db)
        participants = get_participants(problem_id=sample_problem, db_path=test_db)
        
        assert plan is not None
        assert len(participants) == 2
        assert plan["problem_id"] == sample_problem
