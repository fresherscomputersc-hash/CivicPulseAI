import json
from typing import Dict, Any, Optional
from app.ai.groq_client import groq_client
from app.ai.nvidia_client import nvidia_client
from app.ai.fallback import fallback_classify
from app.ai.prompts import CLASSIFICATION_SYSTEM_PROMPT, get_classification_prompt


async def classify_complaint(
    raw_text: Optional[str] = None,
    image_path: Optional[str] = None,
    audio_path: Optional[str] = None
) -> Dict[str, Any]:
    """Multimodal complaint classification pipeline combining Whisper audio, NIM Vision, Llama-3.3 triage, and deterministic keyword fallback."""
    text_narrative = raw_text or ""

    # Step 1: Process audio transcription if provided
    if audio_path:
        transcribed_text = await groq_client.transcribe_audio(audio_path)
        if transcribed_text and not transcribed_text.startswith("Error"):
            text_narrative = f"{text_narrative} [Audio Transcript: {transcribed_text}]".strip()

    if not text_narrative.strip() and not image_path:
        text_narrative = "General citizen inquiry or unclassified submission."

    # Step 2: Process image visual analysis if provided
    image_description = None
    if image_path:
        image_description = await nvidia_client.analyze_image(image_path)

    # Step 3: Attempt LLM classification via Groq
    user_prompt = get_classification_prompt(text_narrative, image_description)
    messages = [
        {"role": "system", "content": CLASSIFICATION_SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt}
    ]

    llm_response = await groq_client.chat_completion(
        messages=messages,
        temperature=0.2,
        max_tokens=500,
        json_mode=True
    )

    if llm_response:
        try:
            data = json.loads(llm_response)
            # Validate required keys exist
            required_keys = ["category", "subcategory", "urgency_score", "sentiment", "department", "summary", "is_emergency"]
            if all(k in data for k in required_keys):
                data["triage_source"] = "llama-3.3-70b"
                data["raw_text_used"] = text_narrative
                data["image_description_used"] = image_description
                return data
        except Exception as e:
            print(f"Notice: Failed to parse JSON from LLM triage ({e}). Using fallback.")

    # Step 4: Deterministic keyword fallback
    fallback_data = fallback_classify(text_narrative, image_description)
    fallback_data["raw_text_used"] = text_narrative
    fallback_data["image_description_used"] = image_description
    return fallback_data
