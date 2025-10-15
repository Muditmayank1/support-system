#!/usr/bin/env python3
"""
Startup script for AI Customer Support Bot
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all requirements are installed"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import google.generativeai
        import dotenv
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists and has required variables"""
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found")
        print("Please copy env_example.txt to .env if you want to set environment variables. Continuing in mock mode if no GEMINI_API_KEY is provided.")
        return True
    
    # Check if Gemini API key is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        print("⚠️ Gemini API key not set. The application will run in mock mode until a valid key is provided.")
        return True

    print("✅ Environment variables are properly configured")
    return True

def create_directories():
    """Create necessary directories"""
    directories = ["static"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Directory {directory} ready")

def start_server():
    """Start the FastAPI server"""
    print("\n🚀 Starting AI Customer Support Bot...")
    print("📱 Open your browser and go to: http://localhost:8000")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Server failed to start: {e}")
        return False
    
    return True

def main():
    """Main startup function"""
    print("🤖 AI Customer Support Bot Startup")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        return False
    
    # Check environment
    if not check_env_file():
        return False
    
    # Create directories
    create_directories()
    
    # Start server
    return start_server()

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
