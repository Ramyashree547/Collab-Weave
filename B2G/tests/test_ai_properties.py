"""
Property-based tests for AI engine components.

Tests AI components using Hypothesis for property-based testing:
- Property 5: Speech-to-Text Conversion
- Property 6: Language Detection and Translation
- Property 8: Error Handling for Speech and Translation Failures
- Property 10: Collaboration Plan Structure Completeness
- Property 12: AI Fallback Mode Generates Valid Plans

Requirements: 2.2, 2.3, 2.4, 2.7, 3.2, 3.3, 3.6
"""

import pytest
import tempfile
import os
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from ai_engine.speech_processor import SpeechProcessor
from ai_engine.translator import Translator
from ai_engine.plan_generator import PlanGenerator


# ============================================================================
# Property 5: Speech-to-Text Conversion
# ============================================================================

# Note: Property 5 requires actual audio files and speech recognition API
# which is difficult to test in a property-based manner without mocking.
# We'll test the error handling behavior instead.


# ============================================================================
# Property 6: Language Detection and Translation
# ============================================================================

# Feature: collaboration-orchestration-platform, Property 6: Language Detection and Translation
@given(
    text=st.text(min_size=10, max_size=200).filter(lambda x: x.strip())
)
@settings(max_examples=20, deadline=5000, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_property_6_language_detection_and_translation(text):
    """
    Property 6: Language Detection and Translation
    
    For any non-English text input, the translator should detect the source language
    and produce an English translation.
    
    Note: This test validates that the translator handles various text inputs gracefully.
    Actual translation quality depends on the external API.
    
    Validates: Requirements 2.3, 2.4
    """
    translator = Translator()
    
    # Attempt translation
    success, translated, source_lang, message = translator.translate_to_english(text)
    
    # Translation should either succeed or fail gracefully
    assert isinstance(success, bool), "Success should be a boolean"
    assert isinstance(message, str), "Message should be a string"
    assert isinstance(source_lang, str), "Source language should be a string"
    
    if success:
        # If successful, translated text should be returned
        assert translated is not None, "Translated text should not be None on success"
        assert isinstance(translated, str), "Translated text should be a string"
        assert len(translated) > 0, "Translated text should not be empty"
    else:
        # If failed, translated text should be None
        assert translated is None, "Translated text should be None on failure"


# ============================================================================
# Property 8: Error Handling for Speech and Translation Failures
# ============================================================================

# Feature: collaboration-orchestration-platform, Property 8: Error Handling for Speech and Translation Failures
@given(
    invalid_path=st.text(min_size=1, max_size=100).filter(lambda x: not os.path.exists(x))
)
@settings(max_examples=20)
def test_property_8_speech_error_handling(invalid_path):
    """
    Property 8: Error Handling for Speech and Translation Failures
    
    For any speech recognition or translation operation that fails, the system
    should return an error status without crashing.
    
    Validates: Requirements 2.7
    """
    processor = SpeechProcessor()
    
    # Attempt to process non-existent audio file
    success, text, message = processor.process_audio(invalid_path)
    
    # Should fail gracefully
    assert success is False, "Processing non-existent file should fail"
    assert text is None, "Text should be None on failure"
    assert isinstance(message, str), "Error message should be a string"
    assert len(message) > 0, "Error message should not be empty"


# Feature: collaboration-orchestration-platform, Property 8: Error Handling for Translation Failures
@given(
    text=st.one_of(st.just(""), st.just("   "), st.just(None))
)
@settings(max_examples=10)
def test_property_8_translation_error_handling(text):
    """
    Property 8: Error Handling for Translation Failures
    
    For any translation operation with invalid input, the system should return
    an error status without crashing.
    
    Validates: Requirements 2.7
    """
    translator = Translator()
    
    # Attempt to translate empty/invalid text
    success, translated, source_lang, message = translator.translate_to_english(text)
    
    # Should fail gracefully
    assert success is False, "Translation of empty text should fail"
    assert translated is None, "Translated text should be None on failure"
    assert isinstance(message, str), "Error message should be a string"
    assert len(message) > 0, "Error message should not be empty"


# ============================================================================
# Property 10: Collaboration Plan Structure Completeness
# ============================================================================

# Feature: collaboration-orchestration-platform, Property 10: Collaboration Plan Structure Completeness
@given(
    problem_text=st.text(min_size=10, max_size=500).filter(lambda x: x.strip())
)
@settings(max_examples=50, deadline=1000)
def test_property_10_collaboration_plan_structure_completeness(problem_text):
    """
    Property 10: Collaboration Plan Structure Completeness
    
    For any generated collaboration plan, the plan should contain all required fields:
    problem_type, urgency, affected_stakeholders, required_actions, dependencies,
    action_phases, suggested_roles, coordination_sequence, and checkpoints.
    
    Validates: Requirements 3.2, 3.3
    """
    # Use mock mode for deterministic testing
    generator = PlanGenerator(use_mock=True)
    
    # Generate plan
    plan = generator.generate_plan(problem_text)
    
    # Verify all required fields are present
    required_fields = [
        "problem_type",
        "urgency",
        "affected_stakeholders",
        "required_actions",
        "dependencies",
        "action_phases",
        "suggested_roles",
        "coordination_sequence",
        "checkpoints"
    ]
    
    for field in required_fields:
        assert field in plan, f"Plan should contain '{field}' field"
        assert plan[field] is not None, f"'{field}' should not be None"
    
    # Verify field types
    assert isinstance(plan["problem_type"], str), "problem_type should be a string"
    assert isinstance(plan["urgency"], str), "urgency should be a string"
    assert isinstance(plan["affected_stakeholders"], list), "affected_stakeholders should be a list"
    assert isinstance(plan["required_actions"], list), "required_actions should be a list"
    assert isinstance(plan["dependencies"], list), "dependencies should be a list"
    assert isinstance(plan["action_phases"], list), "action_phases should be a list"
    assert isinstance(plan["suggested_roles"], dict), "suggested_roles should be a dict"
    assert isinstance(plan["coordination_sequence"], list), "coordination_sequence should be a list"
    assert isinstance(plan["checkpoints"], list), "checkpoints should be a list"
    
    # Verify action_phases structure
    for phase in plan["action_phases"]:
        assert isinstance(phase, dict), "Each action phase should be a dict"
        assert "phase" in phase, "Action phase should have 'phase' field"
        assert "description" in phase, "Action phase should have 'description' field"
        assert "suggested_actors" in phase, "Action phase should have 'suggested_actors' field"
    
    # Verify suggested_roles structure
    assert "volunteers" in plan["suggested_roles"], "suggested_roles should have 'volunteers' key"
    assert "ngo" in plan["suggested_roles"], "suggested_roles should have 'ngo' key"
    assert "csr" in plan["suggested_roles"], "suggested_roles should have 'csr' key"
    
    assert isinstance(plan["suggested_roles"]["volunteers"], list), "volunteers should be a list"
    assert isinstance(plan["suggested_roles"]["ngo"], list), "ngo should be a list"
    assert isinstance(plan["suggested_roles"]["csr"], list), "csr should be a list"


# ============================================================================
# Property 12: AI Fallback Mode Generates Valid Plans
# ============================================================================

# Feature: collaboration-orchestration-platform, Property 12: AI Fallback Mode Generates Valid Plans
@given(
    problem_text=st.text(min_size=5, max_size=500)
)
@settings(max_examples=50, deadline=1000)
def test_property_12_ai_fallback_mode_generates_valid_plans(problem_text):
    """
    Property 12: AI Fallback Mode Generates Valid Plans
    
    For any problem text when the AI API is unavailable, the template-based fallback
    should still generate a collaboration plan with all required fields.
    
    Validates: Requirements 3.6
    """
    # Use mock mode to simulate API unavailability
    generator = PlanGenerator(use_mock=True)
    
    # Generate plan using fallback
    plan = generator.generate_plan(problem_text)
    
    # Verify plan is generated
    assert plan is not None, "Plan should be generated even in fallback mode"
    assert isinstance(plan, dict), "Plan should be a dictionary"
    
    # Verify all required fields are present
    required_fields = [
        "problem_type",
        "urgency",
        "affected_stakeholders",
        "required_actions",
        "dependencies",
        "action_phases",
        "suggested_roles",
        "coordination_sequence",
        "checkpoints"
    ]
    
    for field in required_fields:
        assert field in plan, f"Fallback plan should contain '{field}' field"
        assert plan[field] is not None, f"'{field}' should not be None in fallback mode"
    
    # Verify the plan is usable (has non-empty lists/dicts)
    assert len(plan["affected_stakeholders"]) > 0, "affected_stakeholders should not be empty"
    assert len(plan["required_actions"]) > 0, "required_actions should not be empty"
    assert len(plan["action_phases"]) > 0, "action_phases should not be empty"
    assert len(plan["coordination_sequence"]) > 0, "coordination_sequence should not be empty"
    assert len(plan["checkpoints"]) > 0, "checkpoints should not be empty"
    
    # Verify urgency is valid
    valid_urgencies = ["Low", "Medium", "High", "Critical"]
    assert plan["urgency"] in valid_urgencies, f"Urgency should be one of {valid_urgencies}"


# ============================================================================
# Additional Unit Tests for Edge Cases
# ============================================================================

class TestSpeechProcessorEdgeCases:
    """Unit tests for speech processor edge cases."""
    
    def test_process_audio_with_none_path(self):
        """Test that None path is handled gracefully."""
        processor = SpeechProcessor()
        success, text, message = processor.process_audio(None)
        
        assert success is False
        assert text is None
        assert isinstance(message, str)
    
    def test_process_audio_with_empty_path(self):
        """Test that empty path is handled gracefully."""
        processor = SpeechProcessor()
        success, text, message = processor.process_audio("")
        
        assert success is False
        assert text is None
        assert isinstance(message, str)


class TestTranslatorEdgeCases:
    """Unit tests for translator edge cases."""
    
    def test_translate_empty_string(self):
        """Test translation of empty string."""
        translator = Translator()
        success, translated, source_lang, message = translator.translate_to_english("")
        
        assert success is False
        assert translated is None
        assert "empty" in message.lower()
    
    def test_translate_whitespace_only(self):
        """Test translation of whitespace-only string."""
        translator = Translator()
        success, translated, source_lang, message = translator.translate_to_english("   ")
        
        assert success is False
        assert translated is None
    
    def test_translate_english_text(self):
        """Test translation of English text (should return as-is)."""
        translator = Translator()
        english_text = "This is an English sentence."
        success, translated, source_lang, message = translator.translate_to_english(english_text)
        
        # Should succeed and return the same text or similar
        assert success is True
        assert translated is not None
    
    def test_detect_language_empty_string(self):
        """Test language detection with empty string."""
        translator = Translator()
        lang = translator.detect_language("")
        
        # Should default to 'en'
        assert lang == 'en'
    
    def test_detect_language_whitespace(self):
        """Test language detection with whitespace."""
        translator = Translator()
        lang = translator.detect_language("   ")
        
        # Should default to 'en'
        assert lang == 'en'


class TestPlanGeneratorEdgeCases:
    """Unit tests for plan generator edge cases."""
    
    def test_generate_plan_empty_string(self):
        """Test plan generation with empty string."""
        generator = PlanGenerator(use_mock=True)
        plan = generator.generate_plan("")
        
        # Should still generate a valid plan
        assert plan is not None
        assert "problem_type" in plan
        assert "urgency" in plan
    
    def test_generate_plan_whitespace_only(self):
        """Test plan generation with whitespace-only string."""
        generator = PlanGenerator(use_mock=True)
        plan = generator.generate_plan("   ")
        
        # Should still generate a valid plan
        assert plan is not None
        assert "problem_type" in plan
    
    def test_generate_plan_with_keywords(self):
        """Test that plan generator recognizes keywords."""
        generator = PlanGenerator(use_mock=True)
        
        # Test infrastructure keywords
        plan = generator.generate_plan("We need to fix the broken water pipe")
        assert plan["problem_type"] == "Infrastructure"
        
        # Test health keywords
        plan = generator.generate_plan("There is a health crisis in our community")
        assert plan["problem_type"] == "Health"
        
        # Test education keywords
        plan = generator.generate_plan("Our school needs more teachers")
        assert plan["problem_type"] == "Education"
        
        # Test urgency keywords
        plan = generator.generate_plan("This is an urgent emergency situation")
        assert plan["urgency"] == "Critical"
    
    def test_generate_plan_without_api_key(self):
        """Test that plan generation works without API key."""
        generator = PlanGenerator(use_mock=False, api_key=None)
        plan = generator.generate_plan("Test problem")
        
        # Should fall back to mock mode
        assert plan is not None
        assert "problem_type" in plan
    
    def test_generate_plan_consistency(self):
        """Test that same input produces same plan in mock mode."""
        generator = PlanGenerator(use_mock=True)
        
        problem_text = "We need to fix the water supply"
        plan1 = generator.generate_plan(problem_text)
        plan2 = generator.generate_plan(problem_text)
        
        # Should produce consistent results
        assert plan1["problem_type"] == plan2["problem_type"]
        assert plan1["urgency"] == plan2["urgency"]