"""
Property-based tests for the ProblemService class.

Tests the correctness properties related to problem submission, persistence,
AI analysis integration, and user problem isolation.

Requirements: 2.6, 3.1, 3.4, 4.1, 4.2, 4.3, 4.4, 4.5
"""

import pytest
import json
import os
import tempfile
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from database.schema import create_tables
from database import queries
from services.problem_service import ProblemService


# Test database setup
@pytest.fixture
def test_db():
    """Create a temporary test database."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(path)
    yield path
    os.unlink(path)


@pytest.fixture
def problem_service(test_db):
    """Create a ProblemService instance with test database."""
    return ProblemService(db_path=test_db, use_mock_ai=True)


# Helper to create temporary database for property tests
def create_temp_db():
    """Create a temporary test database and return path."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    create_tables(path)
    return path


# Strategy for generating valid user data
def create_test_user(db_path, name="Test User", email=None, role="Primary"):
    """Helper to create a test user and return user_id."""
    if email is None:
        import random
        email = f"user{random.randint(1000, 9999)}@test.com"
    
    user_id = queries.create_user(
        name=name,
        email=email,
        password="hashed_password",
        role=role,
        db_path=db_path
    )
    return user_id


# Feature: collaboration-orchestration-platform, Property 7: Problem Submission Persistence
@given(
    original_text=st.text(min_size=1, max_size=500),
    translated_text=st.text(min_size=1, max_size=500)
)
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property_7_problem_submission_persistence(original_text, translated_text):
    """
    Property 7: Problem Submission Persistence
    
    For any problem submission with original and translated text, the system 
    should store both versions in the database linked to the submitting user.
    
    Validates: Requirements 2.6
    """
    # Filter out whitespace-only inputs
    assume(original_text.strip() and translated_text.strip())
    
    # Arrange
    test_db = create_temp_db()
    try:
        service = ProblemService(db_path=test_db, use_mock_ai=True)
        user_id = create_test_user(test_db)
        
        # Act
        success, problem_id, message = service.submit_problem(
            user_id=user_id,
            original_text=original_text,
            translated_text=translated_text
        )
        
        # Assert
        assert success is True, f"Problem submission failed: {message}"
        assert problem_id is not None, "Problem ID should not be None"
        
        # Verify persistence by retrieving the problem
        problems = queries.get_problems_by_user(user_id, db_path=test_db)
        assert len(problems) == 1, "Should have exactly one problem"
        
        problem = problems[0]
        assert problem["original_text"] == original_text, "Original text should match"
        assert problem["translated_text"] == translated_text, "Translated text should match"
        assert problem["user_id"] == user_id, "User ID should match"
        assert problem["status"] == "Reported", "Initial status should be Reported"
    finally:
        os.unlink(test_db)


# Feature: collaboration-orchestration-platform, Property 9: AI Analysis Triggers on Problem Submission
@given(
    problem_text=st.text(min_size=1, max_size=500)
)
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property_9_ai_analysis_triggers_on_submission(problem_text):
    """
    Property 9: AI Analysis Triggers on Problem Submission
    
    For any problem submission, the system should invoke the AI engine 
    to generate a collaboration plan.
    
    Validates: Requirements 3.1
    """
    # Filter out whitespace-only inputs
    assume(problem_text.strip())
    
    # Arrange
    test_db = create_temp_db()
    try:
        service = ProblemService(db_path=test_db, use_mock_ai=True)
        user_id = create_test_user(test_db)
        
        # Act
        success, problem_id, message = service.submit_problem(
            user_id=user_id,
            original_text=problem_text,
            translated_text=problem_text
        )
        
        # Assert
        assert success is True, f"Problem submission failed: {message}"
        assert problem_id is not None
        
        # Verify that a collaboration plan was created
        plan_record = queries.get_collaboration_plan(problem_id, db_path=test_db)
        assert plan_record is not None, "Collaboration plan should be created"
        assert plan_record["problem_id"] == problem_id, "Plan should be linked to problem"
    finally:
        os.unlink(test_db)


