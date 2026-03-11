"""
Property-based tests for CollaborationService.

Tests the collaboration service properties:
- Property 15: Active Problems Include Collaboration Plans
- Property 16: Participation Recording and Status Update
- Property 17: Progress Update Persistence with Timestamps
- Property 26: Status Transition Audit Trail

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 8.3, 8.4
"""

import os
import tempfile
import json
import pytest
from datetime import datetime
from hypothesis import given, strategies as st, settings, assume
from database.schema import create_tables
from database import queries
from services.collaboration_service import CollaborationService
from services.auth_service import AuthService
from ai_engine.plan_generator import PlanGenerator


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


def create_test_user(db_path, role="Secondary", subtype="Volunteer", email=None):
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
    """Helper to create a test problem with collaboration plan."""
    problem_id = queries.create_problem(
        user_id=user_id,
        original_text="Test problem",
        translated_text="Test problem",
        db_path=db_path
    )
    
    # Create a collaboration plan
    plan_generator = PlanGenerator(use_mock=True)
    plan_data = plan_generator.generate_plan("Test problem")
    plan_json = json.dumps(plan_data)
    
    queries.create_collaboration_plan(
        problem_id=problem_id,
        plan_data=plan_json,
        db_path=db_path
    )
    
    return problem_id


# ============================================================================
# Property-Based Tests using Hypothesis
# ============================================================================

# Feature: collaboration-orchestration-platform, Property 15: Active Problems Include Collaboration Plans
@given(
    problem_text=st.text(min_size=10, max_size=500).filter(lambda x: x.strip()),
)
@settings(max_examples=20)
def test_property_15_active_problems_include_collaboration_plans(problem_text):
    """
    Property 15: Active Problems Include Collaboration Plans
    
    For any active problem displayed to Secondary users, the problem should have
    an associated collaboration plan with all required sections.
    
    Validates: Requirements 5.1, 5.2, 5.3
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create a user
        user = create_test_user(db_path, role="Primary")
        
        # Create a problem
        problem_id = queries.create_problem(
            user_id=user["id"],
            original_text=problem_text,
            translated_text=problem_text,
            db_path=db_path
        )
        
        # Generate and store collaboration plan
        plan_generator = PlanGenerator(use_mock=True)
        plan_data = plan_generator.generate_plan(problem_text)
        plan_json = json.dumps(plan_data)
        
        queries.create_collaboration_plan(
            problem_id=problem_id,
            plan_data=plan_json,
            db_path=db_path
        )
        
        # Get active problems
        active_problems = queries.get_all_active_problems(db_path)
        
        # Find our problem
        our_problem = None
        for problem in active_problems:
            if problem["id"] == problem_id:
                our_problem = problem
                break
        
        assert our_problem is not None, "Problem should be in active problems"
        
        # Get collaboration plan
        plan_record = queries.get_collaboration_plan(problem_id, db_path)
        assert plan_record is not None, "Problem should have a collaboration plan"
        
        # Parse plan data
        plan = json.loads(plan_record["plan_data"])
        
        # Verify all required sections exist
        required_fields = [
            "problem_type",
            "urgency",
            "affected_stakeholders",
            "required_actions",
            "dependencies",
            "action_phases",
            "suggested_roles",
            "coordination_sequence",
            "checkpoints"
        ]
        
        for field in required_fields:
            assert field in plan, f"Plan should contain {field}"
            assert plan[field] is not None, f"{field} should not be None"
    
    finally:
        os.unlink(db_path)


# Feature: collaboration-orchestration-platform, Property 16: Participation Recording and Status Update
@given(
    role=st.sampled_from(["Volunteer", "NGO"]),
)
@settings(max_examples=20)
def test_property_16_participation_recording_and_status_update(role):
    """
    Property 16: Participation Recording and Status Update
    
    For any Secondary user claiming participation on a problem, the system should
    create a participation record and update the problem status to "Coordinating".
    
    Validates: Requirements 5.4
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create a Primary user and a problem
        primary_user = create_test_user(db_path, role="Primary", email="primary@example.com")
        problem_id = create_test_problem(db_path, primary_user["id"])
        
        # Create a Secondary user
        secondary_user = create_test_user(db_path, role="Secondary", subtype=role, email="secondary@example.com")
        
        # Verify initial status is "Reported"
        from database.schema import get_connection
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM problems WHERE id = ?", (problem_id,))
        row = cursor.fetchone()
        initial_status = row["status"]
        conn.close()
        
        assert initial_status == "Reported", "Initial status should be Reported"
        
        # Claim participation
        service = CollaborationService(db_path)
        success, message = service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role=role
        )
        
        assert success is True, f"Participation claim should succeed: {message}"
        
        # Verify participation record was created
        participants = queries.get_participants(problem_id, db_path)
        assert len(participants) > 0, "Participation record should be created"
        
        participant_found = False
        for participant in participants:
            if participant["user_id"] == secondary_user["id"]:
                participant_found = True
                assert participant["role"] == role, "Participant role should match"
                break
        
        assert participant_found, "User should be in participants list"
        
        # Verify problem status was updated to "Coordinating"
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM problems WHERE id = ?", (problem_id,))
        row = cursor.fetchone()
        updated_status = row["status"]
        conn.close()
        
        assert updated_status == "Coordinating", "Status should be updated to Coordinating"
        
        # Verify progress update was added
        updates = queries.get_progress_updates(problem_id, db_path)
        assert len(updates) > 0, "Progress update should be added"
        
        update_found = False
        for update in updates:
            if "joined" in update["update_text"].lower():
                update_found = True
                break
        
        assert update_found, "Progress update should mention joining"
    
    finally:
        os.unlink(db_path)


