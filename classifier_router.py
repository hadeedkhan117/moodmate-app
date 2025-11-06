import re
import copy

LABELS = ["Anxiety", "Bipolar", "Depression", "Normal", "Personality disorder", "Stress", "Suicidal"]

RX_STRESS = re.compile(r"\b(stressed|under pressure|burn(?:ed)?\s*out|overwhelmed|deadline|exam|workload|tension)\b", re.I)
RX_DEPR = re.compile(r"\b(depressed|empty|hopeless|worthless|numb|can'?t enjoy|no energy|anhedonia)\b", re.I)
RX_SUIC = re.compile(r"\b(kill myself|suicide|end it|don'?t want to be here|no reason to live|self[- ]?harm)\b", re.I)

def overlay_rules(user_text, clf_json):
    """Apply lexicon rules to correct classification"""
    out = copy.deepcopy(clf_json)
    cats = set(out.get("categories", []))
    
    # Crisis detection - highest priority
    if RX_SUIC.search(user_text):
        cats.add("Suicidal")
        out["risk_level"] = "high"
        out["primary"] = "Suicidal"
    
    # Stress vs Depression disambiguation
    if RX_STRESS.search(user_text):
        cats.add("Stress")
    if RX_DEPR.search(user_text):
        cats.add("Depression")
    
    # Default to Normal if no categories
    if not cats:
        cats.add("Normal")
    
    out["categories"] = sorted(cats, key=lambda x: LABELS.index(x))
    
    # Choose primary by priority: Suicidal > Stress/Depression > Anxiety > others
    if out.get("primary") not in cats:
        for pref in ["Suicidal", "Stress", "Depression", "Anxiety", "Normal", "Bipolar", "Personality disorder"]:
            if pref in cats:
                out["primary"] = pref
                break
    
    return out

def classify_with_distilbert(user_text, classifier_model, classifier_tokenizer):
    """Use DistilBERT to classify, then apply rules"""
    import torch
    
    try:
        inputs = classifier_tokenizer(user_text, return_tensors="pt", truncation=True, padding=True, max_length=512)
        
        with torch.no_grad():
            outputs = classifier_model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            predicted_class_id = predictions.argmax().item()
            confidence = predictions.max().item()
        
        labels_map = {0: "Anxiety", 1: "Bipolar", 2: "Depression", 3: "Normal", 4: "Personality disorder", 5: "Stress", 6: "Suicidal"}
        primary = labels_map[predicted_class_id]
        
        # Build initial classification JSON
        clf_json = {
            "categories": [primary],
            "primary": primary,
            "risk_level": "high" if primary == "Suicidal" else ("medium" if primary in ["Depression", "Anxiety"] else "low"),
            "confidence": confidence
        }
        
        # Apply lexicon rules to correct misclassifications
        clf_json = overlay_rules(user_text, clf_json)
        
        return clf_json
        
    except Exception as e:
        print(f"Classification error: {e}")
        return {
            "categories": ["Normal"],
            "primary": "Normal",
            "risk_level": "low",
            "confidence": 0.5
        }
