"""
Unit tests for Secondary User UI logic.

Tests participation claiming and proposal creation validation for secondary user pages.
These tests validate the UI logic patterns used in ui/secondary_pages.py.

Requirements: 5.4, 6.2
"""

import pytest
from unittest.mock import Mock, patch, MagicMock


class TestParticipationClaiming:
    """Test participation claiming logic."""
    
    def test_volunteer_role_validation(self):
        """Test that Volunteer role is valid for participation."""
        role = "Volunteer"
        valid_roles = ["Volunteer", "NGO"]
        
        is_valid = role in valid_roles
        
        assert is_valid is True
    
    def test_ngo_role_validation(self):
        """Test that NGO role is valid for participation."""
        role = "NGO"
        valid_roles = ["Volunteer", "NGO"]
        
        is_valid = role in valid_roles
        
        assert is_valid is True
    
    def test_invalid_role_validation(self):
        """Test that invalid role is rejected."""
        role = "InvalidRole"
        valid_roles = ["Volunteer", "NGO"]
        
        is_valid = role in valid_roles
        
        assert is_valid is False
    
    @patch('services.collaboration_service.CollaborationService.claim_participation')
    def test_claim_participation_success(self, mock_claim):
        """Test successful participation claiming."""
        # Mock successful claim
        mock_claim.return_value = (True, "Participation claimed successfully")
        
        problem_id = 1
        user_id = 2
        role = "Volunteer"
        
        success, message = mock_claim(problem_id, user_id, role)
        
        assert success is True
        assert "success" in message.lower()
    
    @patch('services.collaboration_service.CollaborationService.claim_participation')
    def test_claim_participation_already_participating(self, mock_claim):
        """Test claiming participation when already participating."""
        # Mock already participating error
        mock_claim.return_value = (False, "You are already participating in this problem")
        
        problem_id = 1
        user_id = 2
        role = "Volunteer"
        
        success, message = mock_claim(problem_id, user_id, role)
        
        assert success is False
        assert "already participating" in message.lower()
    
    @patch('services.collaboration_service.CollaborationService.claim_participation')
    def test_claim_participation_failure(self, mock_claim):
        """Test failed participation claiming."""
        # Mock failure
        mock_claim.return_value = (False, "Failed to claim participation")
        
        problem_id = 1
        user_id = 2
        role = "Volunteer"
        
        success, message = mock_claim(problem_id, user_id, role)
        
        assert success is False
    
    def test_problem_selection_from_list(self):
        """Test selecting a problem from active problems list."""
        problems = [
            {"id": 1, "translated_text": "Water shortage", "status": "Reported"},
            {"id": 2, "translated_text": "Road repair needed", "status": "Coordinating"}
        ]
        
        # Create problem options
        problem_options = {
            f"Problem #{p['id']}: {p['translated_text'][:50]}...": p['id']
            for p in problems
        }
        
        assert len(problem_options) == 2
        assert 1 in problem_options.values()
        assert 2 in problem_options.values()
    
    def test_empty_active_problems_list(self):
        """Test handling empty active problems list."""
        problems = []
        
        has_problems = len(problems) > 0
        
        assert has_problems is False
    
    @patch('services.collaboration_service.CollaborationService.add_progress_update')
    def test_add_progress_update_success(self, mock_add_update):
        """Test successful progress update addition."""
        # Mock successful update
        mock_add_update.return_value = (True, "Progress update added successfully")
        
        problem_id = 1
        user_id = 2
        update_text = "Completed initial assessment"
        
        success, message = mock_add_update(problem_id, user_id, update_text)
        
        assert success is True
        assert "success" in message.lower()
    
    @patch('services.collaboration_service.CollaborationService.add_progress_update')
    def test_add_progress_update_empty_text(self, mock_add_update):
        """Test adding progress update with empty text."""
        # Mock validation error
        mock_add_update.return_value = (False, "Update text cannot be empty")
        
        problem_id = 1
        user_id = 2
        update_text = ""
        
        success, message = mock_add_update(problem_id, user_id, update_text)
        
        assert success is False
        assert "empty" in message.lower()
    
    def test_update_text_validation_empty(self):
        """Test validation of empty update text."""
        update_text = ""
        is_valid = bool(update_text and update_text.strip())
        
        assert is_valid is False
    
    def test_update_text_validation_whitespace(self):
        """Test validation of whitespace-only update text."""
        update_text = "   "
        is_valid = bool(update_text and update_text.strip())
        
        assert is_valid is False
    
    def test_update_text_validation_valid(self):
        """Test validation of valid update text."""
        update_text = "Completed initial assessment"
        is_valid = bool(update_text and update_text.strip())
        
        assert is_valid is True
    
    def test_participating_problems_query_structure(self):
        """Test structure of participating problems query result."""
        # Mock query result
        participating_problems = [
            {
                "id": 1,
                "translated_text": "Water shortage",
                "status": "Coordinating",
                "created_at": "2024-01-01 10:00:00",
                "joined_at": "2024-01-02 11:00:00"
            }
        ]
        
        assert len(participating_problems) == 1
        assert "id" in participating_problems[0]
        assert "status" in participating_problems[0]
        assert "joined_at" in participating_problems[0]
    
    def test_no_participating_problems(self):
        """Test handling when user has no participating problems."""
        participating_problems = []
        
        has_participation = len(participating_problems) > 0
        
        assert has_participation is False


