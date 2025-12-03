#!/usr/bin/env python3
"""
Quality LLM processor using Claude API for superior text formatting and cleanup.
Used for long-form content or when quality matters more than speed.
"""

import os
import time
from typing import Optional
from anthropic import Anthropic

class QualityProcessor:
    """High-quality text processing using Claude API."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set in environment")

        self.client = Anthropic(api_key=self.api_key)
        self.model = "claude-sonnet-4-5-20250929"

    def process(self, text: str, context: dict = None) -> tuple[str, float]:
        """
        Process text with Claude for highest quality.

        Args:
            text: The transcribed text to process
            context: Optional context dict with keys: app, mode, language

        Returns:
            Tuple of (processed_text, latency_ms)
        """
        start_time = time.time()

        # Build system prompt based on context
        system_prompt = self._build_system_prompt(context or {})
        user_prompt = self._build_user_prompt(text, context or {})

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                temperature=0.3,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )

            processed_text = message.content[0].text.strip()
            latency_ms = (time.time() - start_time) * 1000

            return processed_text, latency_ms

        except Exception as e:
            print(f"Quality processor error: {e}")
            # Fallback: return original text
            latency_ms = (time.time() - start_time) * 1000
            return text, latency_ms

    def _build_system_prompt(self, context: dict) -> str:
        """Build system prompt based on context."""
        app = context.get("app", "general")
        mode = context.get("mode", "standard")

        if app == "terminal" or mode == "code":
            return """You are a technical writing assistant. Clean up voice-to-text transcriptions of code or terminal commands.
Preserve technical accuracy, syntax, and terminology. Remove filler words and fix obvious speech-to-text errors."""

        elif app == "email" or mode == "formal":
            return """You are a professional writing assistant. Transform voice-to-text transcriptions into polished professional communication.
Fix grammar, improve clarity, ensure formal tone, and structure content appropriately."""

        elif mode == "creative":
            return """You are a creative writing assistant. Enhance voice-to-text transcriptions while preserving the author's voice and style.
Fix errors, improve flow, but maintain creativity and personality."""

        else:
            return """You are a writing assistant. Clean up voice-to-text transcriptions.
Fix grammar, punctuation, capitalization, and clarity. Preserve the original meaning and tone."""

    def _build_user_prompt(self, text: str, context: dict) -> str:
        """Build user prompt with the text to process."""
        return f"""Clean up this voice-to-text transcription:

{text}

Return only the cleaned text, with no explanations or additions."""

    def is_available(self) -> bool:
        """Check if API key is configured."""
        return bool(self.api_key)

if __name__ == "__main__":
    # Test the processor
    if os.getenv("ANTHROPIC_API_KEY"):
        processor = QualityProcessor()
        test_text = "um so i was thinking uh we could maybe like implement this new feature where users can um you know create custom profiles and stuff"
        processed, latency = processor.process(test_text)
        print(f"Original: {test_text}")
        print(f"Processed: {processed}")
        print(f"Latency: {latency:.1f}ms")
    else:
        print("ANTHROPIC_API_KEY not set")
