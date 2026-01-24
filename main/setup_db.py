#!/usr/bin/env python
"""Simple PostgreSQL setup for India Chamber"""

import sys
import subprocess
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def setup():
    password = 'revansh'
    db_name = 'india_chamber'

    print("=" * 60)
    print("PostgreSQL Setup for India Chamber")
    print("=" * 60)

    # Step 1: Create database
    print("\n[1/3] Creating database...")
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password=password,
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Drop existing if exists (don't worry if it fails)
        try:
            cursor.execute(f"DROP DATABASE IF EXISTS {db_name}")
            print("     - Dropped existing database")
        except:
            pass

        # Create new
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(
            sql.Identifier(db_name)
        ))
        print("     [OK] Database created!")

        cursor.close()
        conn.close()
    except Exception as e:
        print(f"     [ERROR] {e}")
        sys.exit(1)

    # Step 2: Update .env
    print("\n[2/3] Updating .env file...")
    try:
        with open('.env', 'r') as f:
            content = f.read()

        # Replace or add DATABASE_URL
        lines = content.split('\n')
        found = False
        for i, line in enumerate(lines):
            if line.startswith('DATABASE_URL=') or line.startswith('# DATABASE_URL='):
                lines[i] = f"DATABASE_URL=postgresql://postgres:{password}@localhost:5432/{db_name}"
                found = True
                break

        if not found:
            lines.insert(8, f"DATABASE_URL=postgresql://postgres:{password}@localhost:5432/{db_name}")

        with open('.env', 'w') as f:
            f.write('\n'.join(lines))

        print("     [OK] .env updated!")
    except Exception as e:
        print(f"     [ERROR] {e}")
        sys.exit(1)

    # Step 3: Run migrations
    print("\n[3/3] Running migrations...")
    try:
        result = subprocess.run(
            ['python', 'manage.py', 'migrate'],
            check=True,
            capture_output=True,
            text=True
        )
        print("     [OK] Migrations completed!")
        if result.stdout:
            print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"     [ERROR] {e.stderr}")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("SETUP COMPLETE! You can now run:")
    print("  python manage.py runserver")
    print("=" * 60 + "\n")

if __name__ == '__main__':
    try:
        setup()
    except KeyboardInterrupt:
        print("\n[CANCELLED] Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        sys.exit(1)