# Feature: collaboration-orchestration-platform, Property 11: Collaboration Plan Persistence and Linkage
@given(
    problem_text=st.text(min_size=1, max_size=500)
)
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property_11_collaboration_plan_persistence_and_linkage(problem_text):
    """
    Property 11: Collaboration Plan Persistence and Linkage
    
    For any generated collaboration plan, the plan should be stored in the 
    database and correctly linked to its problem report via problem_id.
    
    Validates: Requirements 3.4
    """
    # Filter out whitespace-only inputs
    assume(problem_text.strip())
    
    # Arrange
    test_db = create_temp_db()
    try:
        service = ProblemService(db_path=test_db, use_mock_ai=True)
        user_id = create_test_user(test_db)
        
        # Act
        success, problem_id, message = service.submit_problem(
            user_id=user_id,
            original_text=problem_text,
            translated_text=problem_text
        )
        
        # Assert
        assert success is True
        assert problem_id is not None
        
        # Verify plan persistence and linkage
        plan_record = queries.get_collaboration_plan(problem_id, db_path=test_db)
        assert plan_record is not None, "Plan should be persisted"
        assert plan_record["problem_id"] == problem_id, "Plan should be linked to correct problem"
        
        # Verify plan data is valid JSON
        plan_data = json.loads(plan_record["plan_data"])
        assert isinstance(plan_data, dict), "Plan data should be a dictionary"
        
        # Verify required fields exist
        required_fields = [
            "problem_type", "urgency", "affected_stakeholders",
            "required_actions", "dependencies", "action_phases",
            "suggested_roles", "coordination_sequence", "checkpoints"
        ]
        for field in required_fields:
            assert field in plan_data, f"Plan should contain {field}"
    finally:
        os.unlink(test_db)


# Feature: collaboration-orchestration-platform, Property 13: User Problem Isolation
@given(
    num_users=st.integers(min_value=2, max_value=5),
    problems_per_user=st.integers(min_value=1, max_value=3)
)
@settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property_13_user_problem_isolation(num_users, problems_per_user):
    """
    Property 13: User Problem Isolation
    
    For any user querying their problems, the results should only include 
    problems submitted by that user and no problems from other users.
    
    Validates: Requirements 4.1
    """
    # Arrange
    test_db = create_temp_db()
    try:
        service = ProblemService(db_path=test_db, use_mock_ai=True)
        
        # Create multiple users and their problems
        user_problems = {}
        for i in range(num_users):
            user_id = create_test_user(test_db, email=f"user{i}@test.com")
            user_problems[user_id] = []
            
            for j in range(problems_per_user):
                success, problem_id, _ = service.submit_problem(
                    user_id=user_id,
                    original_text=f"Problem {j} from user {i}",
                    translated_text=f"Problem {j} from user {i}"
                )
                if success:
                    user_problems[user_id].append(problem_id)
        
        # Act & Assert - verify each user only sees their own problems
        for user_id, expected_problem_ids in user_problems.items():
            retrieved_problems = service.get_user_problems(user_id)
            retrieved_ids = [p["id"] for p in retrieved_problems]
            
            # Should have exactly the expected number of problems
            assert len(retrieved_ids) == len(expected_problem_ids), \
                f"User {user_id} should have {len(expected_problem_ids)} problems"
            
            # All retrieved problems should belong to this user
            for problem in retrieved_problems:
                assert problem["user_id"] == user_id, \
                    f"Problem {problem['id']} should belong to user {user_id}"
            
            # Should not see problems from other users
            for other_user_id, other_problem_ids in user_problems.items():
                if other_user_id != user_id:
                    for other_problem_id in other_problem_ids:
                        assert other_problem_id not in retrieved_ids, \
                            f"User {user_id} should not see problem {other_problem_id} from user {other_user_id}"
    finally:
        os.unlink(test_db)


