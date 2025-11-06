#!/usr/bin/env python3
"""
MoodMate AI Server Startup Script
"""
import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("📦 Installing requirements...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def start_server():
    """Start the FastAPI server"""
    print("🚀 Starting MoodMate AI Server...")
    print("🌐 Server will be available at: http://localhost:8000")
    print("📋 API docs available at: http://localhost:8000/docs")
    print("💬 Frontend chat should connect automatically")
    print("\n" + "="*50)
    
    subprocess.run([
        sys.executable, "-m", "uvicorn", 
        "api_server:app", 
        "--host", "0.0.0.0", 
        "--port", "8000", 
        "--reload"
    ])

if __name__ == "__main__":
    try:
        # Check if we're in the right directory
        if not os.path.exists("mental_health_model"):
            print("❌ Error: mental_health_model directory not found!")
            print("Please run this script from the moodmate project root directory.")
            sys.exit(1)
        
        install_requirements()
        start_server()
        
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)