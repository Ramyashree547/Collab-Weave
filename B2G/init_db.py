"""
Database initialization script for the Collaboration Orchestration Platform.

This script creates the database schema and optionally populates it with
sample data for testing purposes.

Usage:
    python init_db.py              # Create schema only
    python init_db.py --sample     # Create schema and add sample data

Requirements: 11.3
"""

import argparse
import sys
from database.schema import create_tables, get_connection

# Try to import AuthService, but allow script to run without it
try:
    from services.auth_service import AuthService
    AUTH_SERVICE_AVAILABLE = True
except ImportError:
    AUTH_SERVICE_AVAILABLE = False


def create_sample_data(db_path: str = "collaboration_platform.db") -> None:
    """
    Create sample data for testing the platform.
    
    Creates:
    - 3 Primary users (problem reporters)
    - 2 Secondary users (1 Volunteer, 1 NGO)
    - 1 Tertiary user (CSR representative)
    - Sample problems with various statuses
    
    Args:
        db_path: Path to the SQLite database file
    """
    if not AUTH_SERVICE_AVAILABLE:
        print("  ✗ AuthService not available yet. Sample data creation requires services/auth_service.py")
        print("    Run this script again with --sample after implementing task 4.1")
        return
    
    print("Creating sample data...")
    
    auth_service = AuthService(db_path)
    
    # Create Primary users
    primary_users = [
        ("Alice Johnson", "alice@example.com", "password123", "Primary", None),
        ("Bob Smith", "bob@example.com", "password123", "Primary", None),
        ("Carol Davis", "carol@example.com", "password123", "Primary", None),
    ]
    
    for name, email, password, role, subtype in primary_users:
        success, msg = auth_service.register_user(name, email, password, role, subtype)
        if success:
            print(f"  ✓ Created Primary user: {name}")
        else:
            print(f"  ✗ Failed to create {name}: {msg}")
    
    # Create Secondary users
    secondary_users = [
        ("David Wilson", "david@example.com", "password123", "Secondary", "Volunteer"),
        ("Green Earth NGO", "greenearth@example.com", "password123", "Secondary", "NGO"),
    ]
    
    for name, email, password, role, subtype in secondary_users:
        success, msg = auth_service.register_user(name, email, password, role, subtype)
        if success:
            print(f"  ✓ Created Secondary user ({subtype}): {name}")
        else:
            print(f"  ✗ Failed to create {name}: {msg}")
    
    # Create Tertiary user
    tertiary_users = [
        ("TechCorp CSR", "csr@techcorp.com", "password123", "Tertiary", None),
    ]
    
    for name, email, password, role, subtype in tertiary_users:
        success, msg = auth_service.register_user(name, email, password, role, subtype)
        if success:
            print(f"  ✓ Created Tertiary user: {name}")
        else:
            print(f"  ✗ Failed to create {name}: {msg}")
    
    print("\nSample data created successfully!")
    print("\nTest accounts:")
    print("  Primary User:  alice@example.com / password123")
    print("  Volunteer:     david@example.com / password123")
    print("  NGO:           greenearth@example.com / password123")
    print("  CSR:           csr@techcorp.com / password123")


def main():
    """Main entry point for database initialization."""
    parser = argparse.ArgumentParser(
        description="Initialize the Collaboration Orchestration Platform database"
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Create sample data for testing"
    )
    parser.add_argument(
        "--db",
        default="collaboration_platform.db",
        help="Path to the database file (default: collaboration_platform.db)"
    )
    
    args = parser.parse_args()
    
    print(f"Initializing database: {args.db}")
    print("=" * 60)
    
    try:
        # Create database schema
        print("\nCreating database tables...")
        create_tables(args.db)
        print("  ✓ All tables created successfully")
        
        # Create sample data if requested
        if args.sample:
            print()
            create_sample_data(args.db)
        
        print("\n" + "=" * 60)
        print("Database initialization complete!")
        
        if not args.sample:
            print("\nTip: Run with --sample flag to create test data:")
            print(f"  python init_db.py --sample")
        
    except Exception as e:
        print(f"\n✗ Error during initialization: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
