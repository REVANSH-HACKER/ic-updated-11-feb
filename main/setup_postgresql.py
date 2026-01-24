"""
Automated PostgreSQL Setup Script for India Chamber
===================================================

This script will:
1. Create PostgreSQL database
2. Update .env file
3. Run migrations
4. Optionally migrate data from SQLite
5. Create superuser

Usage:
    python setup_postgresql.py --password YOUR_POSTGRES_PASSWORD

Example:
    python setup_postgresql.py --password admin123

Optional flags:
    --migrate-data    Migrate existing SQLite data to PostgreSQL
    --skip-superuser  Skip superuser creation
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"[*] {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"  [OK] {description} completed successfully")
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        print(f"  [ERROR] {description} failed: {e.stderr}")
        return False, e.stderr

def create_database(password):
    """Create PostgreSQL database"""
    print_header("STEP 1: Creating PostgreSQL Database")

    import psycopg2
    from psycopg2 import sql
    from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

    try:
        print("[*] Connecting to PostgreSQL...")
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password=password,
            database='postgres'
        )

        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Check if database exists
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname='india_chamber'"
        )
        exists = cursor.fetchone()

        if exists:
            print("  [OK] Database 'india_chamber' already exists")
        else:
            cursor.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier('india_chamber')
                )
            )
            print("  [OK] Database 'india_chamber' created successfully")

        cursor.close()
        conn.close()
        return True

    except psycopg2.OperationalError as e:
        if 'password authentication failed' in str(e):
            print("  [ERROR] Invalid PostgreSQL password!")
            print("    Please provide the correct password you set during installation.")
        else:
            print(f"  [ERROR] {e}")
        return False
    except Exception as e:
        print(f"  [ERROR] {e}")
        return False

def update_env_file(password):
    """Update .env file with PostgreSQL connection"""
    print_header("STEP 2: Updating .env File")

    env_path = Path('.env')
    if not env_path.exists():
        print("  [ERROR] .env file not found!")
        return False

    try:
        with open(env_path, 'r') as f:
            content = f.read()

        # Add DATABASE_URL if not exists
        if 'DATABASE_URL=' not in content or content.find('DATABASE_URL=') == -1 or content[content.find('DATABASE_URL='):].startswith('# DATABASE_URL='):
            # Find the right place to insert
            if '# Database Configuration' in content:
                new_line = f"DATABASE_URL=postgresql://postgres:{password}@localhost:5432/india_chamber\n"
                content = content.replace(
                    '# Database Configuration',
                    f'# Database Configuration\n{new_line}'
                )
            else:
                content += f"\n\nDATABASE_URL=postgresql://postgres:{password}@localhost:5432/india_chamber\n"
        else:
            # Update existing DATABASE_URL
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith('DATABASE_URL=') or line.startswith('# DATABASE_URL='):
                    lines[i] = f"DATABASE_URL=postgresql://postgres:{password}@localhost:5432/india_chamber"
            content = '\n'.join(lines)

        with open(env_path, 'w') as f:
            f.write(content)

        print("  [OK] .env file updated with PostgreSQL connection")
        return True

    except Exception as e:
        print(f"  [ERROR] updating .env: {e}")
        return False

def run_migrations():
    """Run Django migrations"""
    print_header("STEP 3: Running Django Migrations")
    return run_command('python manage.py migrate', 'Running migrations')

def migrate_sqlite_data():
    """Migrate data from SQLite to PostgreSQL"""
    print_header("STEP 4: Migrating SQLite Data to PostgreSQL")

    # First, export from SQLite
    print("→ Exporting data from SQLite...")
    success, output = run_command(
        'python manage.py dumpdata --natural-foreign --natural-primary --exclude=contenttypes --exclude=auth.Permission > temp_data_export.json',
        'Exporting SQLite data'
    )

    if not success:
        return False

    # Now import to PostgreSQL
    print("\n→ Importing data to PostgreSQL...")
    return run_command('python manage.py loaddata temp_data_export.json', 'Importing data to PostgreSQL')

def create_superuser():
    """Prompt user to create superuser"""
    print_header("STEP 5: Creating Superuser Account")
    print("You'll now be prompted to create an admin account.\n")

    try:
        subprocess.run('python manage.py createsuperuser', shell=True, check=True)
        print("\n  ✓ Superuser created successfully")
        return True
    except subprocess.CalledProcessError:
        print("\n  ✗ Superuser creation skipped or failed")
        return False
    except KeyboardInterrupt:
        print("\n  ⚠ Superuser creation cancelled by user")
        return False

def main():
    parser = argparse.ArgumentParser(
        description='Automated PostgreSQL setup for India Chamber project'
    )
    parser.add_argument(
        '--password',
        required=True,
        help='PostgreSQL postgres user password'
    )
    parser.add_argument(
        '--migrate-data',
        action='store_true',
        help='Migrate existing SQLite data to PostgreSQL'
    )
    parser.add_argument(
        '--skip-superuser',
        action='store_true',
        help='Skip superuser creation'
    )

    args = parser.parse_args()

    print("\n" + "="*60)
    print("  PostgreSQL Setup for India Chamber")
    print("  Automated Database Migration & Configuration")
    print("="*60)

    # Step 1: Create database
    if not create_database(args.password):
        print("\n❌ Setup failed at database creation step.")
        sys.exit(1)

    # Step 2: Update .env
    if not update_env_file(args.password):
        print("\n❌ Setup failed at .env update step.")
        sys.exit(1)

    # Step 3: Run migrations
    success, output = run_migrations()
    if not success:
        print("\n❌ Setup failed at migrations step.")
        sys.exit(1)

    # Step 4: Migrate data (optional)
    if args.migrate_data:
        success, output = migrate_sqlite_data()
        if not success:
            print("\n⚠️  Data migration failed, but database is set up.")
            print("    You can try migrating data manually later.")

    # Step 5: Create superuser (optional)
    if not args.skip_superuser:
        create_superuser()

    # Success message
    print_header("✅ SETUP COMPLETE!")
    print("Your PostgreSQL database is ready to use!\n")
    print("Next steps:")
    print("  1. Start the development server:")
    print("     python manage.py runserver")
    print("\n  2. Access the admin panel:")
    print("     http://127.0.0.1:8000/admin/")
    print("\n  3. View the setup guide:")
    print("     See POSTGRESQL_SETUP_GUIDE.md for detailed information")
    print("\n" + "="*60 + "\n")

    print("📊 Your admin panel will show:")
    print("  • Users (registered users)")
    print("  • Contact Queries (all form submissions)")
    print("  • Membership Applications (join requests)")
    print("  • REF Registrations (event signups with payment tracking)")
    print("  • Newsletter Subscribers")
    print("  • And much more...")
    print("\n" + "="*60 + "\n")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)
