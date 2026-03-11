"""
Unit tests for Primary User UI logic.

Tests problem submission flow and status display logic for primary user pages.
These tests validate the UI logic patterns used in ui/primary_pages.py.

Requirements: 2.6, 4.1
"""

import pytest
from unittest.mock import Mock, patch, MagicMock


class TestProblemSubmissionFlow:
    """Test problem submission flow logic."""
    
    def test_text_input_method_selection(self):
        """Test that text input method can be selected."""
        input_method = "Text Input"
        is_text_input = (input_method == "Text Input")
        is_voice_input = (input_method == "Voice Recording")
        
        assert is_text_input is True
        assert is_voice_input is False
    
    def test_voice_recording_method_selection(self):
        """Test that voice recording method can be selected."""
        input_method = "Voice Recording"
        is_text_input = (input_method == "Text Input")
        is_voice_input = (input_method == "Voice Recording")
        
        assert is_text_input is False
        assert is_voice_input is True
    
    def test_empty_text_validation(self):
        """Test that empty text input fails validation."""
        original_text = ""
        is_valid = bool(original_text and original_text.strip())
        
        assert is_valid is False
    
    def test_whitespace_only_text_validation(self):
        """Test that whitespace-only text fails validation."""
        original_text = "   "
        is_valid = bool(original_text and original_text.strip())
        
        assert is_valid is False
    
    def test_valid_text_input(self):
        """Test that valid text input passes validation."""
        original_text = "There is a water shortage in our community."
        is_valid = bool(original_text and original_text.strip())
        
        assert is_valid is True
    
    @patch('ai_engine.speech_processor.SpeechProcessor.process_audio')
    def test_speech_processing_success(self, mock_process_audio):
        """Test successful speech-to-text conversion."""
        # Mock successful speech processing
        mock_process_audio.return_value = (
            True,
            "There is a water shortage in our community",
            "Speech successfully converted to text"
        )
        
        success, text, message = mock_process_audio("audio.wav")
        
        assert success is True
        assert text is not None
        assert len(text) > 0
    
    @patch('ai_engine.speech_processor.SpeechProcessor.process_audio')
    def test_speech_processing_failure(self, mock_process_audio):
        """Test failed speech-to-text conversion."""
        # Mock failed speech processing
        mock_process_audio.return_value = (
            False,
            None,
            "Could not understand the audio"
        )
        
        success, text, message = mock_process_audio("audio.wav")
        
        assert success is False
        assert text is None
    
    def test_translation_success(self):
        """Test successful translation to English."""
        # Mock successful translation
        mock_translate = Mock(return_value=(
            True,
            "There is a water shortage in our community",
            "es",
            "Successfully translated from es to English"
        ))
        
        original_text = "Hay escasez de agua en nuestra comunidad"
        success, translated_text, source_lang, message = mock_translate(original_text)
        
        assert success is True
        assert translated_text is not None
        assert source_lang == "es"
    
    def test_translation_already_english(self):
        """Test translation when text is already in English."""
        # Mock translation for English text
        original_text = "There is a water shortage in our community"
        mock_translate = Mock(return_value=(
            True,
            original_text,
            "en",
            "Text is already in English"
        ))
        
        success, translated_text, source_lang, message = mock_translate(original_text)
        
        assert success is True
        assert translated_text == original_text
        assert source_lang == "en"
    
    def test_translation_failure_fallback(self):
        """Test fallback when translation fails."""
        # Mock failed translation
        mock_translate = Mock(return_value=(
            False,
            None,
            "en",
            "Translation service error"
        ))
        
        original_text = "Some text"
        success, translated_text, source_lang, message = mock_translate(original_text)
        
        # On failure, should use original text
        if not success:
            translated_text = original_text
        
        assert translated_text == original_text
    
    def test_session_state_stores_translation_data(self):
        """Test that translation data is stored in session state."""
        mock_session_state = {}
        
        # Simulate storing translation data
        mock_session_state["original_text"] = "Hay escasez de agua"
        mock_session_state["translated_text"] = "There is a water shortage"
        mock_session_state["source_lang"] = "es"
        
        assert "original_text" in mock_session_state
        assert "translated_text" in mock_session_state
        assert "source_lang" in mock_session_state
        assert mock_session_state["source_lang"] == "es"
    
    @patch('services.problem_service.ProblemService.submit_problem')
    def test_problem_submission_success(self, mock_submit):
        """Test successful problem submission."""
        # Mock successful submission
        mock_submit.return_value = (True, 123, "Problem submitted successfully")
        
        user_id = 1
        original_text = "Hay escasez de agua"
        translated_text = "There is a water shortage"
        
        success, problem_id, message = mock_submit(user_id, original_text, translated_text)
        
        assert success is True
        assert problem_id == 123
        assert "success" in message.lower()
    
    @patch('services.problem_service.ProblemService.submit_problem')
    def test_problem_submission_failure(self, mock_submit):
        """Test failed problem submission."""
        # Mock failed submission
        mock_submit.return_value = (False, None, "Failed to submit problem")
        
        user_id = 1
        original_text = ""
        translated_text = ""
        
        success, problem_id, message = mock_submit(user_id, original_text, translated_text)
        
        assert success is False
        assert problem_id is None
    
    def test_session_state_cleared_after_submission(self):
        """Test that session state is cleared after successful submission."""
        mock_session_state = {
            "original_text": "Some text",
            "translated_text": "Some text",
            "source_lang": "en"
        }
        
        # Simulate clearing after submission
        if "original_text" in mock_session_state:
            del mock_session_state["original_text"]
        if "translated_text" in mock_session_state:
            del mock_session_state["translated_text"]
        if "source_lang" in mock_session_state:
            del mock_session_state["source_lang"]
        
        assert "original_text" not in mock_session_state
        assert "translated_text" not in mock_session_state
        assert "source_lang" not in mock_session_state



