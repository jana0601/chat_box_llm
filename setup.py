#!/usr/bin/env python3
"""
Setup script for Chat Bot with Llama integration
This script helps configure the chatbot with Llama model support
"""

import os
import sys

def create_env_file():
    """Create .env file with default configuration"""
    env_content = """# Environment variables for Chat Bot
# Copy this file to .env and fill in your values

# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-in-production

# Database Configuration
DATABASE_URL=sqlite:///chat.db

# Llama Model Configuration
# Option 1: Use Replicate API (cloud-based, recommended)
# Get your API token from: https://replicate.com/account/api-tokens
REPLICATE_API_TOKEN=

# Option 2: Use local model (requires significant resources)
USE_LOCAL_MODEL=false
LOCAL_MODEL_NAME=microsoft/DialoGPT-medium

# File Upload Configuration
MAX_FILE_SIZE=16777216  # 16MB in bytes
UPLOAD_FOLDER=static/uploads

# Chat Configuration
MAX_MESSAGE_LENGTH=1000
TYPING_DELAY_MIN=1.0
TYPING_DELAY_MAX=3.0
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("Created .env file with default configuration")
        print("Please edit .env file and add your Replicate API token if you want to use Llama model")
    else:
        print(".env file already exists, skipping creation")

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        'flask', 'flask_sqlalchemy', 'flask_login', 'flask_cors',
        'werkzeug', 'transformers', 'torch', 'replicate', 'dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"Missing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("All required packages are installed")
        return True

def setup_directories():
    """Create necessary directories"""
    directories = ['static/uploads', 'instance', 'templates', 'static/css', 'static/js']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("Created necessary directories")

def main():
    """Main setup function"""
    print("Setting up Chat Bot with Llama integration...")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Create directories
    setup_directories()
    
    # Create .env file
    create_env_file()
    
    print("\n" + "=" * 50)
    print("Setup complete!")
    print("\nNext steps:")
    print("1. Edit .env file and add your Replicate API token (optional)")
    print("2. Run: python app.py")
    print("3. Open http://localhost:5000 in your browser")
    print("\nTips:")
    print("- Without API token, the bot will use fallback responses")
    print("- Get Replicate API token from: https://replicate.com/account/api-tokens")
    print("- For local Llama model, ensure you have sufficient GPU memory")

if __name__ == "__main__":
    main()