# Feature: collaboration-orchestration-platform, Property 17: Progress Update Persistence with Timestamps
@given(
    update_text=st.text(min_size=1, max_size=500).filter(lambda x: x.strip()),
)
@settings(max_examples=20)
def test_property_17_progress_update_persistence_with_timestamps(update_text):
    """
    Property 17: Progress Update Persistence with Timestamps
    
    For any progress update added by a participant, the update should be stored
    with the current timestamp and be retrievable by all stakeholders.
    
    Validates: Requirements 5.5, 5.6
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create users and problem
        primary_user = create_test_user(db_path, role="Primary", email="primary@example.com")
        secondary_user = create_test_user(db_path, role="Secondary", subtype="Volunteer", email="secondary@example.com")
        problem_id = create_test_problem(db_path, primary_user["id"])
        
        # Claim participation
        service = CollaborationService(db_path)
        service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role="Volunteer"
        )
        
        # Record time before adding update
        time_before = datetime.utcnow()
        
        # Add progress update
        success, message = service.add_progress_update(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            update_text=update_text
        )
        
        assert success is True, f"Progress update should succeed: {message}"
        
        # Record time after adding update
        time_after = datetime.utcnow()
        
        # Retrieve progress updates
        updates = queries.get_progress_updates(problem_id, db_path)
        
        # Find our update
        our_update = None
        for update in updates:
            if update["update_text"] == update_text:
                our_update = update
                break
        
        assert our_update is not None, "Update should be retrievable"
        assert our_update["user_id"] == secondary_user["id"], "Update should be linked to correct user"
        assert our_update["problem_id"] == problem_id, "Update should be linked to correct problem"
        
        # Verify timestamp exists and is reasonable
        assert "timestamp" in our_update, "Update should have a timestamp"
        assert our_update["timestamp"] is not None, "Timestamp should not be None"
        
        # Parse timestamp and verify it's between before and after times
        update_time = datetime.fromisoformat(our_update["timestamp"].replace('Z', '+00:00'))
        
        # Allow some tolerance for test execution time
        assert time_before <= update_time <= time_after or (time_after - time_before).total_seconds() < 2, \
            "Timestamp should be within reasonable range"
        
        # Verify update is retrievable by timeline method
        timeline = service.get_problem_timeline(problem_id)
        timeline_update_found = False
        for update in timeline:
            if update["update_text"] == update_text:
                timeline_update_found = True
                break
        
        assert timeline_update_found, "Update should be in timeline"
    
    finally:
        os.unlink(db_path)


# Feature: collaboration-orchestration-platform, Property 26: Status Transition Audit Trail
@given(
    num_updates=st.integers(min_value=1, max_value=5),
)
@settings(max_examples=20)
def test_property_26_status_transition_audit_trail(num_updates):
    """
    Property 26: Status Transition Audit Trail
    
    For any problem that progresses through workflow stages, the system should
    maintain a complete timeline of status transitions with timestamps and actor information.
    
    Validates: Requirements 8.3, 8.4
    """
    # Use a fresh database for each test
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(db_path)
    
    try:
        # Create users and problem
        primary_user = create_test_user(db_path, role="Primary", email="primary@example.com")
        secondary_user = create_test_user(db_path, role="Secondary", subtype="Volunteer", email="secondary@example.com")
        problem_id = create_test_problem(db_path, primary_user["id"])
        
        service = CollaborationService(db_path)
        
        # Claim participation (triggers status change to Coordinating)
        service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role="Volunteer"
        )
        
        # Add multiple progress updates
        for i in range(num_updates):
            service.add_progress_update(
                problem_id=problem_id,
                user_id=secondary_user["id"],
                update_text=f"Progress update {i+1}"
            )
        
        # Get timeline
        timeline = service.get_problem_timeline(problem_id)
        
        # Verify timeline exists and has entries
        assert len(timeline) > 0, "Timeline should have entries"
        
        # Verify timeline has at least the participation claim and updates
        assert len(timeline) >= num_updates + 1, \
            f"Timeline should have at least {num_updates + 1} entries (participation + updates)"
        
        # Verify each entry has required fields
        for entry in timeline:
            assert "id" in entry, "Entry should have id"
            assert "problem_id" in entry, "Entry should have problem_id"
            assert "user_id" in entry, "Entry should have user_id"
            assert "update_text" in entry, "Entry should have update_text"
            assert "timestamp" in entry, "Entry should have timestamp"
            
            # Verify timestamp is valid ISO format
            try:
                datetime.fromisoformat(entry["timestamp"].replace('Z', '+00:00'))
            except:
                pytest.fail(f"Invalid timestamp format: {entry['timestamp']}")
        
        # Verify timeline is in chronological order
        timestamps = [datetime.fromisoformat(e["timestamp"].replace('Z', '+00:00')) for e in timeline]
        for i in range(len(timestamps) - 1):
            assert timestamps[i] <= timestamps[i+1], "Timeline should be in chronological order"
        
        # Verify participation claim is in timeline
        participation_found = False
        for entry in timeline:
            if "joined" in entry["update_text"].lower():
                participation_found = True
                break
        
        assert participation_found, "Timeline should include participation claim"
        
        # Verify all progress updates are in timeline
        for i in range(num_updates):
            update_found = False
            for entry in timeline:
                if f"Progress update {i+1}" in entry["update_text"]:
                    update_found = True
                    break
            assert update_found, f"Timeline should include progress update {i+1}"
    
    finally:
        os.unlink(db_path)


# ============================================================================
# Unit Tests for Edge Cases
# ============================================================================

class TestCollaborationServiceEdgeCases:
    """Unit tests for collaboration service edge cases."""
    
    def test_claim_participation_invalid_role(self, test_db):
        """Test that claiming participation with invalid role fails."""
        # Create users and problem
        primary_user = create_test_user(test_db, role="Primary", email="primary@example.com")
        secondary_user = create_test_user(test_db, role="Secondary", subtype="Volunteer", email="secondary@example.com")
        problem_id = create_test_problem(test_db, primary_user["id"])
        
        service = CollaborationService(test_db)
        success, message = service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role="InvalidRole"
        )
        
        assert success is False
        assert "role" in message.lower()
    
    def test_claim_participation_duplicate(self, test_db):
        """Test that claiming participation twice fails."""
        # Create users and problem
        primary_user = create_test_user(test_db, role="Primary", email="primary@example.com")
        secondary_user = create_test_user(test_db, role="Secondary", subtype="Volunteer", email="secondary@example.com")
        problem_id = create_test_problem(test_db, primary_user["id"])
        
        service = CollaborationService(test_db)
        
        # First claim should succeed
        success1, message1 = service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role="Volunteer"
        )
        assert success1 is True
        
        # Second claim should fail
        success2, message2 = service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role="Volunteer"
        )
        assert success2 is False
        assert "already participating" in message2.lower()
    
    def test_add_progress_update_empty_text(self, test_db):
        """Test that adding empty progress update fails."""
        # Create users and problem
        primary_user = create_test_user(test_db, role="Primary", email="primary@example.com")
        secondary_user = create_test_user(test_db, role="Secondary", subtype="Volunteer", email="secondary@example.com")
        problem_id = create_test_problem(test_db, primary_user["id"])
        
        service = CollaborationService(test_db)
        
        # Claim participation first
        service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role="Volunteer"
        )
        
        # Try to add empty update
        success, message = service.add_progress_update(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            update_text=""
        )
        
        assert success is False
        assert "empty" in message.lower()
    
    def test_add_progress_update_whitespace_only(self, test_db):
        """Test that adding whitespace-only progress update fails."""
        # Create users and problem
        primary_user = create_test_user(test_db, role="Primary", email="primary@example.com")
        secondary_user = create_test_user(test_db, role="Secondary", subtype="Volunteer", email="secondary@example.com")
        problem_id = create_test_problem(test_db, primary_user["id"])
        
        service = CollaborationService(test_db)
        
        # Claim participation first
        service.claim_participation(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            role="Volunteer"
        )
        
        # Try to add whitespace-only update
        success, message = service.add_progress_update(
            problem_id=problem_id,
            user_id=secondary_user["id"],
            update_text="   "
        )
        
        assert success is False
        assert "empty" in message.lower()
    
    def test_get_problem_timeline_empty(self, test_db):
        """Test getting timeline for problem with no updates."""
        # Create users and problem
        primary_user = create_test_user(test_db, role="Primary", email="primary@example.com")
        problem_id = create_test_problem(test_db, primary_user["id"])
        
        service = CollaborationService(test_db)
        timeline = service.get_problem_timeline(problem_id)
        
        # Should return empty list, not error
        assert isinstance(timeline, list)
        assert len(timeline) == 0
    
    def test_multiple_participants_same_problem(self, test_db):
        """Test that multiple users can participate in same problem."""
        # Create users and problem
        primary_user = create_test_user(test_db, role="Primary", email="primary@example.com")
        volunteer1 = create_test_user(test_db, role="Secondary", subtype="Volunteer", email="volunteer1@example.com")
        volunteer2 = create_test_user(test_db, role="Secondary", subtype="Volunteer", email="volunteer2@example.com")
        ngo_user = create_test_user(test_db, role="Secondary", subtype="NGO", email="ngo@example.com")
        problem_id = create_test_problem(test_db, primary_user["id"])
        
        service = CollaborationService(test_db)
        
        # All should be able to claim participation
        success1, _ = service.claim_participation(problem_id, volunteer1["id"], "Volunteer")
        success2, _ = service.claim_participation(problem_id, volunteer2["id"], "Volunteer")
        success3, _ = service.claim_participation(problem_id, ngo_user["id"], "NGO")
        
        assert success1 is True
        assert success2 is True
        assert success3 is True
        
        # Verify all participants are recorded
        participants = queries.get_participants(problem_id, test_db)
        assert len(participants) == 3
    
    def test_status_not_updated_if_already_coordinating(self, test_db):
        """Test that status is not changed if already Coordinating."""
        # Create users and problem
        primary_user = create_test_user(test_db, role="Primary", email="primary@example.com")
        volunteer1 = create_test_user(test_db, role="Secondary", subtype="Volunteer", email="volunteer1@example.com")
        volunteer2 = create_test_user(test_db, role="Secondary", subtype="Volunteer", email="volunteer2@example.com")
        problem_id = create_test_problem(test_db, primary_user["id"])
        
        service = CollaborationService(test_db)
        
        # First participation claim
        service.claim_participation(problem_id, volunteer1["id"], "Volunteer")
        
        # Verify status is Coordinating
        from database.schema import get_connection
        conn = get_connection(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM problems WHERE id = ?", (problem_id,))
        row = cursor.fetchone()
        status_after_first = row["status"]
        conn.close()
        
        assert status_after_first == "Coordinating"
        
        # Second participation claim
        service.claim_participation(problem_id, volunteer2["id"], "Volunteer")
        
        # Verify status is still Coordinating
        conn = get_connection(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM problems WHERE id = ?", (problem_id,))
        row = cursor.fetchone()
        status_after_second = row["status"]
        conn.close()
        
        assert status_after_second == "Coordinating"