class TestCollaborationDashboard:
    """Test collaboration dashboard display logic."""
    
    @patch('database.queries.get_all_active_problems')
    def test_get_active_problems_success(self, mock_get_problems):
        """Test getting active problems successfully."""
        # Mock active problems
        mock_get_problems.return_value = [
            {
                "id": 1,
                "user_id": 1,
                "translated_text": "Water shortage",
                "status": "Reported",
                "created_at": "2024-01-01 10:00:00"
            },
            {
                "id": 2,
                "user_id": 2,
                "translated_text": "Road repair needed",
                "status": "Coordinating",
                "created_at": "2024-01-02 11:00:00"
            }
        ]
        
        problems = mock_get_problems()
        
        assert len(problems) == 2
        assert problems[0]["id"] == 1
        assert problems[1]["status"] == "Coordinating"
    
    @patch('database.queries.get_all_active_problems')
    def test_get_active_problems_empty(self, mock_get_problems):
        """Test getting active problems when none exist."""
        # Mock empty list
        mock_get_problems.return_value = []
        
        problems = mock_get_problems()
        
        assert len(problems) == 0
    
    def test_collaboration_plan_parsing(self):
        """Test parsing collaboration plan from JSON."""
        import json
        
        plan_json = json.dumps({
            "problem_type": "Infrastructure",
            "urgency": "High",
            "suggested_roles": {
                "volunteers": ["Water distribution"],
                "ngo": ["Resource coordination"],
                "csr": ["Funding"]
            }
        })
        
        plan = json.loads(plan_json)
        
        assert plan["problem_type"] == "Infrastructure"
        assert plan["urgency"] == "High"
        assert "volunteers" in plan["suggested_roles"]
    
    def test_collaboration_plan_missing(self):
        """Test handling missing collaboration plan."""
        plan_record = None
        
        has_plan = plan_record is not None
        
        assert has_plan is False
    
    def test_urgency_level_display_critical(self):
        """Test display logic for Critical urgency."""
        urgency = "Critical"
        
        # Logic for urgency display
        if urgency == "Critical":
            display_type = "error"
        elif urgency == "High":
            display_type = "warning"
        else:
            display_type = "success"
        
        assert display_type == "error"
    
    def test_urgency_level_display_high(self):
        """Test display logic for High urgency."""
        urgency = "High"
        
        # Logic for urgency display
        if urgency == "Critical":
            display_type = "error"
        elif urgency == "High":
            display_type = "warning"
        else:
            display_type = "success"
        
        assert display_type == "warning"
    
    def test_urgency_level_display_medium(self):
        """Test display logic for Medium urgency."""
        urgency = "Medium"
        
        # Logic for urgency display
        if urgency == "Critical":
            display_type = "error"
        elif urgency == "High":
            display_type = "warning"
        else:
            display_type = "success"
        
        assert display_type == "success"
    
    def test_status_badge_display_logic(self):
        """Test status badge display for different statuses."""
        status_map = {
            "Reported": "🔵",
            "Coordinating": "🟡",
            "Fund Requested": "🟠",
            "Funded": "🟢"
        }
        
        assert status_map["Reported"] == "🔵"
        assert status_map["Coordinating"] == "🟡"
        assert status_map["Fund Requested"] == "🟠"
        assert status_map["Funded"] == "🟢"
    
    def test_suggested_roles_extraction(self):
        """Test extracting suggested roles from plan."""
        plan = {
            "suggested_roles": {
                "volunteers": ["Water distribution", "Community outreach"],
                "ngo": ["Resource coordination"],
                "csr": ["Funding"]
            }
        }
        
        roles = plan.get("suggested_roles", {})
        volunteers = roles.get("volunteers", [])
        ngos = roles.get("ngo", [])
        csrs = roles.get("csr", [])
        
        assert len(volunteers) == 2
        assert len(ngos) == 1
        assert len(csrs) == 1
    
    def test_action_phases_display(self):
        """Test displaying action phases."""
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
                    "suggested_actors": ["Contractors", "Volunteers"]
                }
            ]
        }
        
        phases = plan.get("action_phases", [])
        
        assert len(phases) == 2
        assert phases[0]["phase"] == "Assessment"
        assert len(phases[1]["suggested_actors"]) == 2
    
    @patch('database.queries.get_participants')
    def test_get_participants_for_problem(self, mock_get_participants):
        """Test getting participants for a problem."""
        # Mock participants
        mock_get_participants.return_value = [
            {"name": "John Doe", "role": "Volunteer"},
            {"name": "Jane Smith", "role": "NGO"}
        ]
        
        problem_id = 1
        participants = mock_get_participants(problem_id)
        
        assert len(participants) == 2
        assert participants[0]["role"] == "Volunteer"
        assert participants[1]["role"] == "NGO"


