from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification, T5ForConditionalGeneration, T5Tokenizer
import torch

app = FastAPI(title="MoodMate AI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

classifier_model = None
classifier_tokenizer = None
generator_model = None
generator_tokenizer = None

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str
    classification: str = None
    confidence: float = None

@app.on_event("startup")
async def load_models():
    global classifier_model, classifier_tokenizer, generator_model, generator_tokenizer
    
    try:
        classifier_tokenizer = AutoTokenizer.from_pretrained("./mental_health_model/classifier_tokenizer")
        classifier_model = AutoModelForSequenceClassification.from_pretrained("./mental_health_model/classifier_model")
        
        generator_tokenizer = T5Tokenizer.from_pretrained("./mental_health_model/generator_tokenizer")
        generator_model = T5ForConditionalGeneration.from_pretrained("./mental_health_model/generator_model")
        
        print("✅ Models loaded successfully!")
        
    except Exception as e:
        print(f"❌ Error loading models: {e}")

def classify_mental_health(text):
    try:
        inputs = classifier_tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
        
        with torch.no_grad():
            outputs = classifier_model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            predicted_class_id = predictions.argmax().item()
            confidence = predictions.max().item()
        
        labels = {0: "Anxiety", 1: "Bipolar", 2: "Depression", 3: "Normal", 4: "Personality disorder", 5: "Stress", 6: "Suicidal"}
        
        return labels[predicted_class_id], confidence
        
    except Exception as e:
        print(f"Classification error: {e}")
        return "Normal", 0.5

def generate_contextual_response(user_message, classification, confidence):
    """Generate response using emergency responses - T5 model needs retraining"""
    # T5 model is repeating input, use curated responses for now
    return get_emergency_response(classification)

def get_emergency_response(classification):
    """Emergency responses if T5 fails"""
    emergency = {
        "Suicidal": "I'm very concerned about you. Please call 988 (Suicide & Crisis Lifeline) immediately. You're not alone. 🆘",
        "Depression": "I understand you're struggling. Depression is treatable. Please consider talking to a mental health professional. 💙",
        "Anxiety": "I can see you're feeling anxious. Try breathing slowly: in for 4, hold for 4, out for 4. You're safe. 🌸",
        "Stress": "Stress can be overwhelming. Let's take this one step at a time. What's weighing on you most? 💪",
        "Bipolar": "Managing bipolar can be challenging. Are you getting professional support? You don't have to do this alone. 🌈",
        "Normal": "I'm here to listen and support you. What's on your mind today? 😊"
    }
    return emergency.get(classification, "I'm here to support you. Please tell me more about how you're feeling. 💙")

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Step 1: Classify with DistilBERT
        classification, confidence = classify_mental_health(request.message)
        
        # Step 2: Generate contextual response with T5 using classification
        response = generate_contextual_response(request.message, classification, confidence)
        
        return ChatResponse(
            reply=response,
            classification=classification,
            confidence=round(confidence, 3)
        )
        
    except Exception as e:
        print(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "models_loaded": all([
            classifier_model is not None,
            classifier_tokenizer is not None,
            generator_model is not None,
            generator_tokenizer is not None
        ])
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8008)