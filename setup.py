#!/usr/bin/env python3
"""
Setup script for ATS (Applicant Tracking System)
This script sets up the virtual environment and installs dependencies
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return result
    except subprocess.CalledProcessError as e:
        print(f"✗ Error during {description}")
        print(f"Command: {command}")
        print(f"Error: {e.stderr}")
        return None

def main():
    print("🚀 Setting up ATS (Applicant Tracking System)")
    print("=" * 50)
    
    # Check if Python is available
    try:
        python_version = subprocess.run([sys.executable, "--version"], 
                                      capture_output=True, text=True, check=True)
        print(f"✓ Python found: {python_version.stdout.strip()}")
    except:
        print("✗ Python not found. Please install Python 3.7+")
        return False
    
    # Create virtual environment
    if not os.path.exists("venv"):
        if not run_command(f"{sys.executable} -m venv venv", "Creating virtual environment"):
            return False
    else:
        print("✓ Virtual environment already exists")
    
    # Determine activation script based on OS
    if os.name == 'nt':  # Windows
        activate_script = "venv\\Scripts\\activate"
        pip_command = "venv\\Scripts\\pip"
        python_command = "venv\\Scripts\\python"
    else:  # Unix/Linux/MacOS
        activate_script = "source venv/bin/activate"
        pip_command = "venv/bin/pip"
        python_command = "venv/bin/python"
    
    # Upgrade pip
    if not run_command(f"{pip_command} install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f"{pip_command} install -r requirements.txt", "Installing Python packages"):
        return False
    
    # Download NLTK data
    print("\n📚 Downloading NLTK data...")
    nltk_commands = [
        f"{python_command} -c \"import nltk; nltk.download('punkt')\"",
        f"{python_command} -c \"import nltk; nltk.download('stopwords')\""
    ]
    
    for cmd in nltk_commands:
        run_command(cmd, "Downloading NLTK data")
    
    # Create uploads directory
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("uploads/cvs", exist_ok=True)
    print("✓ Created upload directories")
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed successfully!")
    print("\nTo run the application:")
    if os.name == 'nt':  # Windows
        print("1. Activate virtual environment: venv\\Scripts\\activate")
    else:
        print("1. Activate virtual environment: source venv/bin/activate")
    print("2. Run the application: python app.py")
    print("3. Open your browser to: http://localhost:5000")
    print("\nFeatures:")
    print("• Upload job descriptions (PDF, DOC, DOCX, TXT)")
    print("• Upload multiple CVs for analysis")
    print("• AI-powered candidate ranking")
    print("• Detailed scoring and recommendations")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)