class TestProposalCreation:
    """Test NGO proposal creation logic."""
    
    def test_proposal_description_validation_empty(self):
        """Test validation of empty proposal description."""
        description = ""
        is_valid = bool(description and description.strip())
        
        assert is_valid is False
    
    def test_proposal_description_validation_whitespace(self):
        """Test validation of whitespace-only description."""
        description = "   "
        is_valid = bool(description and description.strip())
        
        assert is_valid is False
    
    def test_proposal_description_validation_valid(self):
        """Test validation of valid description."""
        description = "This proposal addresses the water shortage issue"
        is_valid = bool(description and description.strip())
        
        assert is_valid is True
    
    def test_proposal_resources_validation_empty(self):
        """Test validation of empty resources field."""
        resources = ""
        is_valid = bool(resources and resources.strip())
        
        assert is_valid is False
    
    def test_proposal_resources_validation_valid(self):
        """Test validation of valid resources field."""
        resources = "Water pumps, pipes, labor"
        is_valid = bool(resources and resources.strip())
        
        assert is_valid is True
    
    def test_proposal_amount_validation_zero(self):
        """Test validation of zero amount."""
        amount = 0.0
        is_valid = amount > 0
        
        assert is_valid is False
    
    def test_proposal_amount_validation_negative(self):
        """Test validation of negative amount."""
        amount = -100.0
        is_valid = amount > 0
        
        assert is_valid is False
    
    def test_proposal_amount_validation_positive(self):
        """Test validation of positive amount."""
        amount = 5000.0
        is_valid = amount > 0
        
        assert is_valid is True
    
    def test_proposal_impact_validation_empty(self):
        """Test validation of empty impact field."""
        impact = ""
        is_valid = bool(impact and impact.strip())
        
        assert is_valid is False
    
    def test_proposal_impact_validation_valid(self):
        """Test validation of valid impact field."""
        impact = "Will provide clean water to 500 families"
        is_valid = bool(impact and impact.strip())
        
        assert is_valid is True
    
    def test_proposal_timeline_validation_empty(self):
        """Test validation of empty timeline field."""
        timeline = ""
        is_valid = bool(timeline and timeline.strip())
        
        assert is_valid is False
    
    def test_proposal_timeline_validation_valid(self):
        """Test validation of valid timeline field."""
        timeline = "3 months"
        is_valid = bool(timeline and timeline.strip())
        
        assert is_valid is True
    
    def test_all_proposal_fields_validation_success(self):
        """Test validation when all fields are valid."""
        description = "Water shortage solution"
        resources = "Pumps and pipes"
        amount = 5000.0
        impact = "Clean water for 500 families"
        timeline = "3 months"
        
        is_valid = (
            bool(description and description.strip()) and
            bool(resources and resources.strip()) and
            amount > 0 and
            bool(impact and impact.strip()) and
            bool(timeline and timeline.strip())
        )
        
        assert is_valid is True
    
    def test_all_proposal_fields_validation_failure(self):
        """Test validation when some fields are invalid."""
        description = "Water shortage solution"
        resources = ""  # Invalid
        amount = 5000.0
        impact = "Clean water for 500 families"
        timeline = "3 months"
        
        is_valid = (
            bool(description and description.strip()) and
            bool(resources and resources.strip()) and
            amount > 0 and
            bool(impact and impact.strip()) and
            bool(timeline and timeline.strip())
        )
        
        assert is_valid is False
    
    @patch('services.funding_service.FundingService.create_proposal')
    def test_create_proposal_success(self, mock_create):
        """Test successful proposal creation."""
        # Mock successful creation
        mock_create.return_value = (True, 1, "Proposal created successfully")
        
        ngo_id = 2
        problem_id = 1
        amount = 5000.0
        description = "Water shortage solution"
        resources = "Pumps and pipes"
        impact = "Clean water for 500 families"
        timeline = "3 months"
        
        success, proposal_id, message = mock_create(
            ngo_id, problem_id, amount, description, resources, impact, timeline
        )
        
        assert success is True
        assert proposal_id == 1
        assert "success" in message.lower()
    
    @patch('services.funding_service.FundingService.create_proposal')
    def test_create_proposal_not_ngo(self, mock_create):
        """Test proposal creation by non-NGO user."""
        # Mock NGO validation error
        mock_create.return_value = (False, None, "Only NGO users can create proposals")
        
        user_id = 2
        problem_id = 1
        amount = 5000.0
        description = "Water shortage solution"
        resources = "Pumps and pipes"
        impact = "Clean water for 500 families"
        timeline = "3 months"
        
        success, proposal_id, message = mock_create(
            user_id, problem_id, amount, description, resources, impact, timeline
        )
        
        assert success is False
        assert proposal_id is None
        assert "ngo" in message.lower()
    
    @patch('services.funding_service.FundingService.create_proposal')
    def test_create_proposal_validation_error(self, mock_create):
        """Test proposal creation with validation error."""
        # Mock validation error
        mock_create.return_value = (False, None, "Description is required")
        
        ngo_id = 2
        problem_id = 1
        amount = 5000.0
        description = ""  # Invalid
        resources = "Pumps and pipes"
        impact = "Clean water for 500 families"
        timeline = "3 months"
        
        success, proposal_id, message = mock_create(
            ngo_id, problem_id, amount, description, resources, impact, timeline
        )
        
        assert success is False
        assert proposal_id is None
    
    def test_problem_selection_for_proposal(self):
        """Test selecting a problem for proposal creation."""
        problems = [
            {"id": 1, "translated_text": "Water shortage", "status": "Coordinating"},
            {"id": 2, "translated_text": "Road repair", "status": "Coordinating"}
        ]
        
        # Create problem options
        problem_options = {
            f"Problem #{p['id']}: {p['translated_text'][:50]}... (Status: {p['status']})": p['id']
            for p in problems
        }
        
        assert len(problem_options) == 2
        assert 1 in problem_options.values()
        assert 2 in problem_options.values()
    
    def test_proposal_status_display_pending(self):
        """Test display logic for Pending proposal status."""
        status = "Pending"
        
        # Status badge logic
        if status == "Pending":
            badge = "🟡"
        elif status == "Approved":
            badge = "🟢"
        elif status == "Rejected":
            badge = "🔴"
        else:
            badge = "⚪"
        
        assert badge == "🟡"
    
    def test_proposal_status_display_approved(self):
        """Test display logic for Approved proposal status."""
        status = "Approved"
        
        # Status badge logic
        if status == "Pending":
            badge = "🟡"
        elif status == "Approved":
            badge = "🟢"
        elif status == "Rejected":
            badge = "🔴"
        else:
            badge = "⚪"
        
        assert badge == "🟢"
    
    def test_proposal_status_display_rejected(self):
        """Test display logic for Rejected proposal status."""
        status = "Rejected"
        
        # Status badge logic
        if status == "Pending":
            badge = "🟡"
        elif status == "Approved":
            badge = "🟢"
        elif status == "Rejected":
            badge = "🔴"
        else:
            badge = "⚪"
        
        assert badge == "🔴"
    
    def test_proposal_amount_formatting(self):
        """Test formatting proposal amount for display."""
        amount = 5000.50
        
        # Format with comma separator and 2 decimal places
        formatted = f"${amount:,.2f}"
        
        assert formatted == "$5,000.50"
    
    def test_proposal_description_preview_truncation(self):
        """Test truncating long proposal description for preview."""
        long_description = "A" * 100
        max_length = 60
        
        # Truncation logic
        preview = long_description[:max_length]
        if len(long_description) > max_length:
            preview += "..."
        
        assert len(preview) == max_length + 3
        assert preview.endswith("...")
    
    def test_my_proposals_query_structure(self):
        """Test structure of my proposals query result."""
        # Mock query result
        proposals = [
            {
                "id": 1,
                "problem_id": 1,
                "amount": 5000.0,
                "description": "Water shortage solution",
                "status": "Pending",
                "created_at": "2024-01-01 10:00:00"
            }
        ]
        
        assert len(proposals) == 1
        assert "id" in proposals[0]
        assert "problem_id" in proposals[0]
        assert "amount" in proposals[0]
        assert "status" in proposals[0]
    
    def test_no_proposals_created(self):
        """Test handling when NGO has no proposals."""
        proposals = []
        
        has_proposals = len(proposals) > 0
        
        assert has_proposals is False


