"""
PostgreSQL Database Creation Script for India Chamber
Run this script to create the india_chamber database.

Usage:
    python create_pg_database.py <your_postgres_password>

Example:
    python create_pg_database.py admin123
"""

import sys
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def create_database(password):
    """Create the india_chamber database in PostgreSQL"""
    try:
        # Connect to PostgreSQL default database
        print("Connecting to PostgreSQL...")
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password=password,
            database='postgres'
        )

        # Set autocommit mode
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Check if database already exists
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname='india_chamber'"
        )
        exists = cursor.fetchone()

        if exists:
            print("✓ Database 'india_chamber' already exists!")
        else:
            # Create the database
            cursor.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier('india_chamber')
                )
            )
            print("✓ Database 'india_chamber' created successfully!")

        cursor.close()
        conn.close()

        print("\nNext steps:")
        print("1. Run: python manage.py migrate")
        print("2. Run: python manage.py createsuperuser")
        print("3. Run: python manage.py runserver")

        return True

    except psycopg2.OperationalError as e:
        if 'password authentication failed' in str(e):
            print("✗ ERROR: Invalid PostgreSQL password!")
            print("Please provide the correct password you set during PostgreSQL installation.")
            return False
        else:
            print(f"✗ ERROR: {e}")
            return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python create_pg_database.py <postgres_password>")
        print("\nExample: python create_pg_database.py admin123")
        sys.exit(1)

    password = sys.argv[1]
    success = create_database(password)
    sys.exit(0 if success else 1)
