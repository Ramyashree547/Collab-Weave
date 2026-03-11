"""
Database query functions for the Collaboration Orchestration Platform.

This module provides CRUD operations for all entities using parameterized queries
to prevent SQL injection. All functions return dictionaries or lists of dictionaries
for easy integration with service layers.

Requirements: 1.1, 1.3, 1.5, 1.6, 9.5
"""

import sqlite3
from typing import Optional, Dict, Any
from database.schema import get_connection


def create_user(
    name: str,
    email: str,
    password: str,
    role: str,
    subtype: Optional[str] = None,
    db_path: str = "collaboration_platform.db"
) -> int:
    """
    Create a new user account.
    
    Args:
        name: User's full name
        email: User's email address (must be unique)
        password: Hashed password
        role: User role ('Primary', 'Secondary', or 'Tertiary')
        subtype: User subtype ('Volunteer' or 'NGO' for Secondary users)
        db_path: Path to the SQLite database file
        
    Returns:
        The ID of the newly created user
        
    Raises:
        sqlite3.IntegrityError: If email already exists
        
    Requirements: 1.1, 1.3
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            INSERT INTO users (name, email, password, role, subtype)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, email, password, role, subtype)
        )
        
        user_id = cursor.lastrowid
        conn.commit()
        return user_id
    finally:
        conn.close()


def get_user_by_email(
    email: str,
    db_path: str = "collaboration_platform.db"
) -> Optional[Dict[str, Any]]:
    """
    Retrieve a user by their email address.
    
    Args:
        email: User's email address
        db_path: Path to the SQLite database file
        
    Returns:
        Dictionary containing user data, or None if not found
        
    Requirements: 1.5
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT id, name, email, password, role, subtype, created_at
        FROM users
        WHERE email = ?
        """,
        (email,)
    )
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "password": row["password"],
            "role": row["role"],
            "subtype": row["subtype"],
            "created_at": row["created_at"]
        }
    
    return None


def authenticate_user(
    email: str,
    password: str,
    db_path: str = "collaboration_platform.db"
) -> Optional[Dict[str, Any]]:
    """
    Authenticate a user with email and password.
    
    Args:
        email: User's email address
        password: Hashed password to verify
        db_path: Path to the SQLite database file
        
    Returns:
        Dictionary containing user data (without password), or None if authentication fails
        
    Requirements: 1.5, 1.6
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT id, name, email, password, role, subtype, created_at
        FROM users
        WHERE email = ? AND password = ?
        """,
        (email, password)
    )
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "role": row["role"],
            "subtype": row["subtype"],
            "created_at": row["created_at"]
        }
    
    return None


# Problem operations

def create_problem(
    user_id: int,
    original_text: str,
    translated_text: str,
    db_path: str = "collaboration_platform.db"
) -> int:
    """
    Create a new problem report.
    
    Args:
        user_id: ID of the user submitting the problem
        original_text: Original problem text (possibly in local language)
        translated_text: English translation of the problem
        db_path: Path to the SQLite database file
        
    Returns:
        The ID of the newly created problem
        
    Raises:
        sqlite3.IntegrityError: If user_id doesn't exist
        
    Requirements: 2.6
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            INSERT INTO problems (user_id, original_text, translated_text, status)
            VALUES (?, ?, ?, 'Reported')
            """,
            (user_id, original_text, translated_text)
        )
        
        problem_id = cursor.lastrowid
        conn.commit()
        return problem_id
    finally:
        conn.close()


def get_problems_by_user(
    user_id: int,
    db_path: str = "collaboration_platform.db"
) -> list[Dict[str, Any]]:
    """
    Retrieve all problems submitted by a specific user.
    
    Args:
        user_id: ID of the user
        db_path: Path to the SQLite database file
        
    Returns:
        List of dictionaries containing problem data
        
    Requirements: 4.1
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT id, user_id, original_text, translated_text, status, created_at
        FROM problems
        WHERE user_id = ?
        ORDER BY created_at DESC
        """,
        (user_id,)
    )
    
    rows = cursor.fetchall()
    conn.close()
    
    problems = []
    for row in rows:
        problems.append({
            "id": row["id"],
            "user_id": row["user_id"],
            "original_text": row["original_text"],
            "translated_text": row["translated_text"],
            "status": row["status"],
            "created_at": row["created_at"]
        })
    
    return problems


def get_all_active_problems(
    db_path: str = "collaboration_platform.db"
) -> list[Dict[str, Any]]:
    """
    Retrieve all active problems (not resolved) for the collaboration dashboard.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of dictionaries containing problem data
        
    Requirements: 5.1
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT id, user_id, original_text, translated_text, status, created_at
        FROM problems
        WHERE status != 'Resolved'
        ORDER BY created_at DESC
        """,
    )
    
    rows = cursor.fetchall()
    conn.close()
    
    problems = []
    for row in rows:
        problems.append({
            "id": row["id"],
            "user_id": row["user_id"],
            "original_text": row["original_text"],
            "translated_text": row["translated_text"],
            "status": row["status"],
            "created_at": row["created_at"]
        })
    
    return problems


def update_problem_status(
    problem_id: int,
    status: str,
    db_path: str = "collaboration_platform.db"
) -> None:
    """
    Update the status of a problem.
    
    Args:
        problem_id: ID of the problem to update
        status: New status ('Reported', 'Coordinating', 'Fund Requested', 'Funded', 'Resolved')
        db_path: Path to the SQLite database file
        
    Raises:
        sqlite3.IntegrityError: If status is not valid or problem_id doesn't exist
        
    Requirements: 4.1, 5.1
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            UPDATE problems
            SET status = ?
            WHERE id = ?
            """,
            (status, problem_id)
        )
        
        conn.commit()
    finally:
        conn.close()


# Collaboration plan operations

def create_collaboration_plan(
    problem_id: int,
    plan_data: str,
    db_path: str = "collaboration_platform.db"
) -> int:
    """
    Create a collaboration plan for a problem.
    
    Args:
        problem_id: ID of the problem this plan is for
        plan_data: JSON-serialized plan structure containing all plan fields
        db_path: Path to the SQLite database file
        
    Returns:
        The ID of the newly created collaboration plan
        
    Raises:
        sqlite3.IntegrityError: If problem_id doesn't exist or already has a plan
        
    Requirements: 3.4
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            INSERT INTO collaboration_plans (problem_id, plan_data)
            VALUES (?, ?)
            """,
            (problem_id, plan_data)
        )
        
        plan_id = cursor.lastrowid
        conn.commit()
        return plan_id
    finally:
        conn.close()


def get_collaboration_plan(
    problem_id: int,
    db_path: str = "collaboration_platform.db"
) -> Optional[Dict[str, Any]]:
    """
    Retrieve the collaboration plan for a specific problem.
    
    Args:
        problem_id: ID of the problem
        db_path: Path to the SQLite database file
        
    Returns:
        Dictionary containing plan data, or None if not found
        
    Requirements: 3.4
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT id, problem_id, plan_data, created_at
        FROM collaboration_plans
        WHERE problem_id = ?
        """,
        (problem_id,)
    )
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "id": row["id"],
            "problem_id": row["problem_id"],
            "plan_data": row["plan_data"],
            "created_at": row["created_at"]
        }
    
    return None


# Participation operations

def create_participation(
    problem_id: int,
    user_id: int,
    role: str,
    db_path: str = "collaboration_platform.db"
) -> int:
    """
    Record a user's participation in a problem.
    
    Args:
        problem_id: ID of the problem
        user_id: ID of the participating user
        role: Participation role ('Volunteer' or 'NGO')
        db_path: Path to the SQLite database file
        
    Returns:
        The ID of the newly created participation record
        
    Raises:
        sqlite3.IntegrityError: If problem_id or user_id doesn't exist, 
                                or if user already participates in this problem
        
    Requirements: 5.4
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            INSERT INTO participation (problem_id, user_id, role)
            VALUES (?, ?, ?)
            """,
            (problem_id, user_id, role)
        )
        
        participation_id = cursor.lastrowid
        conn.commit()
        return participation_id
    finally:
        conn.close()


def get_participants(
    problem_id: int,
    db_path: str = "collaboration_platform.db"
) -> list[Dict[str, Any]]:
    """
    Retrieve all participants for a specific problem.
    
    Args:
        problem_id: ID of the problem
        db_path: Path to the SQLite database file
        
    Returns:
        List of dictionaries containing participant data with user information
        
    Requirements: 5.4
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT 
            p.id,
            p.problem_id,
            p.user_id,
            p.role,
            p.joined_at,
            u.name as user_name,
            u.email as user_email
        FROM participation p
        JOIN users u ON p.user_id = u.id
        WHERE p.problem_id = ?
        ORDER BY p.joined_at ASC
        """,
        (problem_id,)
    )
    
    rows = cursor.fetchall()
    conn.close()
    
    participants = []
    for row in rows:
        participants.append({
            "id": row["id"],
            "problem_id": row["problem_id"],
            "user_id": row["user_id"],
            "role": row["role"],
            "joined_at": row["joined_at"],
            "user_name": row["user_name"],
            "user_email": row["user_email"]
        })
    
    return participants


# Proposal operations

def create_proposal(
    ngo_id: int,
    problem_id: int,
    amount: float,
    description: str,
    resources: str,
    impact: str,
    timeline: str,
    db_path: str = "collaboration_platform.db"
) -> int:
    """
    Create a new funding proposal by an NGO.
    
    Args:
        ngo_id: ID of the NGO user creating the proposal
        problem_id: ID of the problem this proposal addresses
        amount: Requested funding amount (must be positive)
        description: Problem summary and proposal description
        resources: Required resources description
        impact: Expected impact description
        timeline: Expected timeline for completion
        db_path: Path to the SQLite database file
        
    Returns:
        The ID of the newly created proposal
        
    Raises:
        sqlite3.IntegrityError: If ngo_id or problem_id doesn't exist, or amount is invalid
        
    Requirements: 6.2, 6.3
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            INSERT INTO proposals (ngo_id, problem_id, amount, description, resources, impact, timeline, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending')
            """,
            (ngo_id, problem_id, amount, description, resources, impact, timeline)
        )
        
        proposal_id = cursor.lastrowid
        conn.commit()
        return proposal_id
    finally:
        conn.close()


def get_pending_proposals(
    db_path: str = "collaboration_platform.db"
) -> list[Dict[str, Any]]:
    """
    Retrieve all pending proposals for CSR review.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of dictionaries containing proposal data with NGO and problem information
        
    Requirements: 7.1
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT 
            pr.id,
            pr.ngo_id,
            pr.problem_id,
            pr.amount,
            pr.description,
            pr.resources,
            pr.impact,
            pr.timeline,
            pr.status,
            pr.created_at,
            u.name as ngo_name,
            u.email as ngo_email,
            p.translated_text as problem_text,
            p.status as problem_status
        FROM proposals pr
        JOIN users u ON pr.ngo_id = u.id
        JOIN problems p ON pr.problem_id = p.id
        WHERE pr.status = 'Pending'
        ORDER BY pr.created_at DESC
        """,
    )
    
    rows = cursor.fetchall()
    conn.close()
    
    proposals = []
    for row in rows:
        proposals.append({
            "id": row["id"],
            "ngo_id": row["ngo_id"],
            "problem_id": row["problem_id"],
            "amount": row["amount"],
            "description": row["description"],
            "resources": row["resources"],
            "impact": row["impact"],
            "timeline": row["timeline"],
            "status": row["status"],
            "created_at": row["created_at"],
            "ngo_name": row["ngo_name"],
            "ngo_email": row["ngo_email"],
            "problem_text": row["problem_text"],
            "problem_status": row["problem_status"]
        })
    
    return proposals


def update_proposal_status(
    proposal_id: int,
    status: str,
    db_path: str = "collaboration_platform.db"
) -> None:
    """
    Update the status of a proposal.
    
    Args:
        proposal_id: ID of the proposal to update
        status: New status ('Pending', 'Approved', or 'Rejected')
        db_path: Path to the SQLite database file
        
    Raises:
        sqlite3.IntegrityError: If status is not valid or proposal_id doesn't exist
        
    Requirements: 7.4, 7.6
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            UPDATE proposals
            SET status = ?
            WHERE id = ?
            """,
            (status, proposal_id)
        )
        
        conn.commit()
    finally:
        conn.close()


# Funding operations

def create_funding(
    csr_id: int,
    proposal_id: int,
    amount: float,
    approval_status: str,
    db_path: str = "collaboration_platform.db"
) -> int:
    """
    Create a funding record for a proposal.
    
    Args:
        csr_id: ID of the CSR user providing funding
        proposal_id: ID of the proposal being funded
        amount: Funding amount (must be positive)
        approval_status: Approval status ('Approved' or 'Rejected')
        db_path: Path to the SQLite database file
        
    Returns:
        The ID of the newly created funding record
        
    Raises:
        sqlite3.IntegrityError: If csr_id or proposal_id doesn't exist, 
                                amount is invalid, or proposal already has funding
        
    Requirements: 7.4
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            INSERT INTO funding (csr_id, proposal_id, amount, approval_status)
            VALUES (?, ?, ?, ?)
            """,
            (csr_id, proposal_id, amount, approval_status)
        )
        
        funding_id = cursor.lastrowid
        conn.commit()
        return funding_id
    finally:
        conn.close()


def update_funding_status(
    funding_id: int,
    status: str,
    db_path: str = "collaboration_platform.db"
) -> None:
    """
    Update the approval status of a funding record.
    
    Args:
        funding_id: ID of the funding record to update
        status: New approval status ('Approved' or 'Rejected')
        db_path: Path to the SQLite database file
        
    Raises:
        sqlite3.IntegrityError: If status is not valid or funding_id doesn't exist
        
    Requirements: 7.4, 7.6
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            UPDATE funding
            SET approval_status = ?
            WHERE id = ?
            """,
            (status, funding_id)
        )
        
        conn.commit()
    finally:
        conn.close()


# Progress update operations

def add_progress_update(
    problem_id: int,
    user_id: int,
    update_text: str,
    db_path: str = "collaboration_platform.db"
) -> int:
    """
    Add a progress update for a problem.
    
    Args:
        problem_id: ID of the problem being updated
        user_id: ID of the user adding the update
        update_text: Text content of the progress update
        db_path: Path to the SQLite database file
        
    Returns:
        The ID of the newly created progress update
        
    Raises:
        sqlite3.IntegrityError: If problem_id or user_id doesn't exist
        
    Requirements: 5.6, 8.3
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """
            INSERT INTO progress_updates (problem_id, user_id, update_text)
            VALUES (?, ?, ?)
            """,
            (problem_id, user_id, update_text)
        )
        
        update_id = cursor.lastrowid
        conn.commit()
        return update_id
    finally:
        conn.close()


def get_progress_updates(
    problem_id: int,
    db_path: str = "collaboration_platform.db"
) -> list[Dict[str, Any]]:
    """
    Retrieve all progress updates for a specific problem.
    
    Args:
        problem_id: ID of the problem
        db_path: Path to the SQLite database file
        
    Returns:
        List of dictionaries containing progress update data with user information,
        ordered chronologically (oldest first)
        
    Requirements: 5.6, 8.3
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT 
            pu.id,
            pu.problem_id,
            pu.user_id,
            pu.update_text,
            pu.timestamp,
            u.name as user_name,
            u.email as user_email,
            u.role as user_role
        FROM progress_updates pu
        JOIN users u ON pu.user_id = u.id
        WHERE pu.problem_id = ?
        ORDER BY pu.timestamp ASC
        """,
        (problem_id,)
    )
    
    rows = cursor.fetchall()
    conn.close()
    
    updates = []
    for row in rows:
        updates.append({
            "id": row["id"],
            "problem_id": row["problem_id"],
            "user_id": row["user_id"],
            "update_text": row["update_text"],
            "timestamp": row["timestamp"],
            "user_name": row["user_name"],
            "user_email": row["user_email"],
            "user_role": row["user_role"]
        })
    
    return updates
