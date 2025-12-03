#!/usr/bin/env python3
"""
Smart routing logic to decide between fast (Ollama) and quality (Claude) processing.
Routes based on content length, app context, and user preferences.
"""

from enum import Enum
from typing import Optional
import re

class ProcessingMode(Enum):
    FAST = "fast"
    QUALITY = "quality"
    OFF = "off"

class SmartRouter:
    """Route text processing to fast or quality processor based on context."""

    def __init__(self):
        # Thresholds
        self.fast_max_length = 150  # chars - use fast for short text
        self.quality_min_length = 300  # chars - prefer quality for long text

        # Apps that should always use fast mode
        self.fast_apps = {"terminal", "kitty", "alacritty", "konsole", "gnome-terminal"}

        # Apps that benefit from quality mode
        self.quality_apps = {"thunderbird", "evolution", "geary", "libreoffice"}

    def route(self, text: str, context: dict = None) -> ProcessingMode:
        """
        Determine which processor to use.

        Args:
            text: The text to process
            context: Context dict with keys: app, mode, user_preference

        Returns:
            ProcessingMode enum
        """
        context = context or {}

        # Check explicit user preference first
        user_pref = context.get("user_preference")
        if user_pref:
            return ProcessingMode(user_pref)

        # Check if processing is disabled
        mode = context.get("mode", "standard")
        if mode == "off" or mode == "passthrough":
            return ProcessingMode.OFF

        app = context.get("app", "").lower()

        # Terminal/code apps always use fast
        if app in self.fast_apps or mode == "code":
            return ProcessingMode.FAST

        # Quality apps prefer quality mode
        if app in self.quality_apps or mode == "formal":
            return ProcessingMode.QUALITY

        # Short text: fast
        if len(text) <= self.fast_max_length:
            return ProcessingMode.FAST

        # Long text: quality
        if len(text) >= self.quality_min_length:
            return ProcessingMode.QUALITY

        # Medium length: detect content type
        return self._detect_content_type(text)

    def _detect_content_type(self, text: str) -> ProcessingMode:
        """
        Analyze text content to determine best processor.

        Returns:
            ProcessingMode based on content analysis
        """
        # Check for code indicators
        code_indicators = [
            r'def\s+\w+',  # Python functions
            r'function\s+\w+',  # JavaScript functions
            r'\w+\s*=\s*\{',  # Object assignments
            r'import\s+',  # Import statements
            r'#include\s+',  # C includes
            r'^\s*\$',  # Shell commands
            r'^\s*[a-z]+\s+-',  # CLI flags
        ]

        for pattern in code_indicators:
            if re.search(pattern, text, re.MULTILINE):
                return ProcessingMode.FAST

        # Check for formal writing indicators
        formal_indicators = [
            r'Dear\s+',
            r'Sincerely,',
            r'Best regards,',
            r'To whom it may concern',
        ]

        for pattern in formal_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                return ProcessingMode.QUALITY

        # Default to fast for medium-length general text
        return ProcessingMode.FAST

    def should_process(self, text: str) -> bool:
        """
        Determine if text should be processed at all.

        Some text (like single words or commands) shouldn't be processed.
        """
        # Don't process very short text
        if len(text.strip()) < 5:
            return False

        # Don't process single words
        if len(text.split()) == 1:
            return False

        return True

if __name__ == "__main__":
    router = SmartRouter()

    # Test cases
    tests = [
        ("fix bug", {}),
        ("um so i think we should fix this bug", {"app": "terminal"}),
        ("Dear Sir, I am writing to inform you about...", {}),
        ("This is a long piece of text that goes on and on about various topics and should probably use the quality processor because it's detailed and formal in nature and requires careful attention to grammar and style." * 3, {}),
    ]

    for text, context in tests:
        mode = router.route(text, context)
        should = router.should_process(text)
        print(f"Text: {text[:50]}...")
        print(f"  Route: {mode.value}, Process: {should}\n")
