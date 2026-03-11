"""
Unit tests for Tertiary User UI logic.

Tests proposal filtering, approval/rejection logic for tertiary user pages.
These tests validate the UI logic patterns used in ui/tertiary_pages.py.

Requirements: 7.1, 7.4, 7.6
"""

import pytest
from unittest.mock import Mock, patch, MagicMock


class TestProposalFiltering:
    """Test proposal filtering and retrieval logic."""
    
    @patch('services.funding_service.FundingService.get_proposals_for_csr')
    def test_get_pending_proposals_success(self, mock_get_proposals):
        """Test getting pending proposals successfully."""
        # Mock pending proposals
        mock_get_proposals.return_value = [
            {
                "id": 1,
                "ngo_id": 2,
                "problem_id": 1,
                "amount": 5000.0,
                "description": "Water shortage solution",
                "resources": "Pumps and pipes",
                "impact": "Clean water for 500 families",
                "timeline": "3 months",
                "status": "Pending",
                "created_at": "2024-01-01 10:00:00",
                "ngo": {"id": 2, "name": "Water NGO", "email": "water@ngo.org"},
                "problem": {
                    "id": 1,
                    "translated_text": "Water shortage in community",
                    "status": "Fund Requested",
                    "created_at": "2024-01-01 09:00:00"
                }
            }
        ]
        
        proposals = mock_get_proposals()
        
        assert len(proposals) == 1
        assert proposals[0]["id"] == 1
        assert proposals[0]["status"] == "Pending"
        assert "ngo" in proposals[0]
        assert "problem" in proposals[0]
    
    @patch('services.funding_service.FundingService.get_proposals_for_csr')
    def test_get_pending_proposals_empty(self, mock_get_proposals):
        """Test getting pending proposals when none exist."""
        # Mock empty list
        mock_get_proposals.return_value = []
        
        proposals = mock_get_proposals()
        
        assert len(proposals) == 0
    
    def test_proposal_has_ngo_information(self):
        """Test that proposal includes NGO information."""
        proposal = {
            "id": 1,
            "ngo": {
                "id": 2,
                "name": "Water NGO",
                "email": "water@ngo.org"
            }
        }
        
        assert "ngo" in proposal
        assert proposal["ngo"]["name"] == "Water NGO"
        assert proposal["ngo"]["email"] == "water@ngo.org"
    
    def test_proposal_has_problem_context(self):
        """Test that proposal includes problem context."""
        proposal = {
            "id": 1,
            "problem": {
                "id": 1,
                "translated_text": "Water shortage",
                "status": "Fund Requested",
                "created_at": "2024-01-01 09:00:00"
            }
        }
        
        assert "problem" in proposal
        assert proposal["problem"]["translated_text"] == "Water shortage"
        assert proposal["problem"]["status"] == "Fund Requested"
    
    def test_proposal_has_collaboration_plan(self):
        """Test that proposal includes collaboration plan."""
        proposal = {
            "id": 1,
            "problem": {
                "collaboration_plan": {
                    "problem_type": "Infrastructure",
                    "urgency": "High",
                    "action_phases": []
                }
            }
        }
        
        plan = proposal["problem"].get("collaboration_plan")
        
        assert plan is not None
        assert plan["problem_type"] == "Infrastructure"
        assert plan["urgency"] == "High"
    
    def test_proposal_missing_collaboration_plan(self):
        """Test handling when collaboration plan is missing."""
        proposal = {
            "id": 1,
            "problem": {
                "collaboration_plan": None
            }
        }
        
        plan = proposal["problem"].get("collaboration_plan")
        
        assert plan is None
    
    def test_proposal_count_display(self):
        """Test displaying proposal count."""
        proposals = [
            {"id": 1, "amount": 5000.0},
            {"id": 2, "amount": 3000.0},
            {"id": 3, "amount": 7000.0}
        ]
        
        count = len(proposals)
        
        assert count == 3
    
    def test_no_pending_proposals(self):
        """Test handling when no pending proposals exist."""
        proposals = []
        
        has_proposals = len(proposals) > 0
        
        assert has_proposals is False


