"""
Test script to verify all imports work correctly.
"""

import sys

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    
    errors = []
    
    # Test standard library imports
    try:
        import sqlite3
        print("  ✓ sqlite3")
    except ImportError as e:
        errors.append(f"sqlite3: {e}")
    
    # Test third-party imports
    try:
        import streamlit
        print(f"  ✓ streamlit (version {streamlit.__version__})")
    except ImportError as e:
        errors.append(f"streamlit: {e}")
    
    try:
        import speech_recognition
        print(f"  ✓ speech_recognition (version {speech_recognition.__version__})")
    except ImportError as e:
        errors.append(f"speech_recognition: {e}")
    
    try:
        import deep_translator
        print(f"  ✓ deep_translator")
    except ImportError as e:
        errors.append(f"deep_translator: {e}")
    
    try:
        import openai
        print(f"  ✓ openai (version {openai.__version__})")
    except ImportError as e:
        errors.append(f"openai: {e}")
    
    try:
        import hypothesis
        print(f"  ✓ hypothesis (version {hypothesis.__version__})")
    except ImportError as e:
        errors.append(f"hypothesis: {e}")
    
    try:
        import pytest
        print(f"  ✓ pytest (version {pytest.__version__})")
    except ImportError as e:
        errors.append(f"pytest: {e}")
    
    # Test project module imports
    print("\nTesting project modules...")
    
    try:
        from database import schema, queries
        print("  ✓ database.schema")
        print("  ✓ database.queries")
    except ImportError as e:
        errors.append(f"database modules: {e}")
    
    try:
        from services import auth_service, problem_service, collaboration_service, funding_service
        print("  ✓ services.auth_service")
        print("  ✓ services.problem_service")
        print("  ✓ services.collaboration_service")
        print("  ✓ services.funding_service")
    except ImportError as e:
        errors.append(f"services modules: {e}")
    
    try:
        from ai_engine import speech_processor, translator, plan_generator
        print("  ✓ ai_engine.speech_processor")
        print("  ✓ ai_engine.translator")
        print("  ✓ ai_engine.plan_generator")
    except ImportError as e:
        errors.append(f"ai_engine modules: {e}")
    
    try:
        from ui import auth_pages, primary_pages, secondary_pages, tertiary_pages
        print("  ✓ ui.auth_pages")
        print("  ✓ ui.primary_pages")
        print("  ✓ ui.secondary_pages")
        print("  ✓ ui.tertiary_pages")
    except ImportError as e:
        errors.append(f"ui modules: {e}")
    
    # Print results
    print("\n" + "=" * 60)
    if errors:
        print("❌ Import errors found:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("✅ All imports successful!")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