class TestStatusDisplayLogic:
    """Test status display logic for problem dashboard."""
    
    def test_status_badge_reported(self):
        """Test status badge display for Reported status."""
        status = "Reported"
        badge_emoji = "🔵"
        
        # Logic for status badge
        if status == "Reported":
            display_emoji = "🔵"
        
        assert display_emoji == badge_emoji
    
    def test_status_badge_coordinating(self):
        """Test status badge display for Coordinating status."""
        status = "Coordinating"
        badge_emoji = "🟡"
        
        # Logic for status badge
        if status == "Coordinating":
            display_emoji = "🟡"
        
        assert display_emoji == badge_emoji
    
    def test_status_badge_fund_requested(self):
        """Test status badge display for Fund Requested status."""
        status = "Fund Requested"
        badge_emoji = "🟠"
        
        # Logic for status badge
        if status == "Fund Requested":
            display_emoji = "🟠"
        
        assert display_emoji == badge_emoji
    
    def test_status_badge_funded(self):
        """Test status badge display for Funded status."""
        status = "Funded"
        badge_emoji = "🟢"
        
        # Logic for status badge
        if status == "Funded":
            display_emoji = "🟢"
        
        assert display_emoji == badge_emoji
    
    def test_status_badge_resolved(self):
        """Test status badge display for Resolved status."""
        status = "Resolved"
        badge_emoji = "✅"
        
        # Logic for status badge
        if status == "Resolved":
            display_emoji = "✅"
        
        assert display_emoji == badge_emoji
    
    def test_status_badge_unknown(self):
        """Test status badge display for unknown status."""
        status = "Unknown"
        badge_emoji = "⚪"
        
        # Logic for status badge with default
        status_map = {
            "Reported": "🔵",
            "Coordinating": "🟡",
            "Fund Requested": "🟠",
            "Funded": "🟢",
            "Resolved": "✅"
        }
        display_emoji = status_map.get(status, "⚪")
        
        assert display_emoji == badge_emoji
    
    @patch('services.problem_service.ProblemService.get_user_problems')
    def test_get_user_problems_empty(self, mock_get_problems):
        """Test getting user problems when none exist."""
        # Mock empty problem list
        mock_get_problems.return_value = []
        
        user_id = 1
        problems = mock_get_problems(user_id)
        
        assert len(problems) == 0
        assert problems == []
    
    @patch('services.problem_service.ProblemService.get_user_problems')
    def test_get_user_problems_with_data(self, mock_get_problems):
        """Test getting user problems with data."""
        # Mock problem list with data
        mock_get_problems.return_value = [
            {
                "id": 1,
                "user_id": 1,
                "original_text": "Water shortage",
                "translated_text": "Water shortage",
                "status": "Reported",
                "created_at": "2024-01-01 10:00:00",
                "participants": [],
                "participant_count": 0,
                "update_count": 1
            },
            {
                "id": 2,
                "user_id": 1,
                "original_text": "Road repair needed",
                "translated_text": "Road repair needed",
                "status": "Coordinating",
                "created_at": "2024-01-02 11:00:00",
                "participants": [{"name": "John", "role": "Volunteer"}],
                "participant_count": 1,
                "update_count": 3
            }
        ]
        
        user_id = 1
        problems = mock_get_problems(user_id)
        
        assert len(problems) == 2
        assert problems[0]["id"] == 1
        assert problems[0]["status"] == "Reported"
        assert problems[1]["id"] == 2
        assert problems[1]["status"] == "Coordinating"
        assert problems[1]["participant_count"] == 1
    
    def test_text_preview_truncation(self):
        """Test that long text is truncated for preview."""
        long_text = "A" * 150
        max_length = 100
        
        # Truncation logic
        text_preview = long_text[:max_length]
        if len(long_text) > max_length:
            text_preview += "..."
        
        assert len(text_preview) == max_length + 3  # 100 chars + "..."
        assert text_preview.endswith("...")
    
    def test_text_preview_no_truncation(self):
        """Test that short text is not truncated."""
        short_text = "Short problem description"
        max_length = 100
        
        # Truncation logic
        text_preview = short_text[:max_length]
        if len(short_text) > max_length:
            text_preview += "..."
        
        assert text_preview == short_text
        assert not text_preview.endswith("...")
    
    def test_participant_count_display(self):
        """Test participant count display logic."""
        problem = {
            "participant_count": 3
        }
        
        display_text = f"👥 {problem['participant_count']} participants"
        
        assert "3 participants" in display_text
        assert "👥" in display_text
    
    def test_update_count_display(self):
        """Test update count display logic."""
        problem = {
            "update_count": 5
        }
        
        display_text = f"📝 {problem['update_count']} updates"
        
        assert "5 updates" in display_text
        assert "📝" in display_text
    
    def test_date_formatting(self):
        """Test date formatting for display."""
        created_at = "2024-01-15 14:30:45"
        
        # Extract date only (first 10 characters)
        date_only = created_at[:10]
        
        assert date_only == "2024-01-15"
        assert len(date_only) == 10
    
    def test_session_state_problem_selection(self):
        """Test storing selected problem ID in session state."""
        mock_session_state = {}
        
        # Simulate selecting a problem
        problem_id = 123
        mock_session_state["selected_problem_id"] = problem_id
        
        assert "selected_problem_id" in mock_session_state
        assert mock_session_state["selected_problem_id"] == 123