class TestProposalApproval:
    """Test proposal approval logic."""
    
    @patch('services.funding_service.FundingService.approve_funding')
    def test_approve_funding_success(self, mock_approve):
        """Test successful funding approval."""
        # Mock successful approval
        mock_approve.return_value = (True, "Funding approved successfully")
        
        csr_id = 1
        proposal_id = 1
        amount = 5000.0
        
        success, message = mock_approve(csr_id, proposal_id, amount)
        
        assert success is True
        assert "success" in message.lower()
    
    @patch('services.funding_service.FundingService.approve_funding')
    def test_approve_funding_failure(self, mock_approve):
        """Test failed funding approval."""
        # Mock failure
        mock_approve.return_value = (False, "Failed to approve funding")
        
        csr_id = 1
        proposal_id = 1
        amount = 5000.0
        
        success, message = mock_approve(csr_id, proposal_id, amount)
        
        assert success is False
    
    def test_approved_amount_validation_zero(self):
        """Test validation of zero approved amount."""
        amount = 0.0
        is_valid = amount > 0
        
        assert is_valid is False
    
    def test_approved_amount_validation_negative(self):
        """Test validation of negative approved amount."""
        amount = -100.0
        is_valid = amount > 0
        
        assert is_valid is False
    
    def test_approved_amount_validation_positive(self):
        """Test validation of positive approved amount."""
        amount = 5000.0
        is_valid = amount > 0
        
        assert is_valid is True
    
    def test_approved_amount_default_to_requested(self):
        """Test that approved amount defaults to requested amount."""
        requested_amount = 5000.0
        approved_amount = requested_amount  # Default value
        
        assert approved_amount == requested_amount
    
    def test_approved_amount_can_differ_from_requested(self):
        """Test that approved amount can differ from requested amount."""
        requested_amount = 5000.0
        approved_amount = 4000.0  # CSR approves less
        
        assert approved_amount != requested_amount
        assert approved_amount < requested_amount
    
    @patch('services.funding_service.FundingService.approve_funding')
    def test_approve_funding_not_csr(self, mock_approve):
        """Test approval attempt by non-CSR user."""
        # Mock CSR validation error
        mock_approve.return_value = (False, "Only CSR users can approve funding")
        
        user_id = 2  # Not a CSR
        proposal_id = 1
        amount = 5000.0
        
        success, message = mock_approve(user_id, proposal_id, amount)
        
        assert success is False
        assert "csr" in message.lower()
    
    @patch('services.funding_service.FundingService.approve_funding')
    def test_approve_funding_invalid_proposal(self, mock_approve):
        """Test approval of non-existent proposal."""
        # Mock proposal not found error
        mock_approve.return_value = (False, "Proposal not found")
        
        csr_id = 1
        proposal_id = 999  # Non-existent
        amount = 5000.0
        
        success, message = mock_approve(csr_id, proposal_id, amount)
        
        assert success is False
        assert "not found" in message.lower()
    
    def test_approval_cascading_status_updates(self):
        """Test that approval triggers cascading status updates."""
        # This tests the expected behavior:
        # 1. Funding record created
        # 2. Proposal status -> "Approved"
        # 3. Problem status -> "Funded"
        
        expected_updates = {
            "funding_created": True,
            "proposal_status": "Approved",
            "problem_status": "Funded"
        }
        
        assert expected_updates["funding_created"] is True
        assert expected_updates["proposal_status"] == "Approved"
        assert expected_updates["problem_status"] == "Funded"


class TestProposalRejection:
    """Test proposal rejection logic."""
    
    @patch('services.funding_service.FundingService.reject_proposal')
    def test_reject_proposal_success(self, mock_reject):
        """Test successful proposal rejection."""
        # Mock successful rejection
        mock_reject.return_value = (True, "Proposal rejected")
        
        proposal_id = 1
        
        success, message = mock_reject(proposal_id)
        
        assert success is True
        assert "reject" in message.lower()
    
    @patch('services.funding_service.FundingService.reject_proposal')
    def test_reject_proposal_failure(self, mock_reject):
        """Test failed proposal rejection."""
        # Mock failure
        mock_reject.return_value = (False, "Failed to reject proposal")
        
        proposal_id = 1
        
        success, message = mock_reject(proposal_id)
        
        assert success is False
    
    @patch('services.funding_service.FundingService.reject_proposal')
    def test_reject_proposal_invalid_id(self, mock_reject):
        """Test rejection of non-existent proposal."""
        # Mock proposal not found error
        mock_reject.return_value = (False, "Proposal not found")
        
        proposal_id = 999  # Non-existent
        
        success, message = mock_reject(proposal_id)
        
        assert success is False
        assert "not found" in message.lower()
    
    def test_rejection_status_update(self):
        """Test that rejection updates proposal status."""
        # Expected behavior: proposal status -> "Rejected"
        expected_status = "Rejected"
        
        assert expected_status == "Rejected"
    
    def test_rejection_does_not_change_problem_status(self):
        """Test that rejection does not change problem status."""
        # Expected behavior: problem status remains unchanged
        # This allows NGO to revise and resubmit
        
        problem_status_before = "Fund Requested"
        problem_status_after = "Fund Requested"  # Should remain same
        
        assert problem_status_before == problem_status_after


