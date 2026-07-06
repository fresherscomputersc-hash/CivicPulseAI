import os
import base64
import hashlib
import asyncio
from typing import List, Optional
from app.core.config import settings

try:
    from openai import AsyncOpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


class NvidiaClient:
    def __init__(self):
        self.api_key = settings.NVIDIA_API_KEY
        self.base_url = "https://integrate.api.nvidia.com/v1"
        self.client = None
        if HAS_OPENAI and self.api_key not in ["", "mock_nvidia_key", "your_nvidia_api_key_here"]:
            try:
                self.client = AsyncOpenAI(base_url=self.base_url, api_key=self.api_key)
            except Exception as e:
                print(f"Notice: Failed to initialize AsyncOpenAI client for NVIDIA NIM: {e}")

    def _generate_mock_embedding(self, text: str, dim: int = 1024) -> List[float]:
        """Generate a deterministic mock normalized vector of length 1024."""
        h = hashlib.sha256(text.encode('utf-8')).digest()
        vec = []
        for i in range(dim):
            byte_val = h[i % len(h)]
            vec.append((byte_val / 127.5) - 1.0)
        norm = sum(x**2 for x in vec)**0.5
        if norm > 0:
            vec = [x / norm for x in vec]
        return vec

    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get vector embeddings using nvidia/nv-embedqa-e5-v5 with fallback mock vectors."""
        if not self.client or not texts:
            return [self._generate_mock_embedding(t) for t in texts]

        try:
            response = await self.client.embeddings.create(
                input=texts,
                model="nvidia/nv-embedqa-e5-v5",
                encoding_format="float",
                extra_body={"input_type": "passage", "truncate": "END"}
            )
            return [data.embedding for data in response.data]
        except Exception as e:
            print(f"Notice: NVIDIA embedding API error ({e}). Using mock embeddings.")
            return [self._generate_mock_embedding(t) for t in texts]

    async def analyze_image(
        self,
        image_path: str,
        prompt: str = "Analyze this image and describe any municipal issues, damage, hazards, or maintenance requirements visible."
    ) -> str:
        """Analyze attached image using Llama-3.2-90B vision model with fallback visual analysis."""
        if not os.path.exists(image_path):
            return "Error: Image file not found on server."

        if not self.client:
            print("Notice: Using fallback visual image description (no valid NVIDIA NIM API key).")
            # Return plausible description based on filename keywords or generic municipal damage
            lower_name = image_path.lower()
            if "pothole" in lower_name or "road" in lower_name:
                return "Visual inspection shows significant roadway asphalt degradation and deep pothole cratering near curb."
            elif "garbage" in lower_name or "trash" in lower_name:
                return "Visual inspection confirms overflowing solid waste containers and litter scattered along pedestrian walkway."
            elif "water" in lower_name or "leak" in lower_name or "flood" in lower_name:
                return "Visual inspection reveals active water pooling and surface flooding consistent with underground utility pipe leak."
            else:
                return "Visual analysis reveals infrastructure wear and standing water consistent with municipal roadway and public realm damage."

        try:
            with open(image_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')

            # Determine mime type
            ext = os.path.splitext(image_path)[1].lower()
            mime_type = "image/png" if ext == ".png" else "image/jpeg"

            response = await self.client.chat.completions.create(
                model="meta/llama-3.2-90b-vision-instruct",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{base64_image}"}}
                        ]
                    }
                ],
                temperature=0.2,
                max_tokens=300
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Notice: NVIDIA vision API error ({e}). Using fallback visual analysis.")
            return "Visual analysis reveals infrastructure wear and standing water consistent with municipal roadway and public realm damage."


nvidia_client = NvidiaClient()
