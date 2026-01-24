#!/usr/bin/env python
"""Final PostgreSQL setup with timeout handling"""

import psycopg2
from psycopg2 import sql
import time

def setup_database():
    """Create database and handle timeouts"""

    print("Creating PostgreSQL database...")
    print("-" * 50)

    try:
        # First connection to postgres default database
        print("[1] Connecting to postgres (default)...")
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password='revansh',
            database='postgres',
            connect_timeout=5
        )
        conn.autocommit = True
        cursor = conn.cursor()
        print("    [OK] Connected!")

        # Check if database exists
        print("[2] Checking for existing database...")
        cursor.execute("""
            SELECT 1 FROM pg_database WHERE datname = 'india_chamber'
        """)
        exists = cursor.fetchone()

        if exists:
            print("    [OK] Database 'india_chamber' already exists")
        else:
            print("[3] Creating database...")
            cursor.execute(sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier('india_chamber')
            ))
            print("    [OK] Database created!")

        cursor.close()
        conn.close()

        # Now test connection to the new database
        print("[4] Testing new database connection...")
        test_conn = psycopg2.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password='revansh',
            database='india_chamber',
            connect_timeout=5
        )
        test_conn.close()
        print("    [OK] Connection successful!")

        print("-" * 50)
        print("DATABASE SETUP COMPLETE!")
        return True

    except psycopg2.OperationalError as e:
        print(f"    [ERROR] {e}")
        return False
    except Exception as e:
        print(f"    [ERROR] {type(e).__name__}: {e}")
        return False

if __name__ == '__main__':
    if setup_database():
        print("\nNow run: python manage.py runserver")
    else:
        print("\nSetup failed. Check PostgreSQL is running.")