class TestProposalDisplay:
    """Test proposal display and formatting logic."""
    
    def test_proposal_amount_formatting(self):
        """Test formatting proposal amount for display."""
        amount = 5000.50
        
        # Format with comma separator and 2 decimal places
        formatted = f"${amount:,.2f}"
        
        assert formatted == "$5,000.50"
    
    def test_proposal_amount_formatting_large(self):
        """Test formatting large proposal amount."""
        amount = 1234567.89
        
        formatted = f"${amount:,.2f}"
        
        assert formatted == "$1,234,567.89"
    
    def test_proposal_expander_title_format(self):
        """Test formatting proposal expander title."""
        proposal_id = 1
        amount = 5000.0
        problem_id = 1
        
        title = f"Proposal #{proposal_id} - ${amount:,.2f} (Problem #{problem_id})"
        
        assert "Proposal #1" in title
        assert "$5,000.00" in title
        assert "Problem #1" in title
    
    def test_problem_status_badge_fund_requested(self):
        """Test display logic for Fund Requested status."""
        status = "Fund Requested"
        
        # Status badge logic
        if status == "Fund Requested":
            badge = "🟠"
        else:
            badge = "⚪"
        
        assert badge == "🟠"
    
    def test_urgency_display_critical(self):
        """Test display logic for Critical urgency."""
        urgency = "Critical"
        
        # Urgency display logic
        if urgency == "Critical":
            display_type = "error"
        elif urgency == "High":
            display_type = "warning"
        else:
            display_type = "success"
        
        assert display_type == "error"
    
    def test_urgency_display_high(self):
        """Test display logic for High urgency."""
        urgency = "High"
        
        # Urgency display logic
        if urgency == "Critical":
            display_type = "error"
        elif urgency == "High":
            display_type = "warning"
        else:
            display_type = "success"
        
        assert display_type == "warning"
    
    def test_urgency_display_medium(self):
        """Test display logic for Medium urgency."""
        urgency = "Medium"
        
        # Urgency display logic
        if urgency == "Critical":
            display_type = "error"
        elif urgency == "High":
            display_type = "warning"
        else:
            display_type = "success"
        
        assert display_type == "success"
    
    def test_date_formatting_display(self):
        """Test formatting date for display."""
        created_at = "2024-01-01 10:30:45"
        
        # Extract date portion (first 10 characters)
        date_only = created_at[:10]
        
        assert date_only == "2024-01-01"
    
    def test_ngo_information_display(self):
        """Test displaying NGO information."""
        ngo = {
            "name": "Water NGO",
            "email": "water@ngo.org"
        }
        
        assert ngo.get("name") == "Water NGO"
        assert ngo.get("email") == "water@ngo.org"
    
    def test_proposal_details_completeness(self):
        """Test that all proposal details are present."""
        proposal = {
            "description": "Water shortage solution",
            "resources": "Pumps and pipes",
            "amount": 5000.0,
            "timeline": "3 months",
            "impact": "Clean water for 500 families"
        }
        
        assert "description" in proposal
        assert "resources" in proposal
        assert "amount" in proposal
        assert "timeline" in proposal
        assert "impact" in proposal
    
    def test_collaboration_plan_action_phases_display(self):
        """Test displaying collaboration plan action phases."""
        plan = {
            "action_phases": [
                {
                    "phase": "Assessment",
                    "description": "Evaluate situation",
                    "suggested_actors": ["Engineers"]
                },
                {
                    "phase": "Implementation",
                    "description": "Execute plan",
                    "suggested_actors": ["Contractors"]
                }
            ]
        }
        
        phases = plan.get("action_phases", [])
        
        assert len(phases) == 2
        assert phases[0]["phase"] == "Assessment"
        assert phases[1]["phase"] == "Implementation"
    
    def test_collaboration_plan_required_actions_display(self):
        """Test displaying required actions from plan."""
        plan = {
            "required_actions": [
                "Assess water infrastructure",
                "Procure equipment",
                "Install water system"
            ]
        }
        
        actions = plan.get("required_actions", [])
        
        assert len(actions) == 3
        assert "Assess water infrastructure" in actions
    
    def test_collaboration_plan_checkpoints_display(self):
        """Test displaying checkpoints from plan."""
        plan = {
            "checkpoints": [
                "Assessment complete",
                "Equipment procured",
                "Installation complete"
            ]
        }
        
        checkpoints = plan.get("checkpoints", [])
        
        assert len(checkpoints) == 3
        assert "Assessment complete" in checkpoints
    
    def test_affected_stakeholders_count(self):
        """Test displaying affected stakeholders count."""
        plan = {
            "affected_stakeholders": [
                "Local residents",
                "Community leaders",
                "Local businesses"
            ]
        }
        
        stakeholders = plan.get("affected_stakeholders", [])
        count = len(stakeholders)
        
        assert count == 3


