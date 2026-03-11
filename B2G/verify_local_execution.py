"""
Verification Script for Local Execution Requirements

This script verifies that the Collaboration Orchestration Platform meets
the local execution requirements:
- Requirement 10.7: Runnable with streamlit run app.py
- Requirement 11.1: Runs entirely on local machine
- Requirement 11.5: Starts successfully with dependencies installed
- Requirement 11.7: Uses mock implementations when APIs unavailable

Usage: python verify_local_execution.py
"""

import sys
import os
import subprocess
import importlib
import sqlite3
from pathlib import Path


class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.RESET}\n")


def print_success(text):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")


def print_error(text):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")


def print_warning(text):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.RESET}")


def print_info(text):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.RESET}")


def verify_dependencies():
    """
    Verify all required dependencies are installed.
    Tests Requirement 11.1 and 11.5.
    """
    print_header("Verifying Dependencies (Requirements 11.1, 11.5)")
    
    required_packages = [
        'streamlit',
        'speech_recognition',
        'deep_translator',
        'openai',
        'hypothesis',
        'pytest'
    ]
    
    all_installed = True
    
    for package in required_packages:
        try:
            # Handle package name differences
            import_name = package
            if package == 'speech_recognition':
                import_name = 'speech_recognition'
            elif package == 'deep_translator':
                import_name = 'deep_translator'
            
            module = importlib.import_module(import_name)
            version = getattr(module, '__version__', 'unknown')
            print_success(f"{package} installed (version: {version})")
        except ImportError:
            print_error(f"{package} NOT installed")
            all_installed = False
    
    return all_installed


def verify_project_structure():
    """
    Verify all required files and directories exist.
    Tests Requirement 11.1.
    """
    print_header("Verifying Project Structure (Requirement 11.1)")
    
    required_files = [
        'app.py',
        'init_db.py',
        'requirements.txt',
        'README.md',
        'database/__init__.py',
        'database/schema.py',
        'database/queries.py',
        'services/__init__.py',
        'services/auth_service.py',
        'services/problem_service.py',
        'services/collaboration_service.py',
        'services/funding_service.py',
        'ai_engine/__init__.py',
        'ai_engine/speech_processor.py',
        'ai_engine/translator.py',
        'ai_engine/plan_generator.py',
        'ui/__init__.py',
        'ui/auth_pages.py',
        'ui/primary_pages.py',
        'ui/secondary_pages.py',
        'ui/tertiary_pages.py'
    ]
    
    all_exist = True
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print_success(f"{file_path} exists")
        else:
            print_error(f"{file_path} NOT found")
            all_exist = False
    
    return all_exist