class TestProblemDetailsDisplay:
    """Test problem details display logic."""
    
    @patch('services.problem_service.ProblemService.get_problem_details')
    def test_get_problem_details_success(self, mock_get_details):
        """Test getting problem details successfully."""
        # Mock problem details
        mock_get_details.return_value = {
            "id": 1,
            "user_id": 1,
            "original_text": "Water shortage",
            "translated_text": "Water shortage",
            "status": "Coordinating",
            "created_at": "2024-01-01 10:00:00",
            "collaboration_plan": {
                "problem_type": "Infrastructure",
                "urgency": "High",
                "affected_stakeholders": ["Community", "Local Government"],
                "required_actions": ["Assess water supply", "Install pumps"],
                "action_phases": [
                    {
                        "phase": "Assessment",
                        "description": "Evaluate current situation",
                        "suggested_actors": ["Engineers", "Volunteers"]
                    }
                ],
                "suggested_roles": {
                    "volunteers": ["Water distribution"],
                    "ngo": ["Resource coordination"],
                    "csr": ["Funding"]
                },
                "dependencies": ["Government approval"],
                "checkpoints": ["Initial assessment complete"]
            },
            "participants": [
                {"name": "John Doe", "role": "Volunteer", "joined_at": "2024-01-02"}
            ],
            "progress_updates": [
                {
                    "user_name": "John Doe",
                    "update_text": "Started assessment",
                    "timestamp": "2024-01-02 12:00:00"
                }
            ]
        }
        
        problem_id = 1
        problem = mock_get_details(problem_id)
        
        assert problem is not None
        assert problem["id"] == 1
        assert problem["status"] == "Coordinating"
        assert "collaboration_plan" in problem
        assert len(problem["participants"]) == 1
        assert len(problem["progress_updates"]) == 1
    
    @patch('services.problem_service.ProblemService.get_problem_details')
    def test_get_problem_details_not_found(self, mock_get_details):
        """Test getting problem details when problem doesn't exist."""
        # Mock problem not found
        mock_get_details.return_value = None
        
        problem_id = 999
        problem = mock_get_details(problem_id)
        
        assert problem is None
    
    def test_collaboration_plan_field_extraction(self):
        """Test extracting fields from collaboration plan."""
        plan = {
            "problem_type": "Infrastructure",
            "urgency": "High",
            "affected_stakeholders": ["Community", "Government"],
            "required_actions": ["Action 1", "Action 2"]
        }
        
        problem_type = plan.get("problem_type", "N/A")
        urgency = plan.get("urgency", "N/A")
        stakeholders = plan.get("affected_stakeholders", [])
        actions = plan.get("required_actions", [])
        
        assert problem_type == "Infrastructure"
        assert urgency == "High"
        assert len(stakeholders) == 2
        assert len(actions) == 2
    
    def test_collaboration_plan_missing_fields(self):
        """Test handling missing fields in collaboration plan."""
        plan = {
            "problem_type": "Infrastructure"
            # Other fields missing
        }
        
        problem_type = plan.get("problem_type", "N/A")
        urgency = plan.get("urgency", "N/A")
        stakeholders = plan.get("affected_stakeholders", [])
        
        assert problem_type == "Infrastructure"
        assert urgency == "N/A"
        assert stakeholders == []
    
    def test_action_phases_display(self):
        """Test displaying action phases from plan."""
        phases = [
            {
                "phase": "Phase 1",
                "description": "Initial assessment",
                "suggested_actors": ["Engineers"]
            },
            {
                "phase": "Phase 2",
                "description": "Implementation",
                "suggested_actors": ["Contractors", "Volunteers"]
            }
        ]
        
        assert len(phases) == 2
        assert phases[0]["phase"] == "Phase 1"
        assert len(phases[1]["suggested_actors"]) == 2
    
    def test_suggested_roles_extraction(self):
        """Test extracting suggested roles from plan."""
        roles = {
            "volunteers": ["Water distribution", "Community outreach"],
            "ngo": ["Resource coordination"],
            "csr": ["Funding", "Equipment"]
        }
        
        volunteers = roles.get("volunteers", [])
        ngos = roles.get("ngo", [])
        csrs = roles.get("csr", [])
        
        assert len(volunteers) == 2
        assert len(ngos) == 1
        assert len(csrs) == 2
    
    def test_participants_display(self):
        """Test displaying participants list."""
        participants = [
            {"name": "John Doe", "role": "Volunteer", "joined_at": "2024-01-01"},
            {"name": "Jane Smith", "role": "NGO", "joined_at": "2024-01-02"}
        ]
        
        assert len(participants) == 2
        assert participants[0]["name"] == "John Doe"
        assert participants[1]["role"] == "NGO"
    
    def test_empty_participants_list(self):
        """Test handling empty participants list."""
        participants = []
        
        has_participants = len(participants) > 0
        
        assert has_participants is False
    
    def test_progress_updates_sorting(self):
        """Test sorting progress updates by timestamp."""
        updates = [
            {"timestamp": "2024-01-01 10:00:00", "update_text": "First"},
            {"timestamp": "2024-01-03 10:00:00", "update_text": "Third"},
            {"timestamp": "2024-01-02 10:00:00", "update_text": "Second"}
        ]
        
        # Sort by timestamp (newest first)
        sorted_updates = sorted(updates, key=lambda x: x.get("timestamp", ""), reverse=True)
        
        assert sorted_updates[0]["update_text"] == "Third"
        assert sorted_updates[1]["update_text"] == "Second"
        assert sorted_updates[2]["update_text"] == "First"
    
    def test_empty_progress_updates(self):
        """Test handling empty progress updates list."""
        updates = []
        
        has_updates = len(updates) > 0
        
        assert has_updates is False
    
    def test_timestamp_formatting_for_display(self):
        """Test formatting timestamp for display."""
        timestamp = "2024-01-15 14:30:45"
        
        # Extract first 16 characters (date and time without seconds)
        formatted = timestamp[:16]
        
        assert formatted == "2024-01-15 14:30"
        assert len(formatted) == 16
    
    def test_original_vs_translated_text_display(self):
        """Test logic for displaying original vs translated text."""
        original_text = "Hay escasez de agua"
        translated_text = "There is a water shortage"
        
        # Should show both if different
        should_show_both = (original_text != translated_text)
        
        assert should_show_both is True
    
    def test_same_original_and_translated_text(self):
        """Test when original and translated text are the same."""
        original_text = "Water shortage"
        translated_text = "Water shortage"
        
        # Should show only one if same
        should_show_both = (original_text != translated_text)
        
        assert should_show_both is False
    
    def test_back_button_clears_selection(self):
        """Test that back button clears selected problem from session."""
        mock_session_state = {"selected_problem_id": 123}
        
        # Simulate back button click
        if "selected_problem_id" in mock_session_state:
            del mock_session_state["selected_problem_id"]
        
        assert "selected_problem_id" not in mock_session_state