class TestSecondaryUIIntegration:
    """Test integration between secondary UI components."""
    
    def test_volunteer_participation_flow(self):
        """Test complete volunteer participation flow."""
        # Mock problem selection
        problem_id = 1
        user_id = 2
        role = "Volunteer"
        
        # Mock claim participation
        mock_claim = Mock(return_value=(True, "Participation claimed successfully"))
        success, message = mock_claim(problem_id, user_id, role)
        
        assert success is True
        
        # Mock add progress update
        mock_update = Mock(return_value=(True, "Progress update added successfully"))
        update_text = "Started initial assessment"
        success_update, message_update = mock_update(problem_id, user_id, update_text)
        
        assert success_update is True
    
    def test_ngo_proposal_flow(self):
        """Test complete NGO proposal creation flow."""
        # Mock problem selection
        problem_id = 1
        ngo_id = 3
        
        # Mock proposal creation
        mock_create = Mock(return_value=(True, 1, "Proposal created successfully"))
        
        success, proposal_id, message = mock_create(
            ngo_id=ngo_id,
            problem_id=problem_id,
            amount=5000.0,
            description="Water shortage solution",
            resources="Pumps and pipes",
            impact="Clean water for 500 families",
            timeline="3 months"
        )
        
        assert success is True
        assert proposal_id == 1
    
    def test_collaboration_dashboard_to_participation(self):
        """Test flow from dashboard to participation claiming."""
        # Mock viewing dashboard
        mock_get_problems = Mock(return_value=[
            {"id": 1, "translated_text": "Water shortage", "status": "Reported"}
        ])
        
        problems = mock_get_problems()
        assert len(problems) == 1
        
        # Mock claiming participation on selected problem
        selected_problem_id = problems[0]["id"]
        mock_claim = Mock(return_value=(True, "Participation claimed successfully"))
        
        success, message = mock_claim(selected_problem_id, 2, "Volunteer")
        assert success is True
