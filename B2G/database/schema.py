"""
Database schema definitions for the Collaboration Orchestration Platform.

This module defines all SQLite table schemas and provides the create_tables()
function to initialize the database with proper foreign keys and constraints.

Tables:
- users: User accounts with role-based access
- problems: Community problems submitted by Primary users
- collaboration_plans: AI-generated structured coordination plans
- participation: Secondary user involvement in problem resolution
- proposals: NGO funding requests linked to problems
- funding: CSR funding commitments for proposals
- progress_updates: Timeline of activities and status changes
"""

import sqlite3
from typing import Optional


def create_tables(db_path: str = "collaboration_platform.db") -> None:
    """
    Create all required database tables with proper foreign keys and constraints.
    
    This function is idempotent - it can be called multiple times safely.
    Tables are created with IF NOT EXISTS to avoid errors on repeated calls.
    
    Args:
        db_path: Path to the SQLite database file
        
    Requirements: 9.2, 9.3, 9.4
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Enable foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON")
    
    # Users table - stores all user accounts with role-based access
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Primary', 'Secondary', 'Tertiary')),
            subtype TEXT CHECK(subtype IN ('Volunteer', 'NGO') OR subtype IS NULL),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Problems table - community problems submitted by Primary users
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS problems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            original_text TEXT NOT NULL,
            translated_text TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Reported' 
                CHECK(status IN ('Reported', 'Coordinating', 'Fund Requested', 'Funded', 'Resolved')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    
    # Collaboration plans table - AI-generated structured coordination plans
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS collaboration_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem_id INTEGER NOT NULL UNIQUE,
            plan_data TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (problem_id) REFERENCES problems(id) ON DELETE CASCADE
        )
    """)
    
    # Participation table - Secondary user involvement in problem resolution
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS participation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Volunteer', 'NGO')),
            joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (problem_id) REFERENCES problems(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(problem_id, user_id)
        )
    """)
    
    # Proposals table - NGO funding requests linked to problems
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS proposals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ngo_id INTEGER NOT NULL,
            problem_id INTEGER NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            description TEXT NOT NULL,
            resources TEXT NOT NULL,
            impact TEXT NOT NULL,
            timeline TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending' 
                CHECK(status IN ('Pending', 'Approved', 'Rejected')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (ngo_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (problem_id) REFERENCES problems(id) ON DELETE CASCADE
        )
    """)
    
    # Funding table - CSR funding commitments for proposals
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS funding (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            csr_id INTEGER NOT NULL,
            proposal_id INTEGER NOT NULL UNIQUE,
            amount REAL NOT NULL CHECK(amount > 0),
            approval_status TEXT NOT NULL CHECK(approval_status IN ('Approved', 'Rejected')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (csr_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (proposal_id) REFERENCES proposals(id) ON DELETE CASCADE
        )
    """)
    
    # Progress updates table - Timeline of activities and status changes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progress_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            update_text TEXT NOT NULL,
            timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (problem_id) REFERENCES problems(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    
    conn.commit()
    conn.close()


def get_connection(db_path: str = "collaboration_platform.db") -> sqlite3.Connection:
    """
    Get a database connection with foreign keys enabled.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        SQLite connection object with foreign keys enabled
    """
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row  # Enable column access by name
    return conn
