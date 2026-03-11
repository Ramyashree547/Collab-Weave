"""
Integration tests for cross-role visibility.

Tests that updates and status changes are visible across different user roles:
- Primary users see updates from Secondary/Tertiary users
- Status changes propagate correctly to all stakeholders
- Progress updates are visible to all relevant parties

Requirements: 4.3, 4.4, 7.7, 8.2
"""

import os
import tempfile
import pytest
from database.schema import create_tables, get_connection
from services.auth_service import AuthService
from services.problem_service import ProblemService
from services.collaboration_service import CollaborationService
from services.funding_service import FundingService
from database import queries


@pytest.fixture
def test_db():
    """Create a temporary test database."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    # Initialize the database schema
    create_tables(db_path)
    
    yield db_path
    
    # Cleanup
    os.unlink(db_path)


class TestCrossRoleVisibility:
    """Test cross-role visibility of updates and status changes."""
    
    def test_primary_user_sees_volunteer_updates(self, test_db):
        """
        Test that Primary users see progress updates from Volunteer users.
        
        Validates that when a Volunteer adds a progress update, the Primary user
        who submitted the problem can see that update in their problem details.
        
        Requirements: 4.3, 4.4
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        
        # Register Primary user
        success, message = AuthService.register_user(
            name="Primary User",
            email="primary@test.com",
            password="password123",
            role="Primary",
            db_path=test_db
        )
        assert success is True
        
        # Register Volunteer
        success, message = AuthService.register_user(
            name="Volunteer User",
            email="volunteer@test.com",
            password="password123",
            role="Secondary",
            subtype="Volunteer",
            db_path=test_db
        )
        assert success is True
        
        # Get user IDs
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        volunteer_user = queries.get_user_by_email("volunteer@test.com", test_db)
        
        # Primary user submits a problem
        success, problem_id, message = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="Need help with community garden",
            translated_text="Need help with community garden"
        )
        assert success is True
        
        # Volunteer claims participation
        success, message = collaboration_service.claim_participation(
            problem_id=problem_id,
            user_id=volunteer_user["id"],
            role="Volunteer"
        )
        assert success is True
        
        # Volunteer adds progress update
        update_text = "Started planning the garden layout"
        success, message = collaboration_service.add_progress_update(
            problem_id=problem_id,
            user_id=volunteer_user["id"],
            update_text=update_text
        )
        assert success is True
        
        # Primary user retrieves their problems
        user_problems = problem_service.get_user_problems(primary_user["id"])
        assert len(user_problems) == 1
        assert user_problems[0]["update_count"] > 0
        
        # Primary user views problem details
        problem_details = problem_service.get_problem_details(problem_id)
        assert problem_details is not None
        
        # Verify Primary user can see Volunteer's update
        progress_updates = problem_details["progress_updates"]
        volunteer_updates = [u for u in progress_updates if u["user_id"] == volunteer_user["id"]]
        assert len(volunteer_updates) > 0
        
        # Find the specific update
        found_update = False
        for update in volunteer_updates:
            if update_text in update["update_text"]:
                found_update = True
                assert update["user_name"] == "Volunteer User"
                break
        
        assert found_update, "Primary user should see Volunteer's progress update"
        
        print("✓ Primary user can see Volunteer updates")
    
    def test_primary_user_sees_ngo_updates(self, test_db):
        """
        Test that Primary users see progress updates from NGO users.
        
        Validates that when an NGO adds a progress update, the Primary user
        who submitted the problem can see that update.
        
        Requirements: 4.3, 4.4
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        
        # Register users
        AuthService.register_user("Primary", "primary@test.com", "password123", "Primary", db_path=test_db)
        AuthService.register_user("NGO", "ngo@test.com", "password123", "Secondary", subtype="NGO", db_path=test_db)
        
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        ngo_user = queries.get_user_by_email("ngo@test.com", test_db)
        
        # Submit problem
        success, problem_id, _ = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="Need medical supplies",
            translated_text="Need medical supplies"
        )
        assert success is True
        
        # NGO claims participation
        collaboration_service.claim_participation(problem_id, ngo_user["id"], "NGO")
        
        # NGO adds multiple progress updates
        updates = [
            "Assessed medical supply needs",
            "Contacted suppliers for quotes",
            "Preparing funding proposal"
        ]
        
        for update_text in updates:
            success, message = collaboration_service.add_progress_update(
                problem_id=problem_id,
                user_id=ngo_user["id"],
                update_text=update_text
            )
            assert success is True
        
        # Primary user views problem details
        problem_details = problem_service.get_problem_details(problem_id)
        progress_updates = problem_details["progress_updates"]
        
        # Verify all NGO updates are visible
        ngo_updates = [u for u in progress_updates if u["user_id"] == ngo_user["id"]]
        ngo_update_texts = [u["update_text"] for u in ngo_updates]
        
        for expected_update in updates:
            assert any(expected_update in text for text in ngo_update_texts), \
                f"Primary user should see NGO update: {expected_update}"
        
        print("✓ Primary user can see NGO updates")
    
    def test_status_changes_visible_to_primary_user(self, test_db):
        """
        Test that status changes are immediately visible to Primary users.
        
        Validates that when Secondary or Tertiary users trigger status changes,
        the Primary user sees the updated status in their dashboard.
        
        Requirements: 7.7, 8.2
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        funding_service = FundingService(db_path=test_db)
        
        # Register all user types
        AuthService.register_user("Primary", "primary@test.com", "password123", "Primary", db_path=test_db)
        AuthService.register_user("Volunteer", "volunteer@test.com", "password123", "Secondary", subtype="Volunteer", db_path=test_db)
        AuthService.register_user("NGO", "ngo@test.com", "password123", "Secondary", subtype="NGO", db_path=test_db)
        AuthService.register_user("CSR", "csr@test.com", "password123", "Tertiary", db_path=test_db)
        
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        volunteer_user = queries.get_user_by_email("volunteer@test.com", test_db)
        ngo_user = queries.get_user_by_email("ngo@test.com", test_db)
        csr_user = queries.get_user_by_email("csr@test.com", test_db)
        
        # Submit problem - status should be "Reported"
        success, problem_id, _ = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="Need infrastructure repair",
            translated_text="Need infrastructure repair"
        )
        assert success is True
        
        # Verify initial status
        user_problems = problem_service.get_user_problems(primary_user["id"])
        assert user_problems[0]["status"] == "Reported"
        
        # Volunteer claims participation - status should change to "Coordinating"
        collaboration_service.claim_participation(problem_id, volunteer_user["id"], "Volunteer")
        
        # Primary user should see status change
        user_problems = problem_service.get_user_problems(primary_user["id"])
        assert user_problems[0]["status"] == "Coordinating", \
            "Primary user should see status change to Coordinating after Volunteer participation"
        
        # NGO claims participation
        collaboration_service.claim_participation(problem_id, ngo_user["id"], "NGO")
        
        # NGO creates proposal - status should change to "Fund Requested"
        funding_service.create_proposal(
            ngo_id=ngo_user["id"],
            problem_id=problem_id,
            amount=10000.0,
            description="Infrastructure repair proposal",
            resources="Construction materials and labor",
            impact="Restore community infrastructure",
            timeline="6 months"
        )
        
        # Primary user should see status change
        user_problems = problem_service.get_user_problems(primary_user["id"])
        assert user_problems[0]["status"] == "Fund Requested", \
            "Primary user should see status change to Fund Requested after NGO proposal"
        
        # CSR approves funding - status should change to "Funded"
        proposals = funding_service.get_proposals_for_csr()
        proposal_id = proposals[0]["id"]
        
        funding_service.approve_funding(
            csr_id=csr_user["id"],
            proposal_id=proposal_id,
            amount=10000.0
        )
        
        # Primary user should see final status change
        user_problems = problem_service.get_user_problems(primary_user["id"])
        assert user_problems[0]["status"] == "Funded", \
            "Primary user should see status change to Funded after CSR approval"
        
        print("✓ Status changes are visible to Primary user")

    
    def test_all_stakeholders_see_same_timeline(self, test_db):
        """
        Test that all stakeholders see the same progress timeline.
        
        Validates that Primary, Secondary, and Tertiary users all see the same
        progress updates and timeline for a problem they're involved with.
        
        Requirements: 4.4, 8.2
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        
        # Register users
        AuthService.register_user("Primary", "primary@test.com", "password123", "Primary", db_path=test_db)
        AuthService.register_user("Volunteer", "volunteer@test.com", "password123", "Secondary", subtype="Volunteer", db_path=test_db)
        AuthService.register_user("NGO", "ngo@test.com", "password123", "Secondary", subtype="NGO", db_path=test_db)
        
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        volunteer_user = queries.get_user_by_email("volunteer@test.com", test_db)
        ngo_user = queries.get_user_by_email("ngo@test.com", test_db)
        
        # Submit problem
        success, problem_id, _ = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="Community center renovation",
            translated_text="Community center renovation"
        )
        assert success is True
        
        # Multiple users participate and add updates
        collaboration_service.claim_participation(problem_id, volunteer_user["id"], "Volunteer")
        collaboration_service.add_progress_update(
            problem_id, volunteer_user["id"], "Volunteer: Assessed renovation needs"
        )
        
        collaboration_service.claim_participation(problem_id, ngo_user["id"], "NGO")
        collaboration_service.add_progress_update(
            problem_id, ngo_user["id"], "NGO: Prepared cost estimates"
        )
        
        collaboration_service.add_progress_update(
            problem_id, volunteer_user["id"], "Volunteer: Recruited additional volunteers"
        )
        
        # Get timeline from different perspectives
        timeline_from_service = collaboration_service.get_problem_timeline(problem_id)
        timeline_from_problem_details = problem_service.get_problem_details(problem_id)["progress_updates"]
        
        # Both should return the same timeline
        assert len(timeline_from_service) == len(timeline_from_problem_details)
        
        # Verify timeline contains updates from all users
        user_ids_in_timeline = set(u["user_id"] for u in timeline_from_service)
        assert volunteer_user["id"] in user_ids_in_timeline
        assert ngo_user["id"] in user_ids_in_timeline
        
        # Verify timeline is chronologically ordered
        timestamps = [u["timestamp"] for u in timeline_from_service]
        assert timestamps == sorted(timestamps), "Timeline should be chronologically ordered"
        
        print("✓ All stakeholders see the same timeline")
    
    def test_csr_sees_problem_context_with_updates(self, test_db):
        """
        Test that CSR users see full problem context including updates when reviewing proposals.
        
        Validates that when a CSR reviews a funding proposal, they can see all the
        progress updates and collaboration history from Primary and Secondary users.
        
        Requirements: 7.7, 8.2
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        funding_service = FundingService(db_path=test_db)
        
        # Register users
        AuthService.register_user("Primary", "primary@test.com", "password123", "Primary", db_path=test_db)
        AuthService.register_user("NGO", "ngo@test.com", "password123", "Secondary", subtype="NGO", db_path=test_db)
        AuthService.register_user("CSR", "csr@test.com", "password123", "Tertiary", db_path=test_db)
        
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        ngo_user = queries.get_user_by_email("ngo@test.com", test_db)
        csr_user = queries.get_user_by_email("csr@test.com", test_db)
        
        # Submit problem
        success, problem_id, _ = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="School renovation needed",
            translated_text="School renovation needed"
        )
        assert success is True
        
        # NGO participates and adds updates
        collaboration_service.claim_participation(problem_id, ngo_user["id"], "NGO")
        collaboration_service.add_progress_update(
            problem_id, ngo_user["id"], "Conducted site assessment"
        )
        collaboration_service.add_progress_update(
            problem_id, ngo_user["id"], "Prepared detailed cost breakdown"
        )
        
        # NGO creates proposal
        success, proposal_id, _ = funding_service.create_proposal(
            ngo_id=ngo_user["id"],
            problem_id=problem_id,
            amount=50000.0,
            description="School renovation proposal",
            resources="Construction materials, labor, equipment",
            impact="Improved learning environment for 500 students",
            timeline="8 months"
        )
        assert success is True
        
        # CSR retrieves proposals
        proposals = funding_service.get_proposals_for_csr()
        assert len(proposals) > 0
        
        # Find the specific proposal
        target_proposal = None
        for proposal in proposals:
            if proposal["id"] == proposal_id:
                target_proposal = proposal
                break
        
        assert target_proposal is not None, "CSR should see the NGO proposal"
        
        # Verify CSR can see problem details
        assert "problem_text" in target_proposal or "translated_text" in target_proposal
        
        # CSR should be able to access full problem details including updates
        problem_details = problem_service.get_problem_details(problem_id)
        assert problem_details is not None
        
        # Verify CSR can see all progress updates
        progress_updates = problem_details["progress_updates"]
        ngo_updates = [u for u in progress_updates if u["user_id"] == ngo_user["id"]]
        assert len(ngo_updates) >= 2, "CSR should see all NGO progress updates"
        
        print("✓ CSR sees full problem context with updates")
    
    def test_multiple_secondary_users_updates_visible_to_primary(self, test_db):
        """
        Test that Primary users see updates from multiple Secondary users.
        
        Validates that when multiple Volunteers and NGOs work on the same problem,
        the Primary user can see updates from all of them.
        
        Requirements: 4.3, 4.4
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        
        # Register users
        AuthService.register_user("Primary", "primary@test.com", "password123", "Primary", db_path=test_db)
        AuthService.register_user("Volunteer1", "vol1@test.com", "password123", "Secondary", subtype="Volunteer", db_path=test_db)
        AuthService.register_user("Volunteer2", "vol2@test.com", "password123", "Secondary", subtype="Volunteer", db_path=test_db)
        AuthService.register_user("NGO1", "ngo1@test.com", "password123", "Secondary", subtype="NGO", db_path=test_db)
        AuthService.register_user("NGO2", "ngo2@test.com", "password123", "Secondary", subtype="NGO", db_path=test_db)
        
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        vol1_user = queries.get_user_by_email("vol1@test.com", test_db)
        vol2_user = queries.get_user_by_email("vol2@test.com", test_db)
        ngo1_user = queries.get_user_by_email("ngo1@test.com", test_db)
        ngo2_user = queries.get_user_by_email("ngo2@test.com", test_db)
        
        # Submit problem
        success, problem_id, _ = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="Large community cleanup project",
            translated_text="Large community cleanup project"
        )
        assert success is True
        
        # Multiple users participate
        collaboration_service.claim_participation(problem_id, vol1_user["id"], "Volunteer")
        collaboration_service.claim_participation(problem_id, vol2_user["id"], "Volunteer")
        collaboration_service.claim_participation(problem_id, ngo1_user["id"], "NGO")
        collaboration_service.claim_participation(problem_id, ngo2_user["id"], "NGO")
        
        # Each user adds updates
        updates_map = {
            vol1_user["id"]: "Volunteer1: Organized cleanup teams",
            vol2_user["id"]: "Volunteer2: Secured waste disposal permits",
            ngo1_user["id"]: "NGO1: Provided cleanup equipment",
            ngo2_user["id"]: "NGO2: Coordinated with local authorities"
        }
        
        for user_id, update_text in updates_map.items():
            success, _ = collaboration_service.add_progress_update(
                problem_id, user_id, update_text
            )
            assert success is True
        
        # Primary user views problem details
        problem_details = problem_service.get_problem_details(problem_id)
        progress_updates = problem_details["progress_updates"]
        
        # Verify Primary user sees updates from all Secondary users
        update_texts = [u["update_text"] for u in progress_updates]
        for expected_update in updates_map.values():
            assert any(expected_update in text for text in update_texts), \
                f"Primary user should see update: {expected_update}"
        
        # Verify all participants are listed
        participants = problem_details["participants"]
        participant_ids = [p["user_id"] for p in participants]
        assert vol1_user["id"] in participant_ids
        assert vol2_user["id"] in participant_ids
        assert ngo1_user["id"] in participant_ids
        assert ngo2_user["id"] in participant_ids
        
        print("✓ Primary user sees updates from multiple Secondary users")
    
    def test_status_propagation_through_complete_workflow(self, test_db):
        """
        Test that status changes propagate correctly through the complete workflow.
        
        Validates the complete status flow: Reported → Coordinating → Fund Requested → Funded
        and that all users see each status change immediately.
        
        Requirements: 7.7, 8.2
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        funding_service = FundingService(db_path=test_db)
        
        # Register all user types
        AuthService.register_user("Primary", "primary@test.com", "password123", "Primary", db_path=test_db)
        AuthService.register_user("Volunteer", "volunteer@test.com", "password123", "Secondary", subtype="Volunteer", db_path=test_db)
        AuthService.register_user("NGO", "ngo@test.com", "password123", "Secondary", subtype="NGO", db_path=test_db)
        AuthService.register_user("CSR", "csr@test.com", "password123", "Tertiary", db_path=test_db)
        
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        volunteer_user = queries.get_user_by_email("volunteer@test.com", test_db)
        ngo_user = queries.get_user_by_email("ngo@test.com", test_db)
        csr_user = queries.get_user_by_email("csr@test.com", test_db)
        
        # Step 1: Submit problem - status = "Reported"
        success, problem_id, _ = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="Community health clinic needed",
            translated_text="Community health clinic needed"
        )
        assert success is True
        
        # Verify status from different query methods
        problem_from_user_list = problem_service.get_user_problems(primary_user["id"])[0]
        problem_from_details = problem_service.get_problem_details(problem_id)
        problem_from_db = queries.get_problems_by_user(primary_user["id"], test_db)[0]
        
        assert problem_from_user_list["status"] == "Reported"
        assert problem_from_details["status"] == "Reported"
        assert problem_from_db["status"] == "Reported"
        
        # Step 2: Volunteer participates - status = "Coordinating"
        collaboration_service.claim_participation(problem_id, volunteer_user["id"], "Volunteer")
        
        problem_from_user_list = problem_service.get_user_problems(primary_user["id"])[0]
        problem_from_details = problem_service.get_problem_details(problem_id)
        problem_from_db = queries.get_problems_by_user(primary_user["id"], test_db)[0]
        
        assert problem_from_user_list["status"] == "Coordinating"
        assert problem_from_details["status"] == "Coordinating"
        assert problem_from_db["status"] == "Coordinating"
        
        # Step 3: NGO participates and creates proposal - status = "Fund Requested"
        collaboration_service.claim_participation(problem_id, ngo_user["id"], "NGO")
        funding_service.create_proposal(
            ngo_id=ngo_user["id"],
            problem_id=problem_id,
            amount=100000.0,
            description="Health clinic construction",
            resources="Medical equipment, construction materials",
            impact="Healthcare access for 5000 residents",
            timeline="12 months"
        )
        
        problem_from_user_list = problem_service.get_user_problems(primary_user["id"])[0]
        problem_from_details = problem_service.get_problem_details(problem_id)
        problem_from_db = queries.get_problems_by_user(primary_user["id"], test_db)[0]
        
        assert problem_from_user_list["status"] == "Fund Requested"
        assert problem_from_details["status"] == "Fund Requested"
        assert problem_from_db["status"] == "Fund Requested"
        
        # Step 4: CSR approves funding - status = "Funded"
        proposals = funding_service.get_proposals_for_csr()
        proposal_id = proposals[0]["id"]
        funding_service.approve_funding(csr_id=csr_user["id"], proposal_id=proposal_id, amount=100000.0)
        
        problem_from_user_list = problem_service.get_user_problems(primary_user["id"])[0]
        problem_from_details = problem_service.get_problem_details(problem_id)
        problem_from_db = queries.get_problems_by_user(primary_user["id"], test_db)[0]
        
        assert problem_from_user_list["status"] == "Funded"
        assert problem_from_details["status"] == "Funded"
        assert problem_from_db["status"] == "Funded"
        
        print("✓ Status propagates correctly through complete workflow")
