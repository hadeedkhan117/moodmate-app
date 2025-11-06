#!/bin/bash

echo "🚀 Starting MoodMate AI Project"
echo "================================"

# Check if models exist
if [ ! -d "mental_health_model" ]; then
    echo "❌ Error: mental_health_model directory not found!"
    echo "Please ensure your trained models are in the mental_health_model/ directory"
    exit 1
fi

echo "📦 Installing dependencies..."
python3 -m pip install -r requirements.txt

echo ""
echo "🤖 Starting AI Server..."
echo "Server will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "🌐 To use the chat interface:"
echo "1. Open public/html/chat.html in your browser"
echo "2. Or serve with: python3 -m http.server 3000"
echo ""
echo "Press Ctrl+C to stop the server"
echo "================================"

python3 start_server.py