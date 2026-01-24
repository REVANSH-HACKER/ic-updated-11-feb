"""
Automated Database Backup Script for India Chamber
===================================================

This script creates backups of your database with timestamps.

Usage:
    python backup_database.py

Features:
    - Creates timestamped backup files
    - Keeps last 7 days of backups
    - Supports both SQLite and PostgreSQL
    - Logs backup activities
"""

import os
import sys
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.conf import settings


def get_backup_dir():
    """Get or create backup directory"""
    backup_dir = Path('backups')
    backup_dir.mkdir(exist_ok=True)
    return backup_dir


def get_timestamp():
    """Get current timestamp for filename"""
    return datetime.now().strftime('%Y%m%d_%H%M%S')


def backup_sqlite():
    """Backup SQLite database"""
    print("Backing up SQLite database...")

    db_path = settings.DATABASES['default']['NAME']
    backup_dir = get_backup_dir()
    timestamp = get_timestamp()
    backup_file = backup_dir / f'sqlite_backup_{timestamp}.db'

    try:
        # Copy SQLite file
        import shutil
        shutil.copy2(db_path, backup_file)
        print(f"[OK] SQLite backup created: {backup_file}")
        return str(backup_file)
    except Exception as e:
        print(f"[X] SQLite backup failed: {e}")
        return None


def backup_postgresql():
    """Backup PostgreSQL database"""
    print("Backing up PostgreSQL database...")

    db_config = settings.DATABASES['default']
    backup_dir = get_backup_dir()
    timestamp = get_timestamp()
    backup_file = backup_dir / f'postgres_backup_{timestamp}.sql'

    try:
        # Get DATABASE_URL from environment
        db_url = os.environ.get('DATABASE_URL', '')

        if not db_url:
            print("[X] DATABASE_URL not found in environment")
            return None

        # Use pg_dump
        command = f'pg_dump "{db_url}" > "{backup_file}"'
        subprocess.run(command, shell=True, check=True)
        print(f"[OK] PostgreSQL backup created: {backup_file}")
        return str(backup_file)
    except Exception as e:
        print(f"[X] PostgreSQL backup failed: {e}")
        return None


def backup_using_dumpdata():
    """Backup using Django dumpdata (works for all databases)"""
    print("Creating JSON backup using Django dumpdata...")

    backup_dir = get_backup_dir()
    timestamp = get_timestamp()
    backup_file = backup_dir / f'django_backup_{timestamp}.json'

    try:
        command = [
            'python', 'manage.py', 'dumpdata',
            '--natural-foreign',
            '--natural-primary',
            '--exclude=contenttypes',
            '--exclude=auth.Permission',
            '--exclude=sessions.Session',
            '--indent=2',
            f'--output={backup_file}'
        ]

        subprocess.run(command, check=True)
        print(f"[OK] Django JSON backup created: {backup_file}")
        return str(backup_file)
    except Exception as e:
        print(f"[X] Django backup failed: {e}")
        return None


def cleanup_old_backups(days=7):
    """Remove backups older than specified days"""
    print(f"\nCleaning up backups older than {days} days...")

    backup_dir = get_backup_dir()
    cutoff_date = datetime.now() - timedelta(days=days)

    removed_count = 0
    for file in backup_dir.iterdir():
        if file.is_file():
            file_time = datetime.fromtimestamp(file.stat().st_mtime)
            if file_time < cutoff_date:
                try:
                    file.unlink()
                    print(f"  Removed old backup: {file.name}")
                    removed_count += 1
                except Exception as e:
                    print(f"  Failed to remove {file.name}: {e}")

    if removed_count == 0:
        print("  No old backups to remove")
    else:
        print(f"  Removed {removed_count} old backup(s)")


def main():
    """Main backup function"""
    print("="*60)
    print("  India Chamber Database Backup")
    print("="*60)
    print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")

    # Detect database type
    db_engine = settings.DATABASES['default']['ENGINE']

    backups_created = []

    # Create database-specific backup
    if 'postgresql' in db_engine:
        backup_file = backup_postgresql()
        if backup_file:
            backups_created.append(backup_file)
    elif 'sqlite' in db_engine:
        backup_file = backup_sqlite()
        if backup_file:
            backups_created.append(backup_file)

    # Always create Django JSON backup (portable)
    backup_file = backup_using_dumpdata()
    if backup_file:
        backups_created.append(backup_file)

    # Cleanup old backups
    cleanup_old_backups(days=7)

    # Summary
    print("\n" + "="*60)
    if backups_created:
        print("[OK] BACKUP COMPLETED SUCCESSFULLY")
        print(f"  {len(backups_created)} backup file(s) created:")
        for backup in backups_created:
            file_size = Path(backup).stat().st_size / (1024 * 1024)  # MB
            print(f"    - {backup} ({file_size:.2f} MB)")
    else:
        print("[X] BACKUP FAILED")
        print("  No backup files were created")
    print("="*60 + "\n")

    return len(backups_created) > 0


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[!]  Backup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[X] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
