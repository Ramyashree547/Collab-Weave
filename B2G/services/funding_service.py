"""
Funding Service for the Collaboration Orchestration Platform.

Manages NGO funding proposals and CSR funding decisions.
Implements cascading status updates across proposals and problems.

Requirements: 6.1, 6.2, 6.3, 6.4, 7.1, 7.4, 7.5, 7.6
"""

import json
from typing import Tuple, List, Dict, Any, Optional
from database import queries


class FundingService:
    """
    Service for managing funding proposals and CSR funding decisions.
    
    Handles NGO proposal creation, CSR proposal review, funding approval/rejection,
    and cascading status updates across the system.
    """
    
    def __init__(self, db_path: str = "collaboration_platform.db"):
        """
        Initialize the funding service.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
    
    def create_proposal(
        self,
        ngo_id: int,
        problem_id: int,
        amount: float,
        description: str,
        resources: str,
        impact: str,
        timeline: str
    ) -> Tuple[bool, Optional[int], str]:
        """
        Create a funding proposal for a problem.
        
        Validates that the user is an NGO, creates the proposal record,
        and updates the problem status to "Fund Requested".
        
        Args:
            ngo_id: ID of the NGO user creating the proposal
            problem_id: ID of the problem this proposal addresses
            amount: Requested funding amount
            description: Problem summary and proposal description
            resources: Required resources description
            impact: Expected impact description
            timeline: Project timeline description
            
        Returns:
            Tuple of (success, proposal_id, message)
            - success: True if proposal creation succeeded
            - proposal_id: ID of created proposal, or None if failed
            - message: Success or error message
            
        Requirements: 6.1, 6.2, 6.3, 6.4
        """
        try:
            # Validate NGO role
            user = queries.get_user_by_email("", self.db_path)  # Need to get user by ID
            # Workaround: query user directly from database
            from database.schema import get_connection
            conn = get_connection(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT role, subtype FROM users WHERE id = ?", (ngo_id,))
            user_row = cursor.fetchone()
            conn.close()
            
            if not user_row:
                return False, None, "User not found"
            
            if user_row["role"] != "Secondary" or user_row["subtype"] != "NGO":
                return False, None, "Only NGO users can create proposals"
            
            # Validate inputs
            if not description or not description.strip():
                return False, None, "Description is required"
            
            if not resources or not resources.strip():
                return False, None, "Resources description is required"
            
            if not impact or not impact.strip():
                return False, None, "Impact description is required"
            
            if not timeline or not timeline.strip():
                return False, None, "Timeline is required"
            
            if amount <= 0:
                return False, None, "Amount must be greater than zero"
            
            # Create proposal record
            proposal_id = queries.create_proposal(
                ngo_id=ngo_id,
                problem_id=problem_id,
                amount=amount,
                description=description,
                resources=resources,
                impact=impact,
                timeline=timeline,
                db_path=self.db_path
            )
            
            # Update problem status to "Fund Requested"
            queries.update_problem_status(
                problem_id=problem_id,
                status="Fund Requested",
                db_path=self.db_path
            )
            
            # Add progress update
            try:
                queries.add_progress_update(
                    problem_id=problem_id,
                    user_id=ngo_id,
                    update_text=f"Funding proposal created for ${amount:,.2f}",
                    db_path=self.db_path
                )
            except:
                # Progress update is optional
                pass
            
            return True, proposal_id, "Proposal created successfully"
            
        except Exception as e:
            return False, None, f"Failed to create proposal: {str(e)}"
    
    def get_proposals_for_csr(self) -> List[Dict[str, Any]]:
        """
        Retrieve all pending proposals for CSR review.
        
        Returns proposals with full problem context and collaboration plans
        to help CSR users make informed funding decisions.
        
        Returns:
            List of dictionaries containing proposal data with problem context
            
        Requirements: 7.1, 7.2, 7.3
        """
        try:
            # Get pending proposals
            proposals = queries.get_pending_proposals(db_path=self.db_path)
            
            # Enrich each proposal with problem context
            for proposal in proposals:
                problem_id = proposal["problem_id"]
                
                # Get problem details
                from database.schema import get_connection
                conn = get_connection(self.db_path)
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, user_id, original_text, translated_text, status, created_at FROM problems WHERE id = ?",
                    (problem_id,)
                )
                problem_row = cursor.fetchone()
                
                if problem_row:
                    proposal["problem"] = {
                        "id": problem_row["id"],
                        "user_id": problem_row["user_id"],
                        "original_text": problem_row["original_text"],
                        "translated_text": problem_row["translated_text"],
                        "status": problem_row["status"],
                        "created_at": problem_row["created_at"]
                    }
                    
                    # Get collaboration plan
                    plan_record = queries.get_collaboration_plan(problem_id, db_path=self.db_path)
                    if plan_record:
                        proposal["problem"]["collaboration_plan"] = json.loads(plan_record["plan_data"])
                    else:
                        proposal["problem"]["collaboration_plan"] = None
                
                # Get NGO details
                ngo_id = proposal["ngo_id"]
                cursor.execute(
                    "SELECT id, name, email FROM users WHERE id = ?",
                    (ngo_id,)
                )
                ngo_row = cursor.fetchone()
                if ngo_row:
                    proposal["ngo"] = {
                        "id": ngo_row["id"],
                        "name": ngo_row["name"],
                        "email": ngo_row["email"]
                    }
                
                conn.close()
            
            return proposals
            
        except Exception as e:
            # Return empty list on error
            return []
    
    def approve_funding(
        self,
        csr_id: int,
        proposal_id: int,
        amount: float
    ) -> Tuple[bool, str]:
        """
        Approve funding for a proposal.
        
        Creates a funding record, updates proposal status to "Approved",
        and cascades the status update to the problem (sets to "Funded").
        
        Args:
            csr_id: ID of the CSR user approving the funding
            proposal_id: ID of the proposal to approve
            amount: Approved funding amount
            
        Returns:
            Tuple of (success, message)
            
        Requirements: 7.4, 7.5
        """
        try:
            # Validate CSR role
            from database.schema import get_connection
            conn = get_connection(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT role FROM users WHERE id = ?", (csr_id,))
            user_row = cursor.fetchone()
            
            if not user_row:
                conn.close()
                return False, "User not found"
            
            if user_row["role"] != "Tertiary":
                conn.close()
                return False, "Only CSR users can approve funding"
            
            # Get proposal to find problem_id
            cursor.execute("SELECT problem_id FROM proposals WHERE id = ?", (proposal_id,))
            proposal_row = cursor.fetchone()
            conn.close()
            
            if not proposal_row:
                return False, "Proposal not found"
            
            problem_id = proposal_row["problem_id"]
            
            # Validate amount
            if amount <= 0:
                return False, "Amount must be greater than zero"
            
            # Create funding record
            funding_id = queries.create_funding(
                csr_id=csr_id,
                proposal_id=proposal_id,
                amount=amount,
                approval_status="Approved",
                db_path=self.db_path
            )
            
            # Update proposal status to "Approved"
            queries.update_proposal_status(
                proposal_id=proposal_id,
                status="Approved",
                db_path=self.db_path
            )
            
            # Update problem status to "Funded"
            queries.update_problem_status(
                problem_id=problem_id,
                status="Funded",
                db_path=self.db_path
            )
            
            # Add progress update
            try:
                queries.add_progress_update(
                    problem_id=problem_id,
                    user_id=csr_id,
                    update_text=f"Funding approved: ${amount:,.2f}",
                    db_path=self.db_path
                )
            except:
                # Progress update is optional
                pass
            
            return True, "Funding approved successfully"
            
        except Exception as e:
            return False, f"Failed to approve funding: {str(e)}"
    
    def reject_proposal(self, proposal_id: int) -> Tuple[bool, str]:
        """
        Reject a funding proposal.
        
        Updates the proposal status to "Rejected". Does not change the
        problem status, allowing the NGO to revise and resubmit.
        
        Args:
            proposal_id: ID of the proposal to reject
            
        Returns:
            Tuple of (success, message)
            
        Requirements: 7.6
        """
        try:
            # Update proposal status to "Rejected"
            queries.update_proposal_status(
                proposal_id=proposal_id,
                status="Rejected",
                db_path=self.db_path
            )
            
            # Get problem_id for progress update
            from database.schema import get_connection
            conn = get_connection(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT problem_id FROM proposals WHERE id = ?", (proposal_id,))
            proposal_row = cursor.fetchone()
            conn.close()
            
            if proposal_row:
                problem_id = proposal_row["problem_id"]
                # Add progress update
                try:
                    queries.add_progress_update(
                        problem_id=problem_id,
                        user_id=1,  # System user placeholder
                        update_text="Funding proposal rejected",
                        db_path=self.db_path
                    )
                except:
                    # Progress update is optional
                    pass
            
            return True, "Proposal rejected"
            
        except Exception as e:
            return False, f"Failed to reject proposal: {str(e)}"
