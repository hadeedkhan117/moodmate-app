import re

SESSION_ORDER = ["VALIDATE", "BREATHING", "GROUNDING", "UNPACK", "TINY_ACTION", "RECAP"]

class Session:
    def __init__(self, mode="normal"):
        self.mode = mode  # "normal" or "crisis"
        self.i = 0
    
    @property
    def stage(self):
        return "CRISIS" if self.mode == "crisis" else SESSION_ORDER[self.i]
    
    def advance(self, user_reply, improved=False, resist=False):
        """Advance to next stage based on user response"""
        if self.mode == "crisis":
            return  # Crisis mode stays in CRISIS stage
        
        if resist:
            return  # Don't advance if user resists
        
        if improved and self.stage in {"BREATHING", "GROUNDING"}:
            # Skip ahead if user reports improvement
            self.i = max(self.i, SESSION_ORDER.index("UNPACK"))
        else:
            # Normal progression
            self.i = min(self.i + 1, len(SESSION_ORDER) - 1)

def detect_improvement(user_text):
    """Detect if user reports feeling better"""
    patterns = [
        r"\b(better|calmer|helped|thanks|thank you|feel\s+(?:a\s+)?bit\s+better)\b",
        r"\b(less\s+(?:anxious|stressed|worried))\b"
    ]
    return any(re.search(p, user_text, re.I) for p in patterns)

def detect_resistance(user_text):
    """Detect if user resists suggestions"""
    patterns = [
        r"\b(don'?t\s+want|not\s+interested|no\s+thanks|skip|pass)\b",
        r"\b(won'?t\s+help|doesn'?t\s+work)\b"
    ]
    return any(re.search(p, user_text, re.I) for p in patterns)

# Session storage (in-memory for now)
sessions = {}

def get_or_create_session(user_id, mode="normal"):
    """Get existing session or create new one"""
    if user_id not in sessions:
        sessions[user_id] = Session(mode)
    return sessions[user_id]

def update_session(user_id, user_reply):
    """Update session based on user reply"""
    if user_id in sessions:
        session = sessions[user_id]
        improved = detect_improvement(user_reply)
        resist = detect_resistance(user_reply)
        session.advance(user_reply, improved, resist)
