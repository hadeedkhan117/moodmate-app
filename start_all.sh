#!/bin/bash

echo "🚀 Starting MoodMate AI Application"
echo "=================================="

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

# Kill existing processes
echo "🧹 Cleaning up existing processes..."
lsof -ti:8005 | xargs kill -9 2>/dev/null || true
lsof -ti:3000 | xargs kill -9 2>/dev/null || true

# Start API server in background
echo "🤖 Starting AI API Server..."
python3 api_server.py &
API_PID=$!

# Wait for API to start
sleep 5

# Start frontend server
echo "🌐 Starting Frontend Server..."
echo "Frontend: http://localhost:3000/html/chat.html"
echo "API: http://localhost:8005/docs"
echo ""
echo "Press Ctrl+C to stop both servers"
echo "=================================="

cd public
python3 -m http.server 3000