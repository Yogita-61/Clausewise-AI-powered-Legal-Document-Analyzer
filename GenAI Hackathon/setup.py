#!/usr/bin/env python3
"""
Setup script for Legal Document Analysis System
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = [
        "uploads",
        "logs",
        "exports"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def setup_environment():
    """Setup environment file"""
    print("⚙️ Setting up environment...")
    
    env_file = Path(".env")
    env_example = Path("env_example.txt")
    
    if not env_file.exists() and env_example.exists():
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("📝 Please edit .env file with your configuration")
    elif env_file.exists():
        print("✅ .env file already exists")
    else:
        print("⚠️ No environment template found")

def download_nltk_data():
    """Download required NLTK data"""
    print("📚 Downloading NLTK data...")
    
    try:
        import nltk
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        print("✅ NLTK data downloaded")
    except Exception as e:
        print(f"⚠️ Warning: Could not download NLTK data: {e}")

def test_installation():
    """Test the installation"""
    print("🧪 Testing installation...")
    
    try:
        # Test imports
        from backend.document_parser import DocumentParser
        from backend.ai_processor import AIProcessor
        from backend.data_processor import DataProcessor
        from frontend.components import StreamlitComponents
        
        print("✅ All modules imported successfully")
        
        # Test document parser
        parser = DocumentParser()
        print("✅ Document parser initialized")
        
        # Test AI processor
        ai_processor = AIProcessor()
        print("✅ AI processor initialized")
        
        # Test data processor
        data_processor = DataProcessor()
        print("✅ Data processor initialized")
        
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        sys.exit(1)

def main():
    """Main setup function"""
    print("🚀 Setting up Legal Document Analysis System")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Create directories
    create_directories()
    
    # Setup environment
    setup_environment()
    
    # Download NLTK data
    download_nltk_data()
    
    # Test installation
    test_installation()
    
    print("=" * 50)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit .env file with your IBM API credentials (optional)")
    print("2. Run: streamlit run app.py")
    print("3. Open your browser to the URL shown")
    print("\n📖 For more information, see README.md")

if __name__ == "__main__":
    main() 