# Feature: collaboration-orchestration-platform, Property 14: Problem Data Completeness
@given(
    problem_text=st.text(min_size=1, max_size=500)
)
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property_14_problem_data_completeness(problem_text):
    """
    Property 14: Problem Data Completeness
    
    For any problem retrieved from the database, the record should include 
    status, participant information, and progress updates.
    
    Validates: Requirements 4.2, 4.3, 4.4, 4.5
    """
    # Filter out whitespace-only inputs
    assume(problem_text.strip())
    
    # Arrange
    test_db = create_temp_db()
    try:
        service = ProblemService(db_path=test_db, use_mock_ai=True)
        user_id = create_test_user(test_db)
        
        # Act - submit problem
        success, problem_id, _ = service.submit_problem(
            user_id=user_id,
            original_text=problem_text,
            translated_text=problem_text
        )
        
        assert success is True
        assert problem_id is not None
        
        # Retrieve problem details
        problem_details = service.get_problem_details(problem_id)
        
        # Assert - verify completeness
        assert problem_details is not None, "Problem details should be retrievable"
        
        # Check required fields
        assert "status" in problem_details, "Should include status"
        assert "participants" in problem_details, "Should include participants list"
        assert "progress_updates" in problem_details, "Should include progress updates"
        assert "collaboration_plan" in problem_details, "Should include collaboration plan"
        
        # Verify data types
        assert isinstance(problem_details["status"], str), "Status should be a string"
        assert isinstance(problem_details["participants"], list), "Participants should be a list"
        assert isinstance(problem_details["progress_updates"], list), "Updates should be a list"
        
        # Verify status is valid
        valid_statuses = ["Reported", "Coordinating", "Fund Requested", "Funded", "Resolved"]
        assert problem_details["status"] in valid_statuses, "Status should be valid"
        
        # Verify collaboration plan structure
        if problem_details["collaboration_plan"]:
            plan = problem_details["collaboration_plan"]
            assert isinstance(plan, dict), "Plan should be a dictionary"
            assert "problem_type" in plan, "Plan should have problem_type"
            assert "urgency" in plan, "Plan should have urgency"
    finally:
        os.unlink(test_db)


# Additional edge case tests
def test_empty_text_rejection(test_db):
    """Test that empty text is rejected."""
    service = ProblemService(db_path=test_db, use_mock_ai=True)
    user_id = create_test_user(test_db)
    
    # Test empty original text
    success, problem_id, message = service.submit_problem(
        user_id=user_id,
        original_text="",
        translated_text="Some text"
    )
    assert success is False, "Should reject empty original text"
    assert problem_id is None
    
    # Test empty translated text
    success, problem_id, message = service.submit_problem(
        user_id=user_id,
        original_text="Some text",
        translated_text=""
    )
    assert success is False, "Should reject empty translated text"
    assert problem_id is None


def test_whitespace_only_rejection(test_db):
    """Test that whitespace-only text is rejected."""
    service = ProblemService(db_path=test_db, use_mock_ai=True)
    user_id = create_test_user(test_db)
    
    success, problem_id, message = service.submit_problem(
        user_id=user_id,
        original_text="   \n\t  ",
        translated_text="Some text"
    )
    assert success is False, "Should reject whitespace-only text"


def test_status_update(test_db):
    """Test problem status update functionality."""
    service = ProblemService(db_path=test_db, use_mock_ai=True)
    user_id = create_test_user(test_db)
    
    # Submit problem
    success, problem_id, _ = service.submit_problem(
        user_id=user_id,
        original_text="Test problem",
        translated_text="Test problem"
    )
    assert success is True
    
    # Update status
    success, message = service.update_status(problem_id, "Coordinating")
    assert success is True, f"Status update failed: {message}"
    
    # Verify status was updated
    problem_details = service.get_problem_details(problem_id)
    assert problem_details["status"] == "Coordinating"


def test_invalid_status_rejection(test_db):
    """Test that invalid status values are rejected."""
    service = ProblemService(db_path=test_db, use_mock_ai=True)
    user_id = create_test_user(test_db)
    
    # Submit problem
    success, problem_id, _ = service.submit_problem(
        user_id=user_id,
        original_text="Test problem",
        translated_text="Test problem"
    )
    assert success is True
    
    # Try invalid status
    success, message = service.update_status(problem_id, "InvalidStatus")
    assert success is False, "Should reject invalid status"
