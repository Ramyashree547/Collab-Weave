"""
Collaboration Service for the Collaboration Orchestration Platform.

Manages volunteer/NGO participation and progress tracking.
Handles participation claiming, progress updates, and timeline retrieval.

Requirements: 5.4, 5.5, 5.6, 8.3
"""

from typing import Tuple, List, Dict, Any
from database import queries


class CollaborationService:
    """
    Service for managing collaboration activities.
    
    Handles volunteer/NGO participation claiming, progress updates,
    and timeline retrieval for problems.
    """
    
    def __init__(self, db_path: str = "collaboration_platform.db"):
        """
        Initialize the collaboration service.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
    
    def claim_participation(
        self,
        problem_id: int,
        user_id: int,
        role: str
    ) -> Tuple[bool, str]:
        """
        Claim participation on a problem as a volunteer or NGO.
        
        Records participation and updates problem status to "Coordinating"
        if this is the first participant.
        
        Args:
            problem_id: ID of the problem to participate in
            user_id: ID of the user claiming participation
            role: Role of the participant ("Volunteer" or "NGO")
            
        Returns:
            Tuple of (success, message)
            - success: True if participation was claimed successfully
            - message: Success or error message
            
        Requirements: 5.4
        """
        try:
            # Validate role
            if role not in ["Volunteer", "NGO"]:
                return False, "Role must be 'Volunteer' or 'NGO'"
            
            # Check if user is already participating
            existing_participants = queries.get_participants(
                problem_id=problem_id,
                db_path=self.db_path
            )
            
            for participant in existing_participants:
                if participant["user_id"] == user_id:
                    return False, "You are already participating in this problem"
            
            # Create participation record
            queries.create_participation(
                problem_id=problem_id,
                user_id=user_id,
                role=role,
                db_path=self.db_path
            )
            
            # Update problem status to "Coordinating" if not already
            # Get current status first
            from database.schema import get_connection
            conn = get_connection(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT status FROM problems WHERE id = ?",
                (problem_id,)
            )
            row = cursor.fetchone()
            conn.close()
            
            if row and row["status"] == "Reported":
                queries.update_problem_status(
                    problem_id=problem_id,
                    status="Coordinating",
                    db_path=self.db_path
                )
            
            # Add progress update
            queries.add_progress_update(
                problem_id=problem_id,
                user_id=user_id,
                update_text=f"{role} joined the collaboration",
                db_path=self.db_path
            )
            
            return True, "Participation claimed successfully"
            
        except Exception as e:
            return False, f"Failed to claim participation: {str(e)}"
    
    def add_progress_update(
        self,
        problem_id: int,
        user_id: int,
        update_text: str
    ) -> Tuple[bool, str]:
        """
        Add a progress update to a problem.
        
        Stores a timestamped update that is visible to all stakeholders.
        
        Args:
            problem_id: ID of the problem
            user_id: ID of the user adding the update
            update_text: Text content of the update
            
        Returns:
            Tuple of (success, message)
            - success: True if update was added successfully
            - message: Success or error message
            
        Requirements: 5.5, 5.6
        """
        try:
            # Validate input
            if not update_text or not update_text.strip():
                return False, "Update text cannot be empty"
            
            # Add progress update
            queries.add_progress_update(
                problem_id=problem_id,
                user_id=user_id,
                update_text=update_text,
                db_path=self.db_path
            )
            
            return True, "Progress update added successfully"
            
        except Exception as e:
            return False, f"Failed to add progress update: {str(e)}"
    
    def get_problem_timeline(self, problem_id: int) -> List[Dict[str, Any]]:
        """
        Retrieve chronological progress updates for a problem.
        
        Returns all progress updates in chronological order with timestamps
        and actor information.
        
        Args:
            problem_id: ID of the problem
            
        Returns:
            List of dictionaries containing progress updates with timestamps
            
        Requirements: 8.3
        """
        try:
            # Get progress updates (already ordered by timestamp)
            updates = queries.get_progress_updates(
                problem_id=problem_id,
                db_path=self.db_path
            )
            
            return updates
            
        except Exception as e:
            # Return empty list on error
            return []
