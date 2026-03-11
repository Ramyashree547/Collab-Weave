"""
Property-based tests for database operations.

Tests database referential integrity and error handling using Hypothesis.

Properties tested:
- Property 29: Referential Integrity Enforcement
- Property 30: Graceful Database Error Handling

Requirements: 9.4, 9.6
"""

import os
import tempfile
import sqlite3
import pytest
from contextlib import contextmanager
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from database.schema import create_tables, get_connection
from database.queries import (
    create_user,
    create_problem,
    create_collaboration_plan,
    create_participation,
    create_proposal,
    create_funding,
    add_progress_update
)


@contextmanager
def temp_database():
    """Context manager for creating a temporary test database."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    try:
        # Initialize the database schema
        create_tables(db_path)
        yield db_path
    finally:
        # Cleanup
        if os.path.exists(db_path):
            os.unlink(db_path)


# Strategy for generating valid user data
valid_user_strategy = st.fixed_dictionaries({
    'name': st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
    'email': st.emails(),
    'password': st.text(min_size=8, max_size=100),
    'role': st.sampled_from(['Primary', 'Secondary', 'Tertiary']),
    'subtype': st.none()
})


# Strategy for generating valid problem text
valid_text_strategy = st.text(min_size=1, max_size=1000).filter(lambda x: x.strip())


# Strategy for generating positive amounts
positive_amount_strategy = st.floats(min_value=0.01, max_value=1000000.0)


# Strategy for generating invalid foreign key IDs (non-existent)
invalid_id_strategy = st.integers(min_value=999999, max_value=9999999)


class TestReferentialIntegrityEnforcement:
    """
    Property 29: Referential Integrity Enforcement
    
    For any attempt to create a record with an invalid foreign key reference,
    the database operation should fail.
    
    Validates: Requirements 9.4
    """
    
    # Feature: collaboration-orchestration-platform, Property 29: Referential Integrity Enforcement
    @given(
        user_data=valid_user_strategy,
        invalid_user_id=invalid_id_strategy,
        problem_text=valid_text_strategy
    )
    @settings(max_examples=100)
    def test_problem_with_invalid_user_id_fails(self, user_data, invalid_user_id, problem_text):
        """Test that creating a problem with non-existent user_id fails."""
        # Ensure the invalid_user_id doesn't accidentally exist
        assume(invalid_user_id > 1000)
        
        with temp_database() as test_db:
            # Attempt to create problem with invalid user_id
            with pytest.raises(sqlite3.IntegrityError):
                create_problem(
                    user_id=invalid_user_id,
                    original_text=problem_text,
                    translated_text=problem_text,
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 29: Referential Integrity Enforcement
    @given(
        invalid_problem_id=invalid_id_strategy,
        plan_data=st.text(min_size=10, max_size=500)
    )
    @settings(max_examples=100)
    def test_collaboration_plan_with_invalid_problem_id_fails(self, invalid_problem_id, plan_data):
        """Test that creating a collaboration plan with non-existent problem_id fails."""
        assume(invalid_problem_id > 1000)
        
        with temp_database() as test_db:
            # Attempt to create collaboration plan with invalid problem_id
            with pytest.raises(sqlite3.IntegrityError):
                create_collaboration_plan(
                    problem_id=invalid_problem_id,
                    plan_data=plan_data,
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 29: Referential Integrity Enforcement
    @given(
        user_data=valid_user_strategy,
        invalid_problem_id=invalid_id_strategy,
        role=st.sampled_from(['Volunteer', 'NGO'])
    )
    @settings(max_examples=100)
    def test_participation_with_invalid_problem_id_fails(self, user_data, invalid_problem_id, role):
        """Test that creating participation with non-existent problem_id fails."""
        assume(invalid_problem_id > 1000)
        
        with temp_database() as test_db:
            # Create a valid user
            user_id = create_user(
                name=user_data['name'],
                email=user_data['email'],
                password=user_data['password'],
                role=user_data['role'],
                db_path=test_db
            )
            
            # Attempt to create participation with invalid problem_id
            with pytest.raises(sqlite3.IntegrityError):
                create_participation(
                    problem_id=invalid_problem_id,
                    user_id=user_id,
                    role=role,
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 29: Referential Integrity Enforcement
    @given(
        user_data=valid_user_strategy,
        problem_text=valid_text_strategy,
        invalid_user_id=invalid_id_strategy,
        role=st.sampled_from(['Volunteer', 'NGO'])
    )
    @settings(max_examples=100)
    def test_participation_with_invalid_user_id_fails(self, user_data, problem_text, invalid_user_id, role):
        """Test that creating participation with non-existent user_id fails."""
        assume(invalid_user_id > 1000)
        
        with temp_database() as test_db:
            # Create a valid user and problem
            user_id = create_user(
                name=user_data['name'],
                email=user_data['email'],
                password=user_data['password'],
                role=user_data['role'],
                db_path=test_db
            )
            
            problem_id = create_problem(
                user_id=user_id,
                original_text=problem_text,
                translated_text=problem_text,
                db_path=test_db
            )
            
            # Attempt to create participation with invalid user_id
            with pytest.raises(sqlite3.IntegrityError):
                create_participation(
                    problem_id=problem_id,
                    user_id=invalid_user_id,
                    role=role,
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 29: Referential Integrity Enforcement
    @given(
        invalid_ngo_id=invalid_id_strategy,
        invalid_problem_id=invalid_id_strategy,
        amount=positive_amount_strategy,
        description=valid_text_strategy
    )
    @settings(max_examples=100)
    def test_proposal_with_invalid_foreign_keys_fails(self, invalid_ngo_id, invalid_problem_id, amount, description):
        """Test that creating proposal with non-existent ngo_id or problem_id fails."""
        assume(invalid_ngo_id > 1000)
        assume(invalid_problem_id > 1000)
        
        with temp_database() as test_db:
            # Attempt to create proposal with invalid foreign keys
            with pytest.raises(sqlite3.IntegrityError):
                create_proposal(
                    ngo_id=invalid_ngo_id,
                    problem_id=invalid_problem_id,
                    amount=amount,
                    description=description,
                    resources="Test resources",
                    impact="Test impact",
                    timeline="Test timeline",
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 29: Referential Integrity Enforcement
    @given(
        invalid_csr_id=invalid_id_strategy,
        invalid_proposal_id=invalid_id_strategy,
        amount=positive_amount_strategy
    )
    @settings(max_examples=100)
    def test_funding_with_invalid_foreign_keys_fails(self, invalid_csr_id, invalid_proposal_id, amount):
        """Test that creating funding with non-existent csr_id or proposal_id fails."""
        assume(invalid_csr_id > 1000)
        assume(invalid_proposal_id > 1000)
        
        with temp_database() as test_db:
            # Attempt to create funding with invalid foreign keys
            with pytest.raises(sqlite3.IntegrityError):
                create_funding(
                    csr_id=invalid_csr_id,
                    proposal_id=invalid_proposal_id,
                    amount=amount,
                    approval_status='Approved',
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 29: Referential Integrity Enforcement
    @given(
        invalid_problem_id=invalid_id_strategy,
        invalid_user_id=invalid_id_strategy,
        update_text=valid_text_strategy
    )
    @settings(max_examples=100)
    def test_progress_update_with_invalid_foreign_keys_fails(self, invalid_problem_id, invalid_user_id, update_text):
        """Test that creating progress update with non-existent problem_id or user_id fails."""
        assume(invalid_problem_id > 1000)
        assume(invalid_user_id > 1000)
        
        with temp_database() as test_db:
            # Attempt to create progress update with invalid foreign keys
            with pytest.raises(sqlite3.IntegrityError):
                add_progress_update(
                    problem_id=invalid_problem_id,
                    user_id=invalid_user_id,
                    update_text=update_text,
                    db_path=test_db
                )


class TestGracefulDatabaseErrorHandling:
    """
    Property 30: Graceful Database Error Handling
    
    For any database operation that encounters an error, the system should
    handle the error without crashing and return an appropriate error status.
    
    Validates: Requirements 9.6
    """
    
    # Feature: collaboration-orchestration-platform, Property 30: Graceful Database Error Handling
    @given(
        user_data=valid_user_strategy,
        problem_text=valid_text_strategy
    )
    @settings(max_examples=100)
    def test_duplicate_email_raises_integrity_error(self, user_data, problem_text):
        """Test that duplicate email constraint violation raises IntegrityError."""
        with temp_database() as test_db:
            # Create first user
            create_user(
                name=user_data['name'],
                email=user_data['email'],
                password=user_data['password'],
                role=user_data['role'],
                db_path=test_db
            )
            
            # Attempt to create second user with same email
            with pytest.raises(sqlite3.IntegrityError):
                create_user(
                    name="Different Name",
                    email=user_data['email'],  # Same email
                    password="differentpass",
                    role=user_data['role'],
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 30: Graceful Database Error Handling
    @given(
        user_data=valid_user_strategy,
        problem_text=valid_text_strategy,
        plan_data=st.text(min_size=10, max_size=500)
    )
    @settings(max_examples=100)
    def test_duplicate_collaboration_plan_raises_integrity_error(self, user_data, problem_text, plan_data):
        """Test that duplicate collaboration plan for same problem raises IntegrityError."""
        with temp_database() as test_db:
            # Create user and problem
            user_id = create_user(
                name=user_data['name'],
                email=user_data['email'],
                password=user_data['password'],
                role=user_data['role'],
                db_path=test_db
            )
            
            problem_id = create_problem(
                user_id=user_id,
                original_text=problem_text,
                translated_text=problem_text,
                db_path=test_db
            )
            
            # Create first collaboration plan
            create_collaboration_plan(
                problem_id=problem_id,
                plan_data=plan_data,
                db_path=test_db
            )
            
            # Attempt to create second collaboration plan for same problem
            with pytest.raises(sqlite3.IntegrityError):
                create_collaboration_plan(
                    problem_id=problem_id,
                    plan_data="Different plan data",
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 30: Graceful Database Error Handling
    @given(
        user_data=valid_user_strategy,
        problem_text=valid_text_strategy,
        role=st.sampled_from(['Volunteer', 'NGO'])
    )
    @settings(max_examples=100)
    def test_duplicate_participation_raises_integrity_error(self, user_data, problem_text, role):
        """Test that duplicate participation (same user, same problem) raises IntegrityError."""
        with temp_database() as test_db:
            # Create user and problem
            user_id = create_user(
                name=user_data['name'],
                email=user_data['email'],
                password=user_data['password'],
                role=user_data['role'],
                db_path=test_db
            )
            
            problem_id = create_problem(
                user_id=user_id,
                original_text=problem_text,
                translated_text=problem_text,
                db_path=test_db
            )
            
            # Create first participation
            create_participation(
                problem_id=problem_id,
                user_id=user_id,
                role=role,
                db_path=test_db
            )
            
            # Attempt to create duplicate participation
            with pytest.raises(sqlite3.IntegrityError):
                create_participation(
                    problem_id=problem_id,
                    user_id=user_id,
                    role=role,
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 30: Graceful Database Error Handling
    def test_invalid_database_path_raises_error(self):
        """Test that operations on invalid database path raise appropriate errors."""
        invalid_path = "/nonexistent/directory/database.db"
        
        # Attempt to create user with invalid database path
        with pytest.raises((sqlite3.OperationalError, OSError)):
            create_user(
                name="Test User",
                email="test@example.com",
                password="password123",
                role="Primary",
                db_path=invalid_path
            )
    
    # Feature: collaboration-orchestration-platform, Property 30: Graceful Database Error Handling
    @given(
        user_data=valid_user_strategy,
        invalid_role=st.text(min_size=1, max_size=50).filter(
            lambda x: x not in ['Primary', 'Secondary', 'Tertiary']
        )
    )
    @settings(max_examples=100)
    def test_invalid_role_constraint_raises_error(self, user_data, invalid_role):
        """Test that invalid role value raises IntegrityError due to CHECK constraint."""
        with temp_database() as test_db:
            # Attempt to create user with invalid role
            with pytest.raises(sqlite3.IntegrityError):
                create_user(
                    name=user_data['name'],
                    email=user_data['email'],
                    password=user_data['password'],
                    role=invalid_role,
                    db_path=test_db
                )
    
    # Feature: collaboration-orchestration-platform, Property 30: Graceful Database Error Handling
    @given(
        user_data=valid_user_strategy,
        problem_text=valid_text_strategy,
        invalid_status=st.text(min_size=1, max_size=50).filter(
            lambda x: x not in ['Reported', 'Coordinating', 'Fund Requested', 'Funded', 'Resolved']
        )
    )
    @settings(max_examples=100)
    def test_invalid_problem_status_constraint_raises_error(self, user_data, problem_text, invalid_status):
        """Test that invalid problem status raises IntegrityError due to CHECK constraint."""
        with temp_database() as test_db:
            # Create user and problem
            user_id = create_user(
                name=user_data['name'],
                email=user_data['email'],
                password=user_data['password'],
                role=user_data['role'],
                db_path=test_db
            )
            
            problem_id = create_problem(
                user_id=user_id,
                original_text=problem_text,
                translated_text=problem_text,
                db_path=test_db
            )
            
            # Attempt to update problem with invalid status
            conn = get_connection(test_db)
            cursor = conn.cursor()
            
            with pytest.raises(sqlite3.IntegrityError):
                cursor.execute(
                    "UPDATE problems SET status = ? WHERE id = ?",
                    (invalid_status, problem_id)
                )
                conn.commit()
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 30: Graceful Database Error Handling
    @given(
        user_data=valid_user_strategy,
        problem_text=valid_text_strategy,
        invalid_amount=st.floats(max_value=0.0, allow_nan=False, allow_infinity=False).filter(lambda x: x <= 0)
    )
    @settings(max_examples=100)
    def test_negative_proposal_amount_constraint_raises_error(self, user_data, problem_text, invalid_amount):
        """Test that negative or zero proposal amount raises IntegrityError due to CHECK constraint."""
        with temp_database() as test_db:
            # Create user and problem
            user_id = create_user(
                name=user_data['name'],
                email=user_data['email'],
                password=user_data['password'],
                role=user_data['role'],
                db_path=test_db
            )
            
            problem_id = create_problem(
                user_id=user_id,
                original_text=problem_text,
                translated_text=problem_text,
                db_path=test_db
            )
            
            # Attempt to create proposal with invalid amount
            with pytest.raises(sqlite3.IntegrityError):
                create_proposal(
                    ngo_id=user_id,
                    problem_id=problem_id,
                    amount=invalid_amount,
                    description="Test description",
                    resources="Test resources",
                    impact="Test impact",
                    timeline="Test timeline",
                    db_path=test_db
                )
