# Handy-Plus Voice Input Daemon

## ✅ Currently Running

The voice input daemon is **active** and listening for your hotkey!

## How to Use (Just like Wispr Flow / monologue.to)

### 1. Press and Hold Ctrl
- Hold down either Left Ctrl or Right Ctrl key
- You'll see: `🎤 Recording... (release Ctrl to stop)`

### 2. Speak
- While holding Ctrl, speak your text clearly
- The microphone is actively recording

### 3. Release Ctrl
- Let go of the Ctrl key when you're done speaking
- The daemon will:
  - ⏹️ Stop recording
  - ⏳ Transcribe your speech (Google Speech Recognition)
  - ⏳ Clean up the text with AI (via your local API)
  - ⌨️ Type the cleaned text exactly where your cursor is

### Complete Flow
```
Press Ctrl → Speak → Release Ctrl → Text appears!
```

## What's Running

- **Voice Daemon**: Listening for Ctrl key globally
- **Local API**: Processing text with Ollama (fast mode)
- **Text Insertion**: Using `wtype` (Wayland-compatible)

## Example Usage

**In any text field:**
1. Click where you want text
2. Hold Ctrl
3. Say: "um yeah so like I need to schedule a meeting tomorrow"
4. Release Ctrl
5. Result: "Um, yeah, so I need to schedule a meeting tomorrow."

## System-Wide

This works **everywhere**:
- Terminal
- Browser
- Text editors
- Email
- Chat apps
- Any application with text input

## Status Check

```bash
# Check if daemon is running
ps aux | grep hotkey_daemon

# View daemon output
tail -f /tmp/handy-plus-daemon.log

# Check API status
curl http://localhost:8080/health
```

## Start/Stop

### Start Daemon
```bash
cd /home/sven/Documents/VOICE/handy-plus
./start-daemon.sh
```

### Stop Daemon
```bash
pkill -f hotkey_daemon
```

### Auto-Start on Login
Add to your window manager/desktop environment startup:
```bash
/home/sven/Documents/VOICE/handy-plus/start-daemon.sh &
```

## Troubleshooting

### No Text Appears
- Check if wtype is installed: `which wtype`
- Install if missing: `sudo pacman -S wtype`

### Transcription Fails
- Check microphone: `arecord -l`
- Test with: `arecord -d 3 test.wav && aplay test.wav`

### API Not Responding
- Check API: `curl http://localhost:8080/health`
- Restart API: `pkill -f "python.*api.py" && ./start-api.sh`

### Daemon Not Running
- Check process: `ps aux | grep hotkey_daemon`
- Restart: `./start-daemon.sh`

## Features

✅ **System-wide hotkey** - Works in any application
✅ **Press and hold** - Intuitive Wispr Flow-like UX
✅ **Instant transcription** - Google Speech Recognition
✅ **AI text cleaning** - Local Ollama or Claude API
✅ **Smart formatting** - Punctuation, capitalization, grammar
✅ **Wayland compatible** - Uses wtype for text insertion
✅ **Background operation** - Runs as daemon, no GUI needed

## Next Steps

- Configure app-specific profiles (terminal vs email formatting)
- Add custom voice commands ("new line", "scratch that")
- Switch to quality mode (Claude API) for long-form content
- Set up auto-start on system boot

## Technical Details

- **Hotkey Library**: pynput (Python keyboard listener)
- **Audio Capture**: pyaudio (16kHz mono)
- **Speech Recognition**: Google Speech API (free)
- **Text Processing**: Ollama qwen2.5:1.5b (~1.5s latency)
- **Text Insertion**: wtype (Wayland), xdotool (X11)
- **API Backend**: Flask + Python