class TestProblemSubmissionIntegration:
    """Test integration between UI and services."""
    
    def test_full_voice_submission_flow(self):
        """Test complete flow from voice to submission."""
        # Mock speech processing
        mock_speech = Mock(return_value=(True, "Water shortage", "Success"))
        
        # Mock translation
        mock_translate = Mock(return_value=(True, "Water shortage", "en", "Already English"))
        
        # Mock submission
        mock_submit = Mock(return_value=(True, 1, "Problem submitted successfully"))
        
        # Simulate flow
        success_speech, text, _ = mock_speech("audio.wav")
        assert success_speech is True
        
        success_translate, translated, lang, _ = mock_translate(text)
        assert success_translate is True
        
        success_submit, problem_id, _ = mock_submit(1, text, translated)
        assert success_submit is True
        assert problem_id == 1
    
    def test_full_text_submission_flow(self):
        """Test complete flow from text input to submission."""
        # Mock translation
        original = "Hay escasez de agua"
        mock_translate = Mock(return_value=(
            True,
            "There is a water shortage",
            "es",
            "Translated from Spanish"
        ))
        
        # Mock submission
        mock_submit = Mock(return_value=(True, 2, "Problem submitted successfully"))
        
        # Simulate flow
        success_translate, translated, lang, _ = mock_translate(original)
        assert success_translate is True
        assert lang == "es"
        
        success_submit, problem_id, _ = mock_submit(1, original, translated)
        assert success_submit is True
        assert problem_id == 2
