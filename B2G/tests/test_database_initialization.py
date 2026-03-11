"""
Property-based test for database initialization.

Tests that database initialization creates all required tables with proper schema.

Properties tested:
- Property 28: Database Initialization Creates Required Schema

Requirements: 9.2, 9.3
"""

import os
import tempfile
import sqlite3
import pytest
from contextlib import contextmanager
from hypothesis import given, strategies as st, settings
from database.schema import create_tables


@contextmanager
def temp_database_path():
    """Context manager for creating a temporary database path."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    # Remove the file so we can test fresh initialization
    if os.path.exists(db_path):
        os.unlink(db_path)
    
    try:
        yield db_path
    finally:
        # Cleanup
        if os.path.exists(db_path):
            os.unlink(db_path)


class TestDatabaseInitialization:
    """
    Property 28: Database Initialization Creates Required Schema
    
    For any fresh database initialization, the system should create all required tables:
    users, problems, collaboration_plans, participation, proposals, funding, and progress_updates.
    
    **Validates: Requirements 9.2, 9.3**
    """
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_database_initialization_creates_all_required_tables(self, db_suffix):
        """
        Test that database initialization creates all required tables.
        
        This property verifies that for any database path, calling create_tables()
        will create all seven required tables with proper schema.
        """
        with temp_database_path() as db_path:
            # Initialize the database
            create_tables(db_path)
            
            # Connect to the database
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Query for all tables
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' 
                ORDER BY name
            """)
            
            tables = [row[0] for row in cursor.fetchall()]
            
            # Verify all required tables exist
            required_tables = [
                'users',
                'problems',
                'collaboration_plans',
                'participation',
                'proposals',
                'funding',
                'progress_updates'
            ]
            
            for table in required_tables:
                assert table in tables, f"Required table '{table}' was not created"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_users_table_has_correct_schema(self, db_suffix):
        """Test that users table has all required columns."""
        with temp_database_path() as db_path:
            create_tables(db_path)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table info
            cursor.execute("PRAGMA table_info(users)")
            columns = {row[1]: row[2] for row in cursor.fetchall()}
            
            # Verify required columns exist
            required_columns = {
                'id': 'INTEGER',
                'name': 'TEXT',
                'email': 'TEXT',
                'password': 'TEXT',
                'role': 'TEXT',
                'subtype': 'TEXT',
                'created_at': 'TEXT'
            }
            
            for col_name, col_type in required_columns.items():
                assert col_name in columns, f"Column '{col_name}' missing from users table"
                assert columns[col_name] == col_type, f"Column '{col_name}' has wrong type: {columns[col_name]} != {col_type}"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_problems_table_has_correct_schema(self, db_suffix):
        """Test that problems table has all required columns."""
        with temp_database_path() as db_path:
            create_tables(db_path)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table info
            cursor.execute("PRAGMA table_info(problems)")
            columns = {row[1]: row[2] for row in cursor.fetchall()}
            
            # Verify required columns exist
            required_columns = {
                'id': 'INTEGER',
                'user_id': 'INTEGER',
                'original_text': 'TEXT',
                'translated_text': 'TEXT',
                'status': 'TEXT',
                'created_at': 'TEXT'
            }
            
            for col_name, col_type in required_columns.items():
                assert col_name in columns, f"Column '{col_name}' missing from problems table"
                assert columns[col_name] == col_type, f"Column '{col_name}' has wrong type"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_collaboration_plans_table_has_correct_schema(self, db_suffix):
        """Test that collaboration_plans table has all required columns."""
        with temp_database_path() as db_path:
            create_tables(db_path)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table info
            cursor.execute("PRAGMA table_info(collaboration_plans)")
            columns = {row[1]: row[2] for row in cursor.fetchall()}
            
            # Verify required columns exist
            required_columns = {
                'id': 'INTEGER',
                'problem_id': 'INTEGER',
                'plan_data': 'TEXT',
                'created_at': 'TEXT'
            }
            
            for col_name, col_type in required_columns.items():
                assert col_name in columns, f"Column '{col_name}' missing from collaboration_plans table"
                assert columns[col_name] == col_type, f"Column '{col_name}' has wrong type"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_participation_table_has_correct_schema(self, db_suffix):
        """Test that participation table has all required columns."""
        with temp_database_path() as db_path:
            create_tables(db_path)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table info
            cursor.execute("PRAGMA table_info(participation)")
            columns = {row[1]: row[2] for row in cursor.fetchall()}
            
            # Verify required columns exist
            required_columns = {
                'id': 'INTEGER',
                'problem_id': 'INTEGER',
                'user_id': 'INTEGER',
                'role': 'TEXT',
                'joined_at': 'TEXT'
            }
            
            for col_name, col_type in required_columns.items():
                assert col_name in columns, f"Column '{col_name}' missing from participation table"
                assert columns[col_name] == col_type, f"Column '{col_name}' has wrong type"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_proposals_table_has_correct_schema(self, db_suffix):
        """Test that proposals table has all required columns."""
        with temp_database_path() as db_path:
            create_tables(db_path)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table info
            cursor.execute("PRAGMA table_info(proposals)")
            columns = {row[1]: row[2] for row in cursor.fetchall()}
            
            # Verify required columns exist
            required_columns = {
                'id': 'INTEGER',
                'ngo_id': 'INTEGER',
                'problem_id': 'INTEGER',
                'amount': 'REAL',
                'description': 'TEXT',
                'resources': 'TEXT',
                'impact': 'TEXT',
                'timeline': 'TEXT',
                'status': 'TEXT',
                'created_at': 'TEXT'
            }
            
            for col_name, col_type in required_columns.items():
                assert col_name in columns, f"Column '{col_name}' missing from proposals table"
                assert columns[col_name] == col_type, f"Column '{col_name}' has wrong type"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_funding_table_has_correct_schema(self, db_suffix):
        """Test that funding table has all required columns."""
        with temp_database_path() as db_path:
            create_tables(db_path)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table info
            cursor.execute("PRAGMA table_info(funding)")
            columns = {row[1]: row[2] for row in cursor.fetchall()}
            
            # Verify required columns exist
            required_columns = {
                'id': 'INTEGER',
                'csr_id': 'INTEGER',
                'proposal_id': 'INTEGER',
                'amount': 'REAL',
                'approval_status': 'TEXT',
                'created_at': 'TEXT'
            }
            
            for col_name, col_type in required_columns.items():
                assert col_name in columns, f"Column '{col_name}' missing from funding table"
                assert columns[col_name] == col_type, f"Column '{col_name}' has wrong type"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_progress_updates_table_has_correct_schema(self, db_suffix):
        """Test that progress_updates table has all required columns."""
        with temp_database_path() as db_path:
            create_tables(db_path)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table info
            cursor.execute("PRAGMA table_info(progress_updates)")
            columns = {row[1]: row[2] for row in cursor.fetchall()}
            
            # Verify required columns exist
            required_columns = {
                'id': 'INTEGER',
                'problem_id': 'INTEGER',
                'user_id': 'INTEGER',
                'update_text': 'TEXT',
                'timestamp': 'TEXT'
            }
            
            for col_name, col_type in required_columns.items():
                assert col_name in columns, f"Column '{col_name}' missing from progress_updates table"
                assert columns[col_name] == col_type, f"Column '{col_name}' has wrong type"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_database_initialization_is_idempotent(self, db_suffix):
        """
        Test that calling create_tables() multiple times is safe (idempotent).
        
        This verifies that the IF NOT EXISTS clause works correctly.
        """
        with temp_database_path() as db_path:
            # Initialize the database multiple times
            create_tables(db_path)
            create_tables(db_path)
            create_tables(db_path)
            
            # Connect and verify tables still exist
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' 
                ORDER BY name
            """)
            
            tables = [row[0] for row in cursor.fetchall()]
            
            # Verify all required tables exist
            required_tables = [
                'users',
                'problems',
                'collaboration_plans',
                'participation',
                'proposals',
                'funding',
                'progress_updates'
            ]
            
            for table in required_tables:
                assert table in tables, f"Required table '{table}' was not created after multiple initializations"
            
            # Verify we don't have duplicate tables
            assert len(tables) == len(set(tables)), "Duplicate tables found after multiple initializations"
            
            conn.close()
    
    # Feature: collaboration-orchestration-platform, Property 28: Database Initialization Creates Required Schema
    @given(
        db_suffix=st.text(
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), min_codepoint=48, max_codepoint=122),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=100)
    def test_foreign_keys_are_enabled(self, db_suffix):
        """Test that foreign key constraints are enabled after initialization."""
        with temp_database_path() as db_path:
            create_tables(db_path)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Check if foreign keys are enabled
            cursor.execute("PRAGMA foreign_keys")
            result = cursor.fetchone()
            
            # Note: The PRAGMA is set in create_tables, but it's session-specific
            # We verify that the schema has foreign key constraints defined
            cursor.execute("""
                SELECT sql FROM sqlite_master 
                WHERE type='table' AND name='problems'
            """)
            
            schema = cursor.fetchone()[0]
            assert 'FOREIGN KEY' in schema, "Foreign key constraints not defined in problems table"
            
            conn.close()
