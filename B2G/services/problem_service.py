"""
Problem Service for the Collaboration Orchestration Platform.

Manages problem submission, retrieval, and status updates.
Integrates with AI engine to generate collaboration plans on submission.

Requirements: 2.6, 3.1, 3.4, 4.1, 4.5
"""

import json
from typing import Tuple, List, Dict, Any, Optional
from database import queries
from ai_engine.plan_generator import PlanGenerator


class ProblemService:
    """
    Service for managing problem submissions and tracking.
    
    Handles problem submission with AI plan generation, retrieval of user problems,
    detailed problem views, and status updates.
    """
    
    def __init__(self, db_path: str = "collaboration_platform.db", use_mock_ai: bool = True):
        """
        Initialize the problem service.
        
        Args:
            db_path: Path to the SQLite database file
            use_mock_ai: If True, use template-based AI plan generation
        """
        self.db_path = db_path
        self.plan_generator = PlanGenerator(use_mock=use_mock_ai)
    def validate_status_transition(
        self,
        current_status: str,
        new_status: str
    ) -> Tuple[bool, str]:
        """
        Validate that a status transition follows the allowed workflow.

        Valid workflow: Reported → Coordinating → Fund Requested → Funded → Resolved

        Args:
            current_status: Current status of the problem
            new_status: Proposed new status

        Returns:
            Tuple of (is_valid, message)
            - is_valid: True if transition is allowed
            - message: Explanation if transition is invalid

        Requirements: 8.5
        """
        # Define valid status transitions
        valid_transitions = {
            "Reported": ["Coordinating"],
            "Coordinating": ["Fund Requested"],
            "Fund Requested": ["Funded"],
            "Funded": ["Resolved"],
            "Resolved": []  # Terminal state
        }

        # Allow staying in the same status (no-op)
        if current_status == new_status:
            return True, "Status unchanged"

        # Check if current status is valid
        if current_status not in valid_transitions:
            return False, f"Invalid current status: {current_status}"

        # Check if new status is valid
        if new_status not in valid_transitions:
            return False, f"Invalid new status: {new_status}"

        # Check if transition is allowed
        allowed_next_statuses = valid_transitions[current_status]
        if new_status not in allowed_next_statuses:
            if not allowed_next_statuses:
                return False, f"Cannot transition from terminal status '{current_status}'"
            return False, f"Invalid transition from '{current_status}' to '{new_status}'. Allowed: {', '.join(allowed_next_statuses)}"

        return True, "Valid transition"

    
    def submit_problem(
        self,
        user_id: int,
        original_text: str,
        translated_text: str
    ) -> Tuple[bool, Optional[int], str]:
        """
        Submit a new problem and generate a collaboration plan.
        
        Creates a problem record and triggers AI collaboration plan generation.
        The plan is automatically stored and linked to the problem.
        
        Args:
            user_id: ID of the user submitting the problem
            original_text: Original problem text (possibly in local language)
            translated_text: English translation of the problem
            
        Returns:
            Tuple of (success, problem_id, message)
            - success: True if submission succeeded
            - problem_id: ID of created problem, or None if failed
            - message: Success or error message
            
        Requirements: 2.6, 3.1, 3.4
        """
        try:
            # Validate inputs
            if not original_text or not original_text.strip():
                return False, None, "Original text cannot be empty"
            
            if not translated_text or not translated_text.strip():
                return False, None, "Translated text cannot be empty"
            
            # Create problem record
            problem_id = queries.create_problem(
                user_id=user_id,
                original_text=original_text,
                translated_text=translated_text,
                db_path=self.db_path
            )
            
            # Generate collaboration plan using AI
            plan_data = self.plan_generator.generate_plan(translated_text)
            
            # Store collaboration plan
            plan_json = json.dumps(plan_data)
            queries.create_collaboration_plan(
                problem_id=problem_id,
                plan_data=plan_json,
                db_path=self.db_path
            )
            
            return True, problem_id, "Problem submitted successfully"
            
        except Exception as e:
            return False, None, f"Failed to submit problem: {str(e)}"
    
    def get_user_problems(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Retrieve all problems submitted by a specific user.
        
        Enriches problem data with participant information and status details.
        
        Args:
            user_id: ID of the user
            
        Returns:
            List of dictionaries containing problem data with enriched information
            
        Requirements: 4.1
        """
        try:
            # Get base problem data
            problems = queries.get_problems_by_user(user_id, db_path=self.db_path)
            
            # Enrich each problem with participant data
            for problem in problems:
                problem_id = problem["id"]
                
                # Get participants
                participants = queries.get_participants(problem_id, db_path=self.db_path)
                problem["participants"] = participants
                problem["participant_count"] = len(participants)
                
                # Get progress update count
                updates = queries.get_progress_updates(problem_id, db_path=self.db_path)
                problem["update_count"] = len(updates)
            
            return problems
            
        except Exception as e:
            # Return empty list on error
            return []
    
    def get_problem_details(self, problem_id: int) -> Optional[Dict[str, Any]]:
        """
        Retrieve full problem details including plan and updates.
        
        Returns comprehensive problem information including:
        - Basic problem data
        - Collaboration plan
        - Participants
        - Progress updates timeline
        
        Args:
            problem_id: ID of the problem
            
        Returns:
            Dictionary containing complete problem details, or None if not found
            
        Requirements: 4.1, 4.5
        """
        try:
            # Get base problem data
            problems = queries.get_problems_by_user(
                user_id=-1,  # Dummy user_id to use the query
                db_path=self.db_path
            )
            
            # Find the specific problem (inefficient but works for prototype)
            # In production, would add a get_problem_by_id query
            problem = None
            for p in queries.get_all_active_problems(db_path=self.db_path):
                if p["id"] == problem_id:
                    problem = p
                    break
            
            # If not in active problems, check all problems
            if not problem:
                from database.schema import get_connection
                conn = get_connection(self.db_path)
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, user_id, original_text, translated_text, status, created_at FROM problems WHERE id = ?",
                    (problem_id,)
                )
                row = cursor.fetchone()
                conn.close()
                
                if row:
                    problem = {
                        "id": row["id"],
                        "user_id": row["user_id"],
                        "original_text": row["original_text"],
                        "translated_text": row["translated_text"],
                        "status": row["status"],
                        "created_at": row["created_at"]
                    }
            
            if not problem:
                return None
            
            # Get collaboration plan
            plan_record = queries.get_collaboration_plan(problem_id, db_path=self.db_path)
            if plan_record:
                problem["collaboration_plan"] = json.loads(plan_record["plan_data"])
            else:
                problem["collaboration_plan"] = None
            
            # Get participants
            problem["participants"] = queries.get_participants(problem_id, db_path=self.db_path)
            
            # Get progress updates
            problem["progress_updates"] = queries.get_progress_updates(problem_id, db_path=self.db_path)
            
            return problem
            
        except Exception as e:
            return None
    
    def validate_status_transition(
        self,
        current_status: str,
        new_status: str
    ) -> Tuple[bool, str]:
        """
        Validate that a status transition follows the allowed workflow.
        
        Valid workflow: Reported → Coordinating → Fund Requested → Funded → Resolved
        
        Args:
            current_status: Current status of the problem
            new_status: Proposed new status
            
        Returns:
            Tuple of (is_valid, message)
            - is_valid: True if transition is allowed
            - message: Explanation if transition is invalid
            
        Requirements: 8.5
        """
        # Define valid status transitions
        valid_transitions = {
            "Reported": ["Coordinating"],
            "Coordinating": ["Fund Requested"],
            "Fund Requested": ["Funded"],
            "Funded": ["Resolved"],
            "Resolved": []  # Terminal state
        }
        
        # Allow staying in the same status (no-op)
        if current_status == new_status:
            return True, "Status unchanged"
        
        # Check if current status is valid
        if current_status not in valid_transitions:
            return False, f"Invalid current status: {current_status}"
        
        # Check if new status is valid
        if new_status not in valid_transitions:
            return False, f"Invalid new status: {new_status}"
        
        # Check if transition is allowed
        allowed_next_statuses = valid_transitions[current_status]
        if new_status not in allowed_next_statuses:
            if not allowed_next_statuses:
                return False, f"Cannot transition from terminal status '{current_status}'"
            return False, f"Invalid transition from '{current_status}' to '{new_status}'. Allowed: {', '.join(allowed_next_statuses)}"
        
        return True, "Valid transition"
    
    def update_status(self, problem_id: int, new_status: str) -> Tuple[bool, str]:
        """
        Update the status of a problem.
        
        Updates problem status and adds a progress update entry to track the change.
        Validates that the status transition follows the allowed workflow.
        
        Args:
            problem_id: ID of the problem to update
            new_status: New status value
            
        Returns:
            Tuple of (success, message)
            
        Requirements: 4.1, 4.5, 8.5
        """
        try:
            # Validate status
            valid_statuses = ["Reported", "Coordinating", "Fund Requested", "Funded", "Resolved"]
            if new_status not in valid_statuses:
                return False, f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            
            # Get current status
            problem = self.get_problem_details(problem_id)
            if not problem:
                return False, "Problem not found"
            
            current_status = problem["status"]
            
            # Validate status transition
            is_valid, message = self.validate_status_transition(current_status, new_status)
            if not is_valid:
                return False, message
            
            # Update problem status
            queries.update_problem_status(
                problem_id=problem_id,
                status=new_status,
                db_path=self.db_path
            )
            
            # Add progress update entry
            # Use system user (id=0) for automated status changes
            # In production, would pass actual user_id
            try:
                queries.add_progress_update(
                    problem_id=problem_id,
                    user_id=1,  # System user placeholder
                    update_text=f"Status changed to: {new_status}",
                    db_path=self.db_path
                )
            except:
                # Progress update is optional, don't fail if it errors
                pass
            
            return True, f"Status updated to {new_status}"
            
        except Exception as e:
            return False, f"Failed to update status: {str(e)}"
