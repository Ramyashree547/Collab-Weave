"""
Integration tests for end-to-end workflow.

Tests complete workflows across multiple services:
- Complete flow: registration → problem submission → participation → proposal → funding → resolution
- Multiple volunteers on same problem
- Proposal rejection and resubmission

Requirements: 1.1, 2.6, 5.4, 6.3, 7.5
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


class TestCompleteWorkflow:
    """Test complete end-to-end workflow from registration to resolution."""
    
    def test_complete_workflow_registration_to_resolution(self, test_db):
        """
        Test complete flow: registration → problem submission → participation → 
        proposal → funding → resolution.
        
        This integration test validates the entire system workflow across all
        services and ensures proper status transitions and data flow.
        
        Requirements: 1.1, 2.6, 5.4, 6.3, 7.5
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        funding_service = FundingService(db_path=test_db)
        
        # Step 1: Register users (Primary, Volunteer, NGO, CSR)
        # Register Primary user
        success, message = AuthService.register_user(
            name="John Primary",
            email="john@example.com",
            password="password123",
            role="Primary",
            db_path=test_db
        )
        assert success is True, f"Primary user registration failed: {message}"
        
        # Register Volunteer
        success, message = AuthService.register_user(
            name="Jane Volunteer",
            email="jane@example.com",
            password="password123",
            role="Secondary",
            subtype="Volunteer",
            db_path=test_db
        )
        assert success is True, f"Volunteer registration failed: {message}"
        
        # Register NGO
        success, message = AuthService.register_user(
            name="NGO Helper",
            email="ngo@example.com",
            password="password123",
            role="Secondary",
            subtype="NGO",
            db_path=test_db
        )
        assert success is True, f"NGO registration failed: {message}"
        
        # Register CSR
        success, message = AuthService.register_user(
            name="CSR Manager",
            email="csr@example.com",
            password="password123",
            role="Tertiary",
            db_path=test_db
        )
        assert success is True, f"CSR registration failed: {message}"
        
        # Get user IDs
        primary_user = queries.get_user_by_email("john@example.com", test_db)
        volunteer_user = queries.get_user_by_email("jane@example.com", test_db)
        ngo_user = queries.get_user_by_email("ngo@example.com", test_db)
        csr_user = queries.get_user_by_email("csr@example.com", test_db)
        
        assert primary_user is not None
        assert volunteer_user is not None
        assert ngo_user is not None
        assert csr_user is not None
        
        # Step 2: Primary user submits a problem
        success, problem_id, message = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="We need clean water in our village",
            translated_text="We need clean water in our village"
        )
        assert success is True, f"Problem submission failed: {message}"
        assert problem_id is not None
        
        # Verify problem was created with correct status
        problem = problem_service.get_problem_details(problem_id)
        assert problem is not None
        assert problem["status"] == "Reported"
        assert problem["collaboration_plan"] is not None
        
        # Step 3: Volunteer claims participation
        success, message = collaboration_service.claim_participation(
            problem_id=problem_id,
            user_id=volunteer_user["id"],
            role="Volunteer"
        )
        assert success is True, f"Volunteer participation failed: {message}"
        
        # Verify status changed to Coordinating
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Coordinating"
        assert len(problem["participants"]) == 1
        assert problem["participants"][0]["user_id"] == volunteer_user["id"]
        
        # Step 4: NGO claims participation
        success, message = collaboration_service.claim_participation(
            problem_id=problem_id,
            user_id=ngo_user["id"],
            role="NGO"
        )
        assert success is True, f"NGO participation failed: {message}"
        
        # Verify NGO is now a participant
        problem = problem_service.get_problem_details(problem_id)
        assert len(problem["participants"]) == 2
        
        # Step 5: Volunteer adds progress update
        success, message = collaboration_service.add_progress_update(
            problem_id=problem_id,
            user_id=volunteer_user["id"],
            update_text="Assessed the water situation, need funding for well"
        )
        assert success is True, f"Progress update failed: {message}"
        
        # Step 6: NGO creates funding proposal
        success, proposal_id, message = funding_service.create_proposal(
            ngo_id=ngo_user["id"],
            problem_id=problem_id,
            amount=5000.0,
            description="Clean water well project for village",
            resources="Drilling equipment, pipes, water pump",
            impact="Provide clean water to 500 villagers",
            timeline="3 months"
        )
        assert success is True, f"Proposal creation failed: {message}"
        assert proposal_id is not None
        
        # Verify status changed to Fund Requested
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Fund Requested"
        
        # Step 7: CSR reviews and approves funding
        proposals = funding_service.get_proposals_for_csr()
        assert len(proposals) > 0
        assert proposals[0]["id"] == proposal_id
        
        success, message = funding_service.approve_funding(
            csr_id=csr_user["id"],
            proposal_id=proposal_id,
            amount=5000.0
        )
        assert success is True, f"Funding approval failed: {message}"
        
        # Verify status changed to Funded
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Funded"
        
        # Step 8: Verify progress timeline
        timeline = collaboration_service.get_problem_timeline(problem_id)
        assert len(timeline) > 0
        
        # Verify all stakeholders can see the updates
        user_problems = problem_service.get_user_problems(primary_user["id"])
        assert len(user_problems) == 1
        assert user_problems[0]["status"] == "Funded"
        
        print("✓ Complete workflow test passed: registration → problem → participation → proposal → funding")

    
    def test_multiple_volunteers_on_same_problem(self, test_db):
        """
        Test multiple volunteers claiming participation on the same problem.
        
        Verifies that multiple volunteers can participate in the same problem
        and that all participants are tracked correctly.
        
        Requirements: 5.4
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
        
        # Register multiple volunteers
        volunteers = []
        for i in range(3):
            success, message = AuthService.register_user(
                name=f"Volunteer {i+1}",
                email=f"volunteer{i+1}@test.com",
                password="password123",
                role="Secondary",
                subtype="Volunteer",
                db_path=test_db
            )
            assert success is True
            user = queries.get_user_by_email(f"volunteer{i+1}@test.com", test_db)
            volunteers.append(user)
        
        # Submit a problem
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        success, problem_id, message = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="Need help organizing community cleanup",
            translated_text="Need help organizing community cleanup"
        )
        assert success is True
        
        # All volunteers claim participation
        for volunteer in volunteers:
            success, message = collaboration_service.claim_participation(
                problem_id=problem_id,
                user_id=volunteer["id"],
                role="Volunteer"
            )
            assert success is True, f"Volunteer {volunteer['name']} participation failed: {message}"
        
        # Verify all volunteers are participants
        problem = problem_service.get_problem_details(problem_id)
        assert len(problem["participants"]) == 3
        
        participant_ids = [p["user_id"] for p in problem["participants"]]
        for volunteer in volunteers:
            assert volunteer["id"] in participant_ids
        
        # Verify duplicate participation is prevented
        success, message = collaboration_service.claim_participation(
            problem_id=problem_id,
            user_id=volunteers[0]["id"],
            role="Volunteer"
        )
        assert success is False
        assert "already participating" in message.lower()
        
        print("✓ Multiple volunteers test passed")
    
    def test_proposal_rejection_and_resubmission(self, test_db):
        """
        Test proposal rejection and resubmission workflow.
        
        Verifies that:
        - CSR can reject a proposal
        - Problem status remains at "Fund Requested" after rejection
        - NGO can submit a new proposal after rejection
        - New proposal can be approved
        
        Requirements: 6.3, 7.5, 7.6
        """
        # Initialize services
        problem_service = ProblemService(db_path=test_db, use_mock_ai=True)
        collaboration_service = CollaborationService(db_path=test_db)
        funding_service = FundingService(db_path=test_db)
        
        # Register users
        success, msg = AuthService.register_user("Primary", "primary@test.com", "password123", "Primary", db_path=test_db)
        assert success is True, f"Primary registration failed: {msg}"
        
        success, msg = AuthService.register_user("NGO", "ngo@test.com", "password123", "Secondary", subtype="NGO", db_path=test_db)
        assert success is True, f"NGO registration failed: {msg}"
        
        success, msg = AuthService.register_user("CSR", "csr@test.com", "password123", "Tertiary", db_path=test_db)
        assert success is True, f"CSR registration failed: {msg}"
        
        primary_user = queries.get_user_by_email("primary@test.com", test_db)
        ngo_user = queries.get_user_by_email("ngo@test.com", test_db)
        csr_user = queries.get_user_by_email("csr@test.com", test_db)
        
        assert primary_user is not None, "Primary user not found"
        assert ngo_user is not None, "NGO user not found"
        assert csr_user is not None, "CSR user not found"
        
        # Submit problem and get to Fund Requested status
        success, problem_id, _ = problem_service.submit_problem(
            user_id=primary_user["id"],
            original_text="Need school supplies",
            translated_text="Need school supplies"
        )
        assert success is True
        
        # NGO participates
        collaboration_service.claim_participation(problem_id, ngo_user["id"], "NGO")
        
        # NGO creates first proposal
        success, proposal_id_1, message = funding_service.create_proposal(
            ngo_id=ngo_user["id"],
            problem_id=problem_id,
            amount=1000.0,
            description="Initial proposal for school supplies",
            resources="Books, pens, notebooks",
            impact="Help 50 students",
            timeline="1 month"
        )
        assert success is True
        assert proposal_id_1 is not None
        
        # Verify status is Fund Requested
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Fund Requested"
        
        # CSR rejects the proposal
        success, message = funding_service.reject_proposal(
            proposal_id=proposal_id_1,
            csr_id=csr_user["id"]
        )
        assert success is True
        
        # Verify proposal status is Rejected
        conn = get_connection(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM proposals WHERE id = ?", (proposal_id_1,))
        row = cursor.fetchone()
        assert row["status"] == "Rejected"
        conn.close()
        
        # Verify problem status remains "Fund Requested" (allows resubmission)
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Fund Requested"
        
        # NGO submits a revised proposal
        success, proposal_id_2, message = funding_service.create_proposal(
            ngo_id=ngo_user["id"],
            problem_id=problem_id,
            amount=1500.0,
            description="Revised proposal with more details",
            resources="Books, pens, notebooks, backpacks",
            impact="Help 50 students with comprehensive supplies",
            timeline="2 months"
        )
        assert success is True
        assert proposal_id_2 is not None
        assert proposal_id_2 != proposal_id_1
        
        # CSR approves the revised proposal
        success, message = funding_service.approve_funding(
            csr_id=csr_user["id"],
            proposal_id=proposal_id_2,
            amount=1500.0
        )
        assert success is True
        
        # Verify status changed to Funded
        problem = problem_service.get_problem_details(problem_id)
        assert problem["status"] == "Funded"
        
        # Verify both proposals exist in database
        conn = get_connection(test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM proposals WHERE problem_id = ?", (problem_id,))
        row = cursor.fetchone()
        assert row["count"] == 2
        conn.close()
        
        print("✓ Proposal rejection and resubmission test passed")