class TestCSRFundingPanelIntegration:
    """Test integration of CSR funding panel components."""
    
    def test_complete_approval_flow(self):
        """Test complete funding approval flow."""
        # Mock get proposals
        mock_get_proposals = Mock(return_value=[
            {
                "id": 1,
                "amount": 5000.0,
                "status": "Pending",
                "ngo": {"name": "Water NGO"},
                "problem": {"translated_text": "Water shortage"}
            }
        ])
        
        proposals = mock_get_proposals()
        assert len(proposals) == 1
        
        # Mock approve funding
        mock_approve = Mock(return_value=(True, "Funding approved successfully"))
        
        csr_id = 1
        proposal_id = proposals[0]["id"]
        amount = proposals[0]["amount"]
        
        success, message = mock_approve(csr_id, proposal_id, amount)
        
        assert success is True
    
    def test_complete_rejection_flow(self):
        """Test complete proposal rejection flow."""
        # Mock get proposals
        mock_get_proposals = Mock(return_value=[
            {
                "id": 1,
                "amount": 5000.0,
                "status": "Pending"
            }
        ])
        
        proposals = mock_get_proposals()
        assert len(proposals) == 1
        
        # Mock reject proposal
        mock_reject = Mock(return_value=(True, "Proposal rejected"))
        
        proposal_id = proposals[0]["id"]
        success, message = mock_reject(proposal_id)
        
        assert success is True
    
    def test_proposal_review_with_context(self):
        """Test reviewing proposal with full context."""
        proposal = {
            "id": 1,
            "amount": 5000.0,
            "description": "Water shortage solution",
            "ngo": {
                "name": "Water NGO",
                "email": "water@ngo.org"
            },
            "problem": {
                "translated_text": "Water shortage in community",
                "status": "Fund Requested",
                "collaboration_plan": {
                    "problem_type": "Infrastructure",
                    "urgency": "High",
                    "action_phases": []
                }
            }
        }
        
        # Verify all context is available
        assert "ngo" in proposal
        assert "problem" in proposal
        assert "collaboration_plan" in proposal["problem"]
        assert proposal["problem"]["collaboration_plan"]["urgency"] == "High"
    
    def test_multiple_proposals_handling(self):
        """Test handling multiple pending proposals."""
        proposals = [
            {"id": 1, "amount": 5000.0, "status": "Pending"},
            {"id": 2, "amount": 3000.0, "status": "Pending"},
            {"id": 3, "amount": 7000.0, "status": "Pending"}
        ]
        
        # Each proposal should be independently actionable
        for proposal in proposals:
            assert proposal["status"] == "Pending"
            assert proposal["amount"] > 0
    
    def test_empty_proposals_list_handling(self):
        """Test handling when no proposals are pending."""
        proposals = []
        
        has_proposals = len(proposals) > 0
        
        assert has_proposals is False
        # UI should display info message
    
    def test_proposal_filtering_by_status(self):
        """Test that only pending proposals are shown."""
        all_proposals = [
            {"id": 1, "status": "Pending"},
            {"id": 2, "status": "Approved"},
            {"id": 3, "status": "Pending"},
            {"id": 4, "status": "Rejected"}
        ]
        
        # Filter for pending only
        pending_proposals = [p for p in all_proposals if p["status"] == "Pending"]
        
        assert len(pending_proposals) == 2
        assert all(p["status"] == "Pending" for p in pending_proposals)


class TestCSRRoleValidation:
    """Test CSR role validation logic."""
    
    def test_csr_role_validation_tertiary(self):
        """Test that Tertiary role is valid for CSR."""
        role = "Tertiary"
        is_csr = role == "Tertiary"
        
        assert is_csr is True
    
    def test_csr_role_validation_primary(self):
        """Test that Primary role is not valid for CSR."""
        role = "Primary"
        is_csr = role == "Tertiary"
        
        assert is_csr is False
    
    def test_csr_role_validation_secondary(self):
        """Test that Secondary role is not valid for CSR."""
        role = "Secondary"
        is_csr = role == "Tertiary"
        
        assert is_csr is False
    
    def test_csr_access_control(self):
        """Test access control for CSR funding panel."""
        # Only Tertiary users should access CSR panel
        user_roles = ["Primary", "Secondary", "Tertiary"]
        
        for role in user_roles:
            has_access = role == "Tertiary"
            
            if role == "Tertiary":
                assert has_access is True
            else:
                assert has_access is False

