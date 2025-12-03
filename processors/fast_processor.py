#!/usr/bin/env python3
"""
Fast LLM processor using Ollama for quick text cleanup and formatting.
Optimized for low latency (<200ms target).
"""

import requests
import json
import time
from typing import Optional

class FastProcessor:
    """Fast text processing using local Ollama model."""

    def __init__(self, model: str = "qwen2.5:1.5b", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"

    def process(self, text: str, context: dict = None) -> tuple[str, float]:
        """
        Process text with fast local LLM.

        Args:
            text: The transcribed text to process
            context: Optional context dict with keys: app, mode, language

        Returns:
            Tuple of (processed_text, latency_ms)
        """
        start_time = time.time()

        # Build prompt based on context
        prompt = self._build_prompt(text, context or {})

        try:
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "top_p": 0.9,
                        "num_predict": 512,
                    }
                },
                timeout=5.0  # 5 second timeout for fast processing
            )
            response.raise_for_status()

            result = response.json()
            processed_text = result.get("response", text).strip()

            latency_ms = (time.time() - start_time) * 1000
            return processed_text, latency_ms

        except Exception as e:
            print(f"Fast processor error: {e}")
            # Fallback: return original text
            latency_ms = (time.time() - start_time) * 1000
            return text, latency_ms

    def _build_prompt(self, text: str, context: dict) -> str:
        """Build prompt based on context."""
        app = context.get("app", "general")
        mode = context.get("mode", "standard")

        # Base system message
        base_prompt = "Clean up this voice-to-text transcription. Fix grammar, punctuation, and capitalization. Keep the meaning exact. Return only the cleaned text."

        # Context-specific adjustments
        if app == "terminal" or mode == "code":
            base_prompt = "This is a voice command or code snippet. Fix only obvious errors. Preserve technical terms and syntax. Remove filler words."
        elif app == "email" or mode == "formal":
            base_prompt = "Clean up this text for professional communication. Fix grammar, add proper punctuation, and ensure formal tone."
        elif mode == "casual":
            base_prompt = "Clean up this casual text. Fix basic grammar and punctuation but keep the casual tone."

        return f"{base_prompt}\n\nText: {text}\n\nCleaned text:"

    def is_available(self) -> bool:
        """Check if Ollama service is available."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2.0)
            return response.status_code == 200
        except:
            return False

if __name__ == "__main__":
    # Test the processor
    processor = FastProcessor()

    if processor.is_available():
        test_text = "um so yeah i think we should uh definitely fix this bug asap"
        processed, latency = processor.process(test_text)
        print(f"Original: {test_text}")
        print(f"Processed: {processed}")
        print(f"Latency: {latency:.1f}ms")
    else:
        print("Ollama service not available")
