from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification, T5ForConditionalGeneration, T5Tokenizer, StoppingCriteria, StoppingCriteriaList
import torch
import json
import uuid

from classifier_router import classify_with_distilbert
from session_manager import get_or_create_session, update_session, SESSION_ORDER
from prompt_templates import (
    build_flow_snippet, build_crisis_snippet,
    format_support_prompt, format_crisis_prompt,
    extract_reply
)
from safety_filter import sanitize

app = FastAPI(title="MoodMate AI API v2", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
classifier_model = None
classifier_tokenizer = None
generator_model = None
generator_tokenizer = None
flow_data = None

# Stopping criteria for </REPLY> tag
class StopOnTag(StoppingCriteria):
    def __init__(self, tokenizer, tag="</REPLY>"):
        self.ids = tokenizer.encode(tag, add_special_tokens=False)
        self.buf = []
    def __call__(self, input_ids: torch.LongTensor, scores: torch.FloatTensor, **kwargs):
        seq = input_ids[0].tolist()
        return len(seq) >= len(self.ids) and seq[-len(self.ids):] == self.ids

# Deterministic decoding
GEN_KWARGS = {
    "do_sample": False,
    "num_beams": 4,
    "max_new_tokens": 160,
    "repetition_penalty": 1.2,
    "no_repeat_ngram_size": 3
}

# Banned phrases
BANNED_PHRASES = [
    "I feel", "I'm depressed", "I am depressed",
    "I will contact", "as a therapist", "I am a therapist",
    "diagnose", "prescribe"
]

def make_bad_word_ids(tokenizer, phrases):
    ids = []
    for p in phrases:
        toks = tokenizer.encode(p, add_special_tokens=False)
        if len(toks) > 0:
            ids.append(toks)
    return ids

BAD_WORD_IDS = None
STOPPER = None

class ChatRequest(BaseModel):
    message: str
    user_id: str = None

class ChatResponse(BaseModel):
    reply: str
    classification: str = None
    confidence: float = None
    stage: str = None
    user_id: str = None

@app.on_event("startup")
async def load_models():
    global classifier_model, classifier_tokenizer, generator_model, generator_tokenizer, flow_data, BAD_WORD_IDS, STOPPER
    
    try:
        classifier_tokenizer = AutoTokenizer.from_pretrained("./mental_health_model/classifier_tokenizer")
        classifier_model = AutoModelForSequenceClassification.from_pretrained("./mental_health_model/classifier_model")
        
        generator_tokenizer = T5Tokenizer.from_pretrained("./mental_health_model/generator_tokenizer")
        generator_model = T5ForConditionalGeneration.from_pretrained("./mental_health_model/generator_model")
        
        BAD_WORD_IDS = make_bad_word_ids(generator_tokenizer, BANNED_PHRASES)
        STOPPER = StoppingCriteriaList([StopOnTag(generator_tokenizer, "</REPLY>")])
        
        with open("flow_guide.json", "r") as f:
            flow_data = json.load(f)
        
        print("✅ Models and flow guide loaded successfully!")
        
    except Exception as e:
        print(f"❌ Error loading: {e}")

def generate_with_t5(prompt, user_text, is_crisis=False):
    """Generate response using T5 with safe parameters"""
    try:
        inputs = generator_tokenizer(
            prompt,
            return_tensors="pt",
            max_length=768,
            truncation=True
        )
        
        with torch.no_grad():
            outputs = generator_model.generate(
                **inputs,
                bad_words_ids=BAD_WORD_IDS,
                stopping_criteria=STOPPER,
                **GEN_KWARGS,
                pad_token_id=generator_tokenizer.pad_token_id,
                eos_token_id=generator_tokenizer.eos_token_id
            )
        
        text = generator_tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract reply between tags
        response = extract_reply(text)
        
        # Sanitize
        response = sanitize(response)
        
        return response if len(response) > 15 else None
        
    except Exception as e:
        print(f"T5 generation error: {e}")
        return None

def get_fallback_response(category, stage):
    """Get fallback response from flow guide"""
    fallbacks = {
        "Depression": "It sounds really heavy right now. What part feels hardest at the moment? We could try two slow breaths together—inhale for 4, exhale for 6. Would that help?",
        "Anxiety": "It sounds like there's a lot weighing on you. What's making you feel most anxious right now? Would it help to name three things you can see around you?",
        "Stress": "It sounds like you're under a lot of pressure. What's feeling most overwhelming? Would it help to take a short break and focus on your breathing?",
        "Suicidal": "I'm really worried about you. Your safety matters. If you're in immediate danger, please call emergency services. Can you tell me what's happening right now?",
        "Normal": "I'm here to listen. What's on your mind today?",
        "Bipolar": "It sounds like things feel intense right now. What's been happening? Would it help to talk through it?",
        "Personality disorder": "I hear you. What's been most difficult lately? I'm here to listen."
    }
    return fallbacks.get(category, "I'm here to support you. What's on your mind?")

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        user_id = request.user_id or str(uuid.uuid4())
        
        # Step 1: Classify with DistilBERT + lexicon rules
        clf_json = classify_with_distilbert(
            request.message,
            classifier_model,
            classifier_tokenizer
        )
        
        # Step 2: Determine mode
        mode = "crisis" if (clf_json["primary"] == "Suicidal" or clf_json["risk_level"] == "high") else "normal"
        is_crisis = (mode == "crisis")
        
        # Step 3: Get or create session
        session = get_or_create_session(user_id, mode)
        
        # Step 4: Build prompt
        category = clf_json["primary"]
        stage = session.stage
        emotions = clf_json.get("emotions", [])
        
        if is_crisis:
            crisis_snippet = build_crisis_snippet(flow_data)
            prompt = format_crisis_prompt(
                request.message,
                emotions,
                clf_json["risk_level"],
                crisis_snippet
            )
        else:
            flow_snippet = build_flow_snippet(flow_data, category, stage)
            prev_stage = SESSION_ORDER[max(0, session.i - 1)] if session.i > 0 else "START"
            prompt = format_support_prompt(
                request.message,
                stage,
                prev_stage,
                category,
                emotions,
                clf_json["risk_level"],
                flow_snippet
            )
        
        # Step 5: Generate response
        response = generate_with_t5(prompt, request.message, is_crisis=is_crisis)
        
        # Fallback if T5 fails
        if not response:
            response = get_fallback_response(category, stage)
        
        # Step 6: Update session
        update_session(user_id, request.message)
        
        return ChatResponse(
            reply=response,
            classification=clf_json["primary"],
            confidence=round(clf_json.get("confidence", 0.5), 3),
            stage=stage,
            user_id=user_id
        )
        
    except Exception as e:
        print(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "models_loaded": all([
            classifier_model is not None,
            classifier_tokenizer is not None,
            generator_model is not None,
            generator_tokenizer is not None,
            flow_data is not None
        ])
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
