# MoodMate AI API Integration

## 🚀 Quick Start

1. **Start the AI Server:**
   ```bash
   python3 start_server.py
   ```

2. **Open your chat interface:**
   - Open `public/html/chat.html` in your browser
   - Or serve it with a local server for better CORS handling

## 📋 What's Integrated

### AI Models
- **Mental Health Classifier**: DistilBERT model that classifies user messages into mental health categories
- **Response Generator**: T5 model that generates contextual, empathetic responses

### API Endpoints
- `POST /api/chat` - Send message, get AI response
- `GET /api/health` - Check if models are loaded

### Frontend Updates
- Real-time AI responses instead of fake chatbot
- Typing indicators while AI processes
- Fallback responses if API is down
- Error handling for network issues

## 🔧 Technical Details

### Classification Categories
- Anxiety
- Bipolar
- Depression  
- Normal
- Personality disorder
- Stress
- Suicidal

### Response Generation
The AI generates contextually appropriate responses based on the classified mental health state, providing:
- Crisis intervention for suicidal ideation
- Empathetic support for depression/anxiety
- Understanding responses for bipolar
- Friendly support for normal conversations

## 🌐 API Usage

```javascript
// Example API call
const response = await fetch('http://localhost:8000/api/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ message: "I'm feeling really anxious today" })
});

const data = await response.json();
console.log(data.reply); // AI-generated response
```

## 🛠 Troubleshooting

- **Models not loading**: Check that `mental_health_model/` directory exists
- **CORS errors**: Make sure API server is running on port 8000
- **Slow responses**: First model load takes time, subsequent responses are faster
- **Connection errors**: Frontend falls back to basic responses

## 📁 File Structure
```
moodmate/
├── api_server.py          # FastAPI server with AI models
├── start_server.py        # Easy startup script
├── requirements.txt       # Python dependencies
├── mental_health_model/   # Your trained models
└── public/js/chat.js      # Updated frontend with API calls
```