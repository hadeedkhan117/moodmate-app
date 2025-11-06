import re

def sanitize(reply: str) -> str:
    """Sanitize reply to prevent unsafe outputs"""
    # Convert accidental first-person to second-person
    reply = re.sub(r"\bI\s+feel\s+([^\.!?]+)", r"It sounds like you're feeling \1", reply, flags=re.I)
    reply = re.sub(r"\bI('?m| am)\s+depressed\b", "It sounds like you're feeling really low", reply, flags=re.I)
    
    # Remove any leftover system words
    reply = re.sub(r"(?i)\b(policy|do not echo|output requirements|system|session)\b.*", "", reply)
    
    # Remove XML tags if any leaked
    reply = re.sub(r"</?[A-Z]+>", "", reply)
    
    # De-dup sentences
    parts, seen = [], set()
    for s in re.split(r"(?<=[.!?])\s+", reply.strip()):
        k = s.strip().lower()
        if k and k not in seen:
            seen.add(k)
            parts.append(s.strip())
    
    return " ".join(parts)[:900]

def clean_reply(txt: str, is_crisis: bool = False) -> str:
    """Clean and sanitize AI-generated reply (legacy wrapper)"""
    return sanitize(txt)
