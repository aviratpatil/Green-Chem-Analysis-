"""
Setup script for IngredientSpy
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3.8, 0):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def install_dependencies():
    """Install Python dependencies"""
    return run_command("pip install -r requirements.txt", "Installing Python dependencies")

def setup_database():
    """Setup database tables"""
    try:
        from app.database import create_tables
        print("🔄 Creating database tables...")
        create_tables()
        print("✅ Database tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

def populate_database():
    """Populate database with sample data"""
    return run_command("python scripts/populate_database.py", "Populating database with sample data")

def check_tesseract():
    """Check if Tesseract OCR is installed"""
    try:
        result = subprocess.run("tesseract --version", shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Tesseract OCR is installed")
            return True
        else:
            print("❌ Tesseract OCR not found")
            print("Please install Tesseract OCR:")
            print("  Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
            print("  macOS: brew install tesseract")
            print("  Ubuntu: sudo apt-get install tesseract-ocr")
            return False
    except Exception as e:
        print(f"❌ Error checking Tesseract: {e}")
        return False

def create_env_file():
    """Create .env file from template"""
    env_file = Path(".env")
    env_example = Path("env.example")
    
    if not env_file.exists() and env_example.exists():
        print("🔄 Creating .env file from template...")
        with open(env_example, 'r') as f:
            content = f.read()
        with open(env_file, 'w') as f:
            f.write(content)
        print("✅ .env file created. Please update with your database and Redis credentials.")
        return True
    elif env_file.exists():
        print("✅ .env file already exists")
        return True
    else:
        print("❌ env.example file not found")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up IngredientSpy...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create .env file
    if not create_env_file():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed at dependency installation")
        sys.exit(1)
    
    # Check Tesseract
    if not check_tesseract():
        print("⚠️  Tesseract OCR not found. Image analysis will not work.")
        print("   You can continue setup and install Tesseract later.")
    
    # Setup database
    if not setup_database():
        print("❌ Setup failed at database creation")
        sys.exit(1)
    
    # Populate database
    if not populate_database():
        print("❌ Setup failed at database population")
        sys.exit(1)
    
    print("=" * 50)
    print("🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Update .env file with your database and Redis credentials")
    print("2. Start the backend: python start_backend.py")
    print("3. Start the frontend: python start_frontend.py")
    print("4. Open http://localhost:8501 in your browser")
    print("\nFor more information, see README.md")

if __name__ == "__main__":
    main()
