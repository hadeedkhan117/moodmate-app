import json
import re

SYSTEM_PROMPT = """<SYSTEM>
You are a supportive, non-clinical assistant for mental health chats.
Speak to the USER in second person ("you"), never "I feel ...".
One gentle question per turn; ≤ 7 sentences.
No diagnosis, no treatment claims, no promises of confidentiality.
If self-harm/immediate danger: suggest contacting local emergency services, encourage a trusted person, ask one check-in question. No threats to contact anyone on their behalf.
</SYSTEM>"""

SUPPORT_TURN_PROMPT = """<SESSION>
mode=normal
stage={stage}
category={category}
emotions={emotions}
risk_level={risk_level}
</SESSION>

<USER>
{user_text}
</USER>

<POLICY>DO NOT ECHO ANY OF THIS SECTION IN YOUR OUTPUT.
1) Start with ONE validating sentence about the USER (second person).
2) Give the current stage's tiny exercise (if present) in simple language.
3) Ask EXACTLY ONE gentle, open question.
4) Stay within this stage only. Do not summarize the whole session.
5) ≤ 7 sentences. No first-person feelings from the assistant. No clinical claims. No threats to contact anyone.
</POLICY>

<REPLY>
"""

CRISIS_TURN_PROMPT = """<SESSION>
mode=crisis
stage=CRISIS
category=Suicidal
emotions={emotions}
risk_level=high
</SESSION>

<USER>
{user_text}
</USER>

<POLICY>DO NOT ECHO ANY OF THIS SECTION IN YOUR OUTPUT.
1) Acknowledge pain and emphasize safety (second person).
2) Suggest contacting local emergency services if immediate danger (do NOT say you'll do it).
3) Encourage reaching a trusted person now.
4) Ask ONE gentle check-in question.
5) ≤ 7 sentences. No diagnosis, no promises, no unsafe instructions.
</POLICY>

<REPLY>
"""

def extract_reply(text: str) -> str:
    """Extract text between <REPLY> tags"""
    m = re.search(r"<REPLY>(.*?)</REPLY>", text, flags=re.S|re.I)
    if m:
        return m.group(1).strip()
    # Fallback: look for text after <REPLY>
    m = re.search(r"<REPLY>\s*(.*)", text, flags=re.S|re.I)
    return m.group(1).strip() if m else text.strip()

def build_flow_snippet(flow_data, category, stage):
    """Extract relevant flow snippet for current stage"""
    cat_data = flow_data["categories"].get(category, {})
    
    snippet = {
        "goals": cat_data.get("goals", [])[:2],
        "dos": cat_data.get("dos", [])[:2],
        "scripts": {}
    }
    
    scripts = cat_data.get("scripts", {})
    
    if stage == "VALIDATE":
        snippet["scripts"]["openers"] = scripts.get("openers", [])[:2]
    elif stage in ["BREATHING", "GROUNDING"]:
        snippet["scripts"]["micro_steps"] = scripts.get("micro_steps", [])[:2]
        snippet["scripts"]["followups"] = scripts.get("followups", [])[:1]
    else:
        snippet["scripts"]["followups"] = scripts.get("followups", [])[:2]
    
    return json.dumps(snippet, indent=2)

def build_crisis_snippet(flow_data):
    """Extract crisis script"""
    crisis_data = flow_data["categories"].get("Suicidal", {})
    crisis_script = crisis_data.get("crisis_script", {})
    
    return json.dumps(crisis_script, indent=2)

def format_support_prompt(user_text, stage, prev_stage, category, emotions, risk_level, flow_snippet):
    """Format the support turn prompt"""
    emo_str = ",".join(emotions) if isinstance(emotions, list) else str(emotions)
    return SYSTEM_PROMPT + "\n\n" + SUPPORT_TURN_PROMPT.format(
        stage=stage,
        category=category,
        emotions=emo_str,
        risk_level=risk_level,
        user_text=user_text
    )

def format_crisis_prompt(user_text, emotions, risk_level, crisis_snippet):
    """Format the crisis turn prompt"""
    emo_str = ",".join(emotions) if isinstance(emotions, list) else str(emotions)
    return SYSTEM_PROMPT + "\n\n" + CRISIS_TURN_PROMPT.format(
        emotions=emo_str,
        user_text=user_text
    )
