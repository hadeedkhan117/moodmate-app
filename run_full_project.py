#!/usr/bin/env python3
import subprocess
import sys
import time
import threading
import os

def start_api_server():
    """Start the AI API server"""
    print("🤖 Starting AI API Server on port 8001...")
    subprocess.run([sys.executable, "api_server.py"])

def start_frontend_server():
    """Start the frontend server"""
    print("🌐 Starting Frontend Server on port 3000...")
    time.sleep(3)  # Wait for API server to start
    subprocess.run([sys.executable, "start_frontend.py"])

def main():
    print("🚀 Starting Complete MoodMate Project")
    print("=" * 50)
    
    # Check models exist
    if not os.path.exists("mental_health_model"):
        print("❌ Error: mental_health_model directory not found!")
        sys.exit(1)
    
    print("📦 Installing dependencies...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    print("\n🎯 Starting both servers...")
    print("API Server: http://localhost:8001")
    print("Frontend: http://localhost:3000/html/chat.html")
    print("\nPress Ctrl+C to stop both servers")
    print("=" * 50)
    
    # Start API server in background thread
    api_thread = threading.Thread(target=start_api_server, daemon=True)
    api_thread.start()
    
    # Start frontend server (this will block)
    try:
        start_frontend_server()
    except KeyboardInterrupt:
        print("\n👋 Shutting down servers...")

if __name__ == "__main__":
    main()