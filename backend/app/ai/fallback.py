from typing import Dict, Any, Optional


def fallback_classify(raw_text: str, image_description: Optional[str] = None) -> Dict[str, Any]:
    """Keyword-based deterministic fallback classifier for 100% triage reliability when LLMs are offline or time out."""
    combined_text = f"{raw_text} {image_description or ''}".lower()

    # Emergency keyword detection
    emergency_keywords = ["fire", "gas", "explosion", "flood", "live wire", "downed line", "collapse", "main rupture", "gushing", "emergency"]
    is_emergency = any(kw in combined_text for kw in emergency_keywords)

    # Category matching rules
    if any(kw in combined_text for kw in ["pothole", "crater", "road", "pavement", "asphalt", "bump", "street crack", "sinkhole"]):
        category = "Pothole"
        department = "Public Works"
        subcategory = "Road Surface Degradation"
        urgency = 8 if "sinkhole" in combined_text or is_emergency else 5
    elif any(kw in combined_text for kw in ["garbage", "trash", "dumping", "litter", "dumpster", "waste", "debris", "smell", "rats", "overflow"]):
        category = "Garbage"
        department = "Sanitation"
        subcategory = "Solid Waste / Litter Overflow"
        urgency = 4
    elif any(kw in combined_text for kw in ["water", "leak", "hydrant", "pipe", "main break", "pooling", "sewer", "drain", "flooding"]):
        category = "Water Leak"
        department = "Water Utility"
        subcategory = "Water Distribution / Drainage Issue"
        urgency = 10 if is_emergency or "main break" in combined_text else 6
    elif any(kw in combined_text for kw in ["light", "lamp", "dark", "flicker", "led", "pole", "street lamp", "illumination", "outage"]):
        category = "Streetlight"
        department = "Electrical"
        subcategory = "Streetlight / Electrical Outage"
        urgency = 5
    elif any(kw in combined_text for kw in ["noise", "loud", "music", "party", "construction", "alarm", "screaming", "decibel", "idling"]):
        category = "Noise"
        department = "Police"
        subcategory = "Noise Disturbance / Nuisance"
        urgency = 3
    elif any(kw in combined_text for kw in ["hazard", "wire", "branch", "tree", "guardrail", "sign", "dangerous", "broken glass", "trip", "obstruct"]):
        category = "Safety Hazard"
        department = "Police"
        subcategory = "Public Realm Safety Hazard"
        urgency = 9 if is_emergency or "wire" in combined_text else 6
    else:
        category = "Other"
        department = "Public Works"
        subcategory = "General Municipal Inquiry"
        urgency = 2

    if is_emergency:
        urgency = 10

    # Sentiment estimation
    if any(kw in combined_text for kw in ["terrible", "awful", "unacceptable", "furious", "danger", "disaster", "worst", "immediately"]):
        sentiment = "negative"
    elif any(kw in combined_text for kw in ["thank", "please", "appreciate", "kindly", "good"]):
        sentiment = "positive"
    else:
        sentiment = "neutral"

    # Generate summary
    clean_snippet = (raw_text[:60] + '...') if len(raw_text) > 60 else raw_text
    summary = f"Triage [{category} -> {department}]: {clean_snippet}"

    return {
        "category": category,
        "subcategory": subcategory,
        "urgency_score": urgency,
        "sentiment": sentiment,
        "department": department,
        "summary": summary,
        "is_emergency": is_emergency,
        "triage_source": "fallback_keyword"
    }
