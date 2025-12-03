# Running Handy-Plus on macOS

## Quick Setup (5 minutes)

### 1. Install Python and Dependencies

```bash
# Install Homebrew if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3
brew install python@3.11

# Install PortAudio (required for pyaudio)
brew install portaudio
```

### 2. Download the Project

```bash
# Clone or download the handy-plus directory to your Mac
# For now, you can manually copy these files:
# - hotkey_daemon.py
# - processors/ directory
# - requirements.txt
```

### 3. Set Up Python Environment

```bash
cd ~/path/to/handy-plus

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install pynput SpeechRecognition pyaudio requests
```

### 4. Update Daemon for macOS

The daemon needs to use `osascript` for typing on Mac instead of `wtype`. Edit `hotkey_daemon.py`:

**Change the `type_text` method:**

```python
def type_text(self, text):
    """Type text at cursor position using AppleScript (macOS)."""
    try:
        import platform
        if platform.system() == "Darwin":  # macOS
            # Escape single quotes in text
            text_escaped = text.replace("'", "'\\\\''")
            script = f'tell application "System Events" to keystroke "{text_escaped}"'
            subprocess.run(["osascript", "-e", script], check=True)
            print("✓ Text typed")
        else:  # Linux
            subprocess.run(["wtype", text], check=True)
            print("✓ Text typed")
    except Exception as e:
        print(f"❌ Typing error: {e}")
```

### 5. Configure API URL

Since your API is running on Linux with a tunnel, update the daemon:

```python
# In hotkey_daemon.py, change:
daemon = VoiceInputDaemon("https://provides-areas-incredible-ears.trycloudflare.com")
```

Or keep it pointing to `http://localhost:8080` and run the API locally on Mac too.

### 6. Grant Permissions

When you first run the daemon, macOS will ask for permissions:

1. **Accessibility** - Allow Terminal to control your computer
2. **Microphone** - Allow Terminal to access microphone

Go to: **System Settings → Privacy & Security → Accessibility/Microphone**

### 7. Run the Daemon

```bash
source venv/bin/activate
python hotkey_daemon.py
```

You should see:
```
🎤 Voice Input Daemon started
📍 API: https://provides-areas-incredible-ears.trycloudflare.com
⌨️  Press and hold Ctrl to record voice
🛑 Press Ctrl+C to quit
```

### 8. Test It!

1. Open any text editor (Notes, TextEdit, etc.)
2. Click where you want text
3. **Hold Ctrl**
4. Say: "this is a test"
5. **Release Ctrl**
6. Watch it type: "This is a test."

## Alternative: Run Local API on Mac

If the tunnel is slow or unreliable:

```bash
# Install Ollama on Mac
brew install ollama

# Start Ollama
ollama serve &

# Pull the model
ollama pull qwen2.5:1.5b

# Run the API
cd ~/path/to/handy-plus
source venv/bin/activate
python api.py
```

Then use `http://localhost:8080` as the API URL.

## Troubleshooting

### Permissions Denied
- System Settings → Privacy & Security → Accessibility
- Add Terminal.app and grant access

### Microphone Not Working
- System Settings → Privacy & Security → Microphone
- Add Terminal.app and grant access

### Text Not Typing
- Make sure you've granted Accessibility permissions
- Try the AppleScript manually:
  ```bash
  osascript -e 'tell application "System Events" to keystroke "test"'
  ```

### API Timeout
- Check tunnel is still running: `curl https://provides-areas-incredible-ears.trycloudflare.com/health`
- Or run API locally on Mac

## Quick Copy-Paste for Mac

**Updated type_text method (hotkey_daemon.py line ~169):**

```python
def type_text(self, text):
    """Type text at cursor position."""
    try:
        import platform
        if platform.system() == "Darwin":
            # macOS: Use AppleScript
            text_escaped = text.replace('"', '\\"')
            script = f'''tell application "System Events"
                keystroke "{text_escaped}"
            end tell'''
            subprocess.run(["osascript", "-e", script], check=True)
            print("✓ Text typed")
        else:
            # Linux: Use wtype (Wayland) or xdotool (X11)
            subprocess.run(["wtype", text], check=True)
            print("✓ Text typed")
    except Exception as e:
        print(f"❌ Typing error: {e}")
```

**To use the tunnel API (hotkey_daemon.py line ~195):**

```python
if __name__ == "__main__":
    # Use the Cloudflare tunnel
    daemon = VoiceInputDaemon("https://provides-areas-incredible-ears.trycloudflare.com")
    # Or use local API:
    # daemon = VoiceInputDaemon("http://localhost:8080")
    daemon.run()
```

## What You Get

✅ Press and hold Ctrl to record voice
✅ Works system-wide in any app
✅ AI-powered text cleaning
✅ Instant transcription
✅ Just like Wispr Flow / monologue.to

The tunnel URL will stay active as long as your Linux machine is on and the cloudflared tunnel is running.
