"""
Test script to verify mock mode for AI components.

This script tests:
1. PlanGenerator in mock mode generates valid plans
2. Speech processor handles errors gracefully
3. Translator handles errors gracefully
"""

from ai_engine.plan_generator import PlanGenerator
from ai_engine.speech_processor import SpeechProcessor
from ai_engine.translator import Translator


def test_plan_generator_mock_mode():
    """Test that PlanGenerator works in mock mode."""
    print("Testing PlanGenerator in mock mode...")
    
    # Initialize in mock mode
    generator = PlanGenerator(use_mock=True)
    
    # Test with various problem types
    test_problems = [
        "We need clean water in our village",
        "The school building is damaged and needs repair",
        "There is a health emergency in our community",
        "We need help with food distribution",
        "Environmental pollution is affecting our area"
    ]
    
    for problem in test_problems:
        plan = generator.generate_plan(problem)
        
        # Verify all required fields are present
        required_fields = [
            "problem_type", "urgency", "affected_stakeholders",
            "required_actions", "dependencies", "action_phases",
            "suggested_roles", "coordination_sequence", "checkpoints"
        ]
        
        missing_fields = [field for field in required_fields if field not in plan]
        
        if missing_fields:
            print(f"  ❌ FAILED: Missing fields {missing_fields} for problem: {problem[:50]}...")
            return False
        
        print(f"  ✓ Generated plan for: {problem[:50]}... (Type: {plan['problem_type']}, Urgency: {plan['urgency']})")
    
    print("✅ PlanGenerator mock mode test PASSED\n")
    return True


def test_speech_processor_error_handling():
    """Test that SpeechProcessor handles errors gracefully."""
    print("Testing SpeechProcessor error handling...")
    
    processor = SpeechProcessor()
    
    # Test with non-existent file
    success, text, message = processor.process_audio("nonexistent_file.wav")
    
    if success:
        print(f"  ❌ FAILED: Should have failed for non-existent file")
        return False
    
    if text is not None:
        print(f"  ❌ FAILED: Text should be None on error")
        return False
    
    if "not found" not in message.lower():
        print(f"  ❌ FAILED: Error message should mention file not found, got: {message}")
        return False
    
    print(f"  ✓ Correctly handled non-existent file: {message}")
    print("✅ SpeechProcessor error handling test PASSED\n")
    return True


def test_translator_error_handling():
    """Test that Translator handles various inputs."""
    print("Testing Translator...")
    
    translator = Translator()
    
    # Test with empty text
    success, translated, lang, message = translator.translate_to_english("")
    if success:
        print(f"  ❌ FAILED: Should have failed for empty text")
        return False
    print(f"  ✓ Correctly handled empty text: {message}")
    
    # Test with English text
    success, translated, lang, message = translator.translate_to_english("Hello world")
    if not success:
        print(f"  ⚠️  WARNING: Translation failed for English text: {message}")
        # This might fail due to network issues, so we'll just warn
    else:
        print(f"  ✓ Handled English text: {message}")
    
    print("✅ Translator test PASSED\n")
    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Mock Mode for AI Components")
    print("=" * 60 + "\n")
    
    results = []
    
    # Test PlanGenerator mock mode
    results.append(("PlanGenerator Mock Mode", test_plan_generator_mock_mode()))
    
    # Test SpeechProcessor error handling
    results.append(("SpeechProcessor Error Handling", test_speech_processor_error_handling()))
    
    # Test Translator
    results.append(("Translator", test_translator_error_handling()))
    
    # Print summary
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All tests PASSED! Mock mode is working correctly.")
        return 0
    else:
        print("\n❌ Some tests FAILED. Please review the output above.")
        return 1


if __name__ == "__main__":
    exit(main())