def verify_database_initialization():
    """
    Verify database can be initialized successfully.
    Tests Requirement 11.1.
    """
    print_header("Verifying Database Initialization (Requirement 11.1)")
    
    db_path = "collaboration_platform.db"
    
    try:
        # Remove existing database for clean test
        if os.path.exists(db_path):
            os.remove(db_path)
            print_info(f"Removed existing database: {db_path}")
        
        # Run init_db.py
        result = subprocess.run(
            [sys.executable, 'init_db.py'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print_success("Database initialization script executed successfully")
        else:
            print_error(f"Database initialization failed: {result.stderr}")
            return False
        
        # Verify database file was created
        if os.path.exists(db_path):
            print_success(f"Database file created: {db_path}")
        else:
            print_error("Database file was not created")
            return False
        
        # Verify tables exist
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        required_tables = [
            'users',
            'problems',
            'collaboration_plans',
            'participation',
            'proposals',
            'funding',
            'progress_updates'
        ]
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        existing_tables = [row[0] for row in cursor.fetchall()]
        
        all_tables_exist = True
        for table in required_tables:
            if table in existing_tables:
                print_success(f"Table '{table}' exists")
            else:
                print_error(f"Table '{table}' NOT found")
                all_tables_exist = False
        
        conn.close()
        return all_tables_exist
        
    except subprocess.TimeoutExpired:
        print_error("Database initialization timed out")
        return False
    except Exception as e:
        print_error(f"Database initialization error: {str(e)}")
        return False


def verify_mock_mode():
    """
    Verify AI components work in mock mode without external APIs.
    Tests Requirement 11.7.
    """
    print_header("Verifying Mock Mode for AI Components (Requirement 11.7)")
    
    try:
        # Ensure no API keys are set
        original_openai_key = os.environ.get('OPENAI_API_KEY')
        if 'OPENAI_API_KEY' in os.environ:
            del os.environ['OPENAI_API_KEY']
        
        # Test speech processor
        print_info("Testing SpeechProcessor mock mode...")
        from ai_engine.speech_processor import SpeechProcessor
        sp = SpeechProcessor()
        print_success("SpeechProcessor initialized successfully")
        
        # Test translator
        print_info("Testing Translator...")
        from ai_engine.translator import Translator
        translator = Translator()
        
        # Test language detection
        detected_lang = translator.detect_language("Hello world")
        print_success(f"Translator.detect_language() works (detected: {detected_lang})")
        
        # Test translation (using correct API signature)
        success, translated, source_lang, message = translator.translate_to_english("Hello")
        if success:
            print_success(f"Translator.translate_to_english() works (result: {translated})")
        else:
            print_warning(f"Translator.translate_to_english() returned: {message}")
        
        # Test plan generator in mock mode
        print_info("Testing PlanGenerator mock mode...")
        from ai_engine.plan_generator import PlanGenerator
        pg = PlanGenerator()
        
        test_problem = "The street lights are broken in our neighborhood"
        plan = pg.generate_plan(test_problem)
        
        if plan and isinstance(plan, dict):
            print_success("PlanGenerator.generate_plan() works in mock mode")
            
            # Verify plan structure
            required_fields = [
                'problem_type',
                'urgency_level',
                'affected_stakeholders',
                'required_actions',
                'suggested_roles',
                'coordination_sequence',
                'progress_checkpoints'
            ]
            
            all_fields_present = True
            for field in required_fields:
                if field in plan:
                    print_success(f"  Plan contains '{field}'")
                else:
                    print_error(f"  Plan missing '{field}'")
                    all_fields_present = False
            
            if not all_fields_present:
                return False
        else:
            print_error("PlanGenerator.generate_plan() did not return valid plan")
            return False
        
        # Restore original API key if it existed
        if original_openai_key:
            os.environ['OPENAI_API_KEY'] = original_openai_key
        
        return True
        
    except Exception as e:
        print_error(f"Mock mode verification error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def verify_app_imports():
    """
    Verify app.py can be imported without errors.
    Tests Requirement 10.7 and 11.5.
    """
    print_header("Verifying App Imports (Requirements 10.7, 11.5)")
    
    try:
        # Test importing main app module
        print_info("Importing app.py...")
        import app
        print_success("app.py imported successfully")
        
        # Verify key functions exist
        required_functions = [
            'initialize_session_state',
            'check_authentication',
            'render_sidebar_navigation',
            'render_main_content',
            'main'
        ]
        
        all_functions_exist = True
        for func_name in required_functions:
            if hasattr(app, func_name):
                print_success(f"Function '{func_name}' exists")
            else:
                print_error(f"Function '{func_name}' NOT found")
                all_functions_exist = False
        
        return all_functions_exist
        
    except Exception as e:
        print_error(f"App import error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def verify_streamlit_command():
    """
    Verify streamlit command is available.
    Tests Requirement 10.7 and 11.5.
    """
    print_header("Verifying Streamlit Command (Requirements 10.7, 11.5)")
    
    try:
        # Check if streamlit is in PATH
        result = subprocess.run(
            ['streamlit', '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            version = result.stdout.strip()
            print_success(f"Streamlit command available: {version}")
            return True
        else:
            print_error("Streamlit command failed")
            return False
            
    except FileNotFoundError:
        print_error("Streamlit command not found in PATH")
        print_info("Try running: pip install streamlit")
        return False
    except subprocess.TimeoutExpired:
        print_error("Streamlit command timed out")
        return False
    except Exception as e:
        print_error(f"Streamlit verification error: {str(e)}")
        return False


def main():
    """Main verification function"""
    print(f"\n{Colors.BOLD}Collaboration Orchestration Platform{Colors.RESET}")
    print(f"{Colors.BOLD}Local Execution Verification{Colors.RESET}")
    print(f"{Colors.BOLD}Testing Requirements: 10.7, 11.1, 11.5, 11.7{Colors.RESET}")
    
    results = {}
    
    # Run all verification checks
    results['dependencies'] = verify_dependencies()
    results['structure'] = verify_project_structure()
    results['database'] = verify_database_initialization()
    results['mock_mode'] = verify_mock_mode()
    results['app_imports'] = verify_app_imports()
    results['streamlit_cmd'] = verify_streamlit_command()
    
    # Print summary
    print_header("Verification Summary")
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "PASSED" if passed else "FAILED"
        color = Colors.GREEN if passed else Colors.RED
        print(f"{color}{status}{Colors.RESET} - {check.replace('_', ' ').title()}")
    
    print()
    
    if all_passed:
        print_success("All verification checks PASSED!")
        print()
        print_info("The platform is ready for local execution.")
        print_info("To run the application:")
        print(f"  {Colors.BOLD}streamlit run app.py{Colors.RESET}")
        print()
        print_info("Requirements verified:")
        print("  ✓ 10.7: Runnable with 'streamlit run app.py'")
        print("  ✓ 11.1: Runs entirely on local machine")
        print("  ✓ 11.5: Starts successfully with dependencies installed")
        print("  ✓ 11.7: Uses mock implementations when APIs unavailable")
        return 0
    else:
        print_error("Some verification checks FAILED!")
        print()
        print_warning("Please address the failed checks before running the application.")
        print_info("Refer to README.md for troubleshooting guidance.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
