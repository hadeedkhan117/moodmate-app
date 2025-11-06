#!/bin/bash

echo "🚀 Starting MoodMate AI v2.0"
echo "=================================="

# Kill existing processes
echo "🧹 Cleaning up..."
pkill -f "python.*api_server" 2>/dev/null || true
lsof -ti:8005,3000 | xargs kill -9 2>/dev/null || true

# Start API server
echo "🤖 Starting AI API Server (port 8005)..."
python3 api_server_v2.py &
API_PID=$!

# Wait for API to load
echo "⏳ Loading models..."
sleep 8

# Start frontend
echo "🌐 Starting Frontend (port 3000)..."
cd public
python3 -m http.server 3000 &
FRONTEND_PID=$!

echo ""
echo "✅ MoodMate AI is running!"
echo "=================================="
echo "📱 Chat Interface: http://localhost:3000/html/chat.html"
echo "🔧 API Docs: http://localhost:8005/docs"
echo "❤️  Health Check: http://localhost:8005/api/health"
echo ""
echo "Press Ctrl+C to stop all servers"
echo "=================================="

# Wait for user interrupt
wait
