#!/usr/bin/env python3
"""Test if hotkey daemon can start properly"""

import sys

try:
    from pynput import keyboard
    print("✓ pynput installed")
except:
    print("✗ pynput not installed")
    sys.exit(1)

try:
    import speech_recognition as sr
    print("✓ speech_recognition installed")
except:
    print("✗ speech_recognition not installed")
    sys.exit(1)

try:
    import pyaudio
    print("✓ pyaudio installed")

    # Test microphone
    audio = pyaudio.PyAudio()
    devices = audio.get_device_count()
    print(f"✓ Found {devices} audio devices")

    # Find input device
    has_input = False
    for i in range(devices):
        info = audio.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:
            has_input = True
            print(f"  - Input device: {info['name']}")

    if not has_input:
        print("⚠️  No microphone detected!")

    audio.terminate()
except Exception as e:
    print(f"✗ pyaudio error: {e}")
    sys.exit(1)

try:
    import requests
    response = requests.get("http://localhost:8080/health", timeout=2)
    if response.status_code == 200:
        print("✓ API is running")
    else:
        print("✗ API returned error")
except:
    print("✗ API not accessible")
    sys.exit(1)

print("\n✅ All requirements met!")
print("🎤 Hotkey daemon is ready to run")
print("\n⚠️  NOTE: You need a microphone to actually use voice input")
print("         The web interface works without a local mic (uses browser)")
