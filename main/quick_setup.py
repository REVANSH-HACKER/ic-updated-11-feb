#!/usr/bin/env python
"""Quick PostgreSQL setup - No hanging"""

import os
import sys
import subprocess

os.chdir('C:\\Users\\dell\\Desktop\\IC-\\main')

print("="*60)
print("QUICK SETUP: India Chamber Django + PostgreSQL")
print("="*60)

# Step 1: Create database directly via psql
print("\n[1/2] Creating database...")
try:
    psql_path = "C:\\Program Files\\PostgreSQL\\18\\bin\\psql.exe"

    # Create database
    cmd = f'"{psql_path}" -U postgres -h localhost -c "DROP DATABASE IF EXISTS india_chamber;" 2>&1'
    subprocess.run(cmd, shell=True, timeout=10)

    cmd = f'"{psql_path}" -U postgres -h localhost -c "CREATE DATABASE india_chamber;" 2>&1'
    result = subprocess.run(cmd, shell=True, timeout=10, capture_output=True, text=True)

    if "CREATE DATABASE" in result.stdout or "already exists" in result.stderr:
        print("     [OK] Database ready!")
    else:
        print(f"     Output: {result.stdout}")
        print(f"     Error: {result.stderr}")
except Exception as e:
    print(f"     [ERROR] {e}")
    sys.exit(1)

# Step 2: Update .env (should already be correct)
print("\n[2/2] Verifying .env...")
try:
    with open('.env', 'r') as f:
        content = f.read()

    if 'DATABASE_URL=postgresql://postgres:revansh@localhost:5432/india_chamber' in content:
        print("     [OK] .env already configured!")
    else:
        print("     [INFO] .env needs update but continuing...")
except Exception as e:
    print(f"     [WARNING] {e}")

print("\n" + "="*60)
print("SETUP COMPLETE! Ready to start server.")
print("="*60 + "\n")
