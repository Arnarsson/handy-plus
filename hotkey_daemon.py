#!/usr/bin/env python3
"""
Hotkey daemon for handy-plus voice input.
Press and hold Ctrl to record, release to process and type cleaned text.
"""

import sys
import time
import subprocess
import requests
import tempfile
import wave
import platform
from pynput import keyboard
import speech_recognition as sr
import pyaudio

class VoiceInputDaemon:
    def __init__(self, api_url="http://localhost:8080"):
        self.api_url = api_url
        self.recognizer = sr.Recognizer()
        self.is_recording = False
        self.ctrl_pressed = False
        self.audio_frames = []
        self.audio = None
        self.stream = None
        print(f"🎤 Voice Input Daemon started")
        print(f"📍 API: {api_url}")
        print(f"⌨️  Press and hold Ctrl to record voice")
        print(f"🛑 Press Ctrl+C to quit")
        print(f"🔍 Listening for keyboard events...")

    def on_press(self, key):
        """Handle key press events."""
        try:
            # Check if Ctrl key is pressed
            if key == keyboard.Key.ctrl_l or key == keyboard.Key.ctrl_r:
                if not self.ctrl_pressed:
                    self.ctrl_pressed = True
                    self.start_recording()
        except AttributeError:
            pass

    def on_release(self, key):
        """Handle key release events."""
        try:
            # Check if Ctrl key is released
            if key == keyboard.Key.ctrl_l or key == keyboard.Key.ctrl_r:
                if self.ctrl_pressed:
                    self.ctrl_pressed = False
                    self.stop_recording()
        except AttributeError:
            pass

    def start_recording(self):
        """Start voice recording."""
        if not self.is_recording:
            self.is_recording = True
            self.audio_frames = []
            print("\n🎤 Recording... (release Ctrl to stop)")

            # Start audio stream
            self.audio = pyaudio.PyAudio()
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=1024,
                stream_callback=self.audio_callback
            )
            self.stream.start_stream()

    def audio_callback(self, in_data, frame_count, time_info, status):
        """Callback for audio stream."""
        if self.is_recording:
            self.audio_frames.append(in_data)
            return (in_data, pyaudio.paContinue)
        else:
            return (in_data, pyaudio.paComplete)

    def stop_recording(self):
        """Stop voice recording and process."""
        if self.is_recording:
            self.is_recording = False
            print("⏹️  Stopped recording")

            # Stop and close stream
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            if self.audio:
                self.audio.terminate()

            # Process audio if we have frames
            if self.audio_frames:
                self.process_audio()
            else:
                print("❌ No audio recorded")

    def process_audio(self):
        """Process recorded audio."""
        try:
            # Save to temporary WAV file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                wav_file = temp_file.name

                # Write WAV file
                wf = wave.open(wav_file, 'wb')
                wf.setnchannels(1)
                wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
                wf.setframerate(16000)
                wf.writeframes(b''.join(self.audio_frames))
                wf.close()

                print("⏳ Transcribing...")

                # Transcribe using speech_recognition
                with sr.AudioFile(wav_file) as source:
                    audio = self.recognizer.record(source)

                try:
                    text = self.recognizer.recognize_google(audio)
                    print(f"📝 You said: {text}")

                    # Process with API
                    self.process_and_type(text)

                except sr.UnknownValueError:
                    print("❌ Could not understand audio")
                except sr.RequestError as e:
                    print(f"❌ Speech recognition error: {e}")

                # Clean up temp file
                try:
                    import os
                    os.unlink(wav_file)
                except:
                    pass

        except Exception as e:
            print(f"❌ Processing error: {e}")

    def process_and_type(self, text):
        """Process text with API and type it."""
        try:
            # Send to API for cleaning
            print("⏳ Processing with API...")
            response = requests.post(
                f"{self.api_url}/process",
                json={"text": text},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                cleaned_text = data.get("processed", text)
                latency = data.get("latency_ms", 0)
                print(f"✨ Cleaned ({int(latency)}ms): {cleaned_text}")

                # Type the cleaned text
                self.type_text(cleaned_text)
            else:
                print(f"❌ API error: {response.status_code}")
                self.type_text(text)  # Fallback to original

        except Exception as e:
            print(f"❌ API error: {e}")
            self.type_text(text)  # Fallback to original

    def type_text(self, text):
        """Type text at cursor position (cross-platform)."""
        try:
            system = platform.system()

            if system == "Darwin":  # macOS
                # Use AppleScript to type
                text_escaped = text.replace('"', '\\"').replace("'", "'\\''")
                script = f'''tell application "System Events"
                    keystroke "{text_escaped}"
                end tell'''
                subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
                print("✓ Text typed (macOS)")

            elif system == "Linux":
                # Use wtype for Wayland
                subprocess.run(["wtype", text], check=True)
                print("✓ Text typed (Linux)")

            else:
                print(f"❌ Unsupported OS: {system}")

        except FileNotFoundError as e:
            if system == "Linux":
                print("❌ wtype not found. Install with: sudo pacman -S wtype")
            else:
                print(f"❌ Tool not found: {e}")
        except Exception as e:
            print(f"❌ Typing error: {e}")

    def run(self):
        """Start the daemon."""
        # Start keyboard listener
        with keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release
        ) as listener:
            try:
                listener.join()
            except KeyboardInterrupt:
                print("\n👋 Stopping daemon...")
                if self.is_recording:
                    self.stop_recording()
                sys.exit(0)

if __name__ == "__main__":
    daemon = VoiceInputDaemon()
    daemon.run()
