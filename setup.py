#!/usr/bin/env python3
"""
Setup and initialization script for Sound Signal Analyzer project.

This script initializes the project by:
1. Creating necessary directories
2. Initializing the SQLite database
3. Verifying all dependencies are installed
4. Providing usage instructions

Usage:
    python setup.py
"""

import os
import sys
from pathlib import Path


def check_dependencies():
    """Check if all required packages are installed."""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'numpy',
        'scipy',
        'matplotlib',
        'soundfile',
        'streamlit',
        'tqdm',
        'colorama'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - NOT INSTALLED")
            missing_packages.append(package)
    
    if missing_packages:
        print("\n⚠️  Missing packages detected!")
        print("Install them with:")
        print(f"  pip install {' '.join(missing_packages)}")
        return False
    
    print("\n✓ All dependencies are installed!\n")
    return True


def initialize_database():
    """Initialize SQLite database."""
    print("💾 Initializing database...")
    
    try:
        from database import Database
        
        db = Database('audio.db')
        db.create_tables()
        db.close()
        
        print("✓ Database initialized successfully!\n")
        return True
    
    except Exception as e:
        print(f"✗ Error initializing database: {e}\n")
        return False


def create_directories():
    """Create necessary project directories."""
    print("📁 Creating project directories...")
    
    directories = ['samples', 'output', 'logs']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"  ✓ {directory}")
    
    print()


def print_usage_instructions():
    """Print usage instructions."""
    print("=" * 60)
    print("🎵 Sound Signal Analyzer - Setup Complete!".center(60))
    print("=" * 60)
    print()
    
    print("📖 QUICK START GUIDE:\n")
    
    print("1️⃣  Command-Line Interface (CLI):")
    print("   python cli.py input.wav")
    print("   python cli.py input.wav --enhance --output output.wav")
    print()
    
    print("2️⃣  Web Application (Streamlit):")
    print("   streamlit run app.py")
    print()
    
    print("3️⃣  Python Module:")
    print("   from dsp import enhance_audio")
    print("   from database import Database")
    print()
    
    print("📚 DOCUMENTATION:")
    print("   - See README.md for detailed documentation")
    print("   - See docstrings in each module for API reference")
    print()
    
    print("🔧 PROJECT STRUCTURE:")
    print("   dsp.py         - Digital Signal Processing module")
    print("   cli.py         - Command-line interface")
    print("   app.py         - Streamlit web application")
    print("   database.py    - SQLite database management")
    print("   requirements.txt - Python dependencies")
    print("   audio.db       - SQLite database")
    print()
    
    print("=" * 60)
    print()


def main():
    """Main setup function."""
    print("\n🚀 Setting up Sound Signal Analyzer...\n")
    
    # Create directories
    create_directories()
    
    # Check dependencies
    if not check_dependencies():
        print("Please install missing packages and run setup.py again.")
        sys.exit(1)
    
    # Initialize database
    if not initialize_database():
        print("Warning: Database initialization had issues.")
        print("You can try initializing manually later.")
    
    # Print usage instructions
    print_usage_instructions()


if __name__ == "__main__":
    main()
