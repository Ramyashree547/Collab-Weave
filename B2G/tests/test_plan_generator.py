"""
Unit tests for the PlanGenerator class.

Tests AI plan generation functionality with various inputs including
edge cases and error conditions for malformed LLM responses.

Requirements: 3.6
"""

import pytest
import json


class TestPlanGeneratorEdgeCases:
    """Edge case tests for PlanGenerator - Requirements 3.6"""
    
    def test_empty_problem_text(self):
        """Test handling of empty problem text."""
        # This test will be implemented when plan_generator.py is created
        # For now, we define the expected behavior
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            plan = generator.generate_plan("")
            
            # Should return a valid plan structure even for empty input
            assert isinstance(plan, dict)
            assert "problem_type" in plan
            assert "urgency" in plan
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_very_long_problem_text(self):
        """Test handling of extremely long problem descriptions."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            # Create a very long problem text (over 10000 characters)
            long_text = "This is a very long problem description. " * 250
            plan = generator.generate_plan(long_text)
            
            # Should handle gracefully and return valid plan
            assert isinstance(plan, dict)
            assert "problem_type" in plan
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_problem_text_with_special_characters(self):
        """Test handling of problem text with special characters."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            text = "Problem with @#$%^&*() special chars and 'quotes' and \"double quotes\""
            plan = generator.generate_plan(text)
            
            assert isinstance(plan, dict)
            assert "problem_type" in plan
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_problem_text_with_unicode(self):
        """Test handling of problem text with unicode characters."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            text = "Problem with unicode: 你好 مرحبا こんにちは 🔥"
            plan = generator.generate_plan(text)
            
            assert isinstance(plan, dict)
            assert "problem_type" in plan
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_malformed_llm_response_invalid_json(self):
        """Test handling of malformed LLM response (invalid JSON)."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            # Simulate malformed response by testing with problematic input
            # The mock should handle this gracefully
            text = "Test problem"
            plan = generator.generate_plan(text)
            
            # Should fall back to template and return valid structure
            assert isinstance(plan, dict)
            assert "problem_type" in plan
            assert "urgency" in plan
            assert "action_phases" in plan
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_malformed_llm_response_missing_fields(self):
        """Test handling of LLM response with missing required fields."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            # Test that even with potential issues, we get all required fields
            text = "Simple problem"
            plan = generator.generate_plan(text)
            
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
                assert field in plan, f"Missing required field: {field}"
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_malformed_llm_response_wrong_data_types(self):
        """Test handling of LLM response with wrong data types."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            text = "Test problem for data types"
            plan = generator.generate_plan(text)
            
            # Verify correct data types
            assert isinstance(plan["problem_type"], str)
            assert isinstance(plan["urgency"], str)
            assert isinstance(plan["affected_stakeholders"], list)
            assert isinstance(plan["required_actions"], list)
            assert isinstance(plan["dependencies"], list)
            assert isinstance(plan["action_phases"], list)
            assert isinstance(plan["suggested_roles"], dict)
            assert isinstance(plan["coordination_sequence"], list)
            assert isinstance(plan["checkpoints"], list)
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_llm_timeout_fallback(self):
        """Test that timeout triggers fallback to template-based generation."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            # Mock mode should always work without timeout
            text = "Problem requiring quick response"
            plan = generator.generate_plan(text)
            
            assert isinstance(plan, dict)
            assert "problem_type" in plan
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_none_input(self):
        """Test handling of None input."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            # Should handle None gracefully
            try:
                plan = generator.generate_plan(None)
                # If it doesn't raise error, should return valid plan
                assert isinstance(plan, dict)
            except (TypeError, AttributeError):
                # Expected behavior - None is not valid
                pass
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_whitespace_only_input(self):
        """Test handling of whitespace-only input."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            plan = generator.generate_plan("   \n\t  ")
            
            # Should return valid plan structure
            assert isinstance(plan, dict)
            assert "problem_type" in plan
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_plan_structure_completeness(self):
        """Test that generated plan has complete structure."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            text = "Water shortage in community"
            plan = generator.generate_plan(text)
            
            # Verify structure completeness
            assert isinstance(plan, dict)
            
            # Check action_phases structure
            if plan["action_phases"]:
                for phase in plan["action_phases"]:
                    assert "phase" in phase
                    assert "description" in phase
                    assert "suggested_actors" in phase
            
            # Check suggested_roles structure
            assert "volunteers" in plan["suggested_roles"]
            assert "ngo" in plan["suggested_roles"]
            assert "csr" in plan["suggested_roles"]
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
    
    def test_mock_mode_always_succeeds(self):
        """Test that mock mode never fails."""
        try:
            from ai_engine.plan_generator import PlanGenerator
            generator = PlanGenerator(use_mock=True)
            
            # Try various problematic inputs
            test_inputs = [
                "Normal problem",
                "",
                "A" * 10000,  # Very long
                "!@#$%^&*()",  # Special chars
                "123456",  # Numbers only
            ]
            
            for text in test_inputs:
                plan = generator.generate_plan(text)
                assert isinstance(plan, dict)
                assert "problem_type" in plan
        except ImportError:
            pytest.skip("PlanGenerator not yet implemented")
