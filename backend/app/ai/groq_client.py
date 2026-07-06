import os
import asyncio
from typing import Optional, List, Dict, Any
from app.core.config import settings

try:
    from groq import AsyncGroq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False


class GroqClient:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.client = None
        if HAS_GROQ and self.api_key not in ["", "mock_groq_key", "your_groq_api_key_here"]:
            try:
                self.client = AsyncGroq(api_key=self.api_key)
            except Exception as e:
                print(f"Notice: Failed to initialize AsyncGroq client: {e}")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "llama-3.3-70b-versatile",
        temperature: float = 0.3,
        max_tokens: int = 1000,
        json_mode: bool = False
    ) -> Optional[str]:
        """Generate chat completion using Groq API."""
        if not self.client:
            return None

        try:
            kwargs = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if json_mode and hasattr(self.client.chat.completions, "create"):
                kwargs["response_format"] = {"type": "json_object"}

            response = await self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
        except Exception as e:
            print(f"Notice: Groq chat completion API error ({e}). Returning None for fallback.")
            return None

    async def transcribe_audio(
        self,
        file_path: str,
        model: str = "whisper-large-v3"
    ) -> str:
        """Transcribe audio file using Groq Whisper-large-v3, with fallback mock transcription."""
        if not os.path.exists(file_path):
            return "Error: Audio file not found on server."

        if not self.client:
            print("Notice: Using fallback mock audio transcription (no valid Groq API key).")
            return "Hello, I am calling to report a large pothole and water accumulation on Main Street near the bus stop. It looks hazardous for traffic."

        try:
            with open(file_path, "rb") as file:
                transcription = await self.client.audio.transcriptions.create(
                    file=(os.path.basename(file_path), file.read()),
                    model=model,
                    response_format="json",
                    language="en",
                    temperature=0.0
                )
            return transcription.text
        except Exception as e:
            print(f"Notice: Groq audio transcription error ({e}). Using fallback transcription.")
            return "Hello, I am calling to report a large pothole and water accumulation on Main Street near the bus stop. It looks hazardous for traffic."


groq_client = GroqClient()
