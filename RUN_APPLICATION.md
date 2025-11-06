# 🚀 MoodMate AI Chatbot - Complete Setup Guide

## 📋 Prerequisites
- Python 3.9+
- Your trained models in `mental_health_model/` directory

## 🔧 Installation Steps

### 1. Install Dependencies
```bash
cd /Users/appleenterprises/Documents/moodmate
pip3 install -r requirements.txt
```

### 2. Start API Server
```bash
python3 api_server.py
```
**Server will run on:** `http://localhost:8005`

### 3. Start Frontend Server (New Terminal)
```bash
cd public
python3 -m http.server 3000
```
**Frontend will run on:** `http://localhost:3000`

## 🌐 Access Your Application

### Chat Interface:
```
http://localhost:3000/html/chat.html
```

### API Documentation:
```
http://localhost:8005/docs
```

### Health Check:
```
http://localhost:8005/api/health
```

## 🧪 Test Your Chatbot

Try these messages:
- "Hello" → Normal greeting
- "I feel sad" → Depression support
- "I'm anxious" → Anxiety help
- "I want to kill myself" → Crisis intervention
- "I'm stressed" → Stress management

## 🔄 How It Works

1. **User Input** → Frontend captures message
2. **API Call** → Sends to `http://localhost:8005/api/chat`
3. **DistilBERT** → Classifies mental health state
4. **Response** → Returns appropriate support message
5. **Display** → Shows response in chat interface

## 🛠 Troubleshooting

**Port Already in Use:**
```bash
lsof -ti:8005 | xargs kill -9
lsof -ti:3000 | xargs kill -9
```

**Models Not Loading:**
- Check `mental_health_model/` directory exists
- Verify model files are present

**API Connection Error:**
- Ensure API server is running on port 8005
- Check frontend is using correct API URL

## 📁 Project Structure
```
moodmate/
├── api_server.py          # AI API server
├── requirements.txt       # Dependencies
├── mental_health_model/   # Your trained models
└── public/
    ├── html/chat.html     # Chat interface
    └── js/chat.js         # Frontend logic
```

## ✅ Success Indicators
- API server shows "✅ Models loaded successfully!"
- Frontend loads without errors
- Chat responds to messages
- Classifications appear in API responses