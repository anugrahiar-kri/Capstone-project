#!/usr/bin/env python
"""
Quick Start Script for NetPulse Admin Dashboard
Run this script to initialize the application for first use
"""
import os
import sys
import subprocess

def main():
    print("=" * 60)
    print("NetPulse Admin Dashboard - Quick Start")
    print("=" * 60)
    print()
    
    # Step 1: Check Python version
    print("Step 1: Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    print()
    
    # Step 2: Install dependencies
    print("Step 2: Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                       check=True, capture_output=True)
        print("✅ Dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)
    print()
    
    # Step 3: Run migrations
    print("Step 3: Running database migrations...")
    try:
        subprocess.run([sys.executable, "manage.py", "migrate"], 
                       check=True, capture_output=True)
        print("✅ Core migrations applied")
        
        subprocess.run([sys.executable, "manage.py", "makemigrations", "devices"], 
                       check=True, capture_output=True)
        print("✅ Device migrations created")
        
        subprocess.run([sys.executable, "manage.py", "migrate", "devices"], 
                       check=True, capture_output=True)
        print("✅ Device migrations applied")
    except subprocess.CalledProcessError as e:
        print(f"❌ Migration failed: {e}")
        sys.exit(1)
    print()
    
    # Step 4: Seed data
    print("Step 4: Seeding database with sample data...")
    try:
        subprocess.run([sys.executable, "seed_data.py"], 
                       check=True)
        print("✅ Database seeded with sample data")
    except subprocess.CalledProcessError as e:
        print(f"❌ Seeding failed: {e}")
        sys.exit(1)
    print()
    
    # Success message
    print("=" * 60)
    print("✅ Setup Complete!")
    print("=" * 60)
    print()
    print("To start the development server, run:")
    print()
    print("  python manage.py runserver 8000")
    print()
    print("Then access the dashboard at:")
    print("  http://localhost:8000/")
    print()
    print("Create an admin account interactively with:")
    print("  python manage.py createsuperuser")
    print()
    print("Dashboard URLs:")
    print("  Overview: http://localhost:8000/")
    print("  Devices: http://localhost:8000/devices/")
    print("  Admin: http://localhost:8000/admin/")
    print()

if __name__ == "__main__":
    main()
