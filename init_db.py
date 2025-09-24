#!/usr/bin/env python3
"""
Database initialization script for Random Number Generator API.

This script creates the database tables and can be run independently
to set up the database before starting the API server.
"""

import asyncio
import os
from database import create_tables, drop_tables

async def init_database():
    """Initialize the database by creating all tables."""
    print("Creating database tables...")
    try:
        await create_tables()
        print("✅ Database tables created successfully!")
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        raise

async def reset_database():
    """Reset the database by dropping and recreating all tables."""
    print("⚠️  Resetting database (this will delete all data)...")
    try:
        await drop_tables()
        print("🗑️  Dropped all tables")
        await create_tables()
        print("✅ Database reset successfully!")
    except Exception as e:
        print(f"❌ Error resetting database: {e}")
        raise

if __name__ == "__main__":
    import sys
    
    # Check if DATABASE_URL is set
    db_url = os.getenv("DATABASE_URL")
    if not db_url or "postgresql" not in db_url:
        print("⚠️  Warning: DATABASE_URL not set or not a PostgreSQL URL")
        print("   Using default: postgresql+asyncpg://postgres:password@localhost:5432/random_number_api")
        print("   Make sure PostgreSQL is running and the database exists.")
        print()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--reset":
        # Reset database (drop and recreate tables)
        asyncio.run(reset_database())
    else:
        # Just create tables
        asyncio.run(init_database())
    
    print("\n📝 Next steps:")
    print("1. Make sure PostgreSQL is running")
    print("2. Create the database if it doesn't exist:")
    print("   psql -c 'CREATE DATABASE random_number_api;'")
    print("3. Install dependencies: pip install -r requirements.txt")
    print("4. Start the API server: python main.py")
