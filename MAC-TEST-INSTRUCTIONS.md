# Test Handy Voice on Your Mac

## ✅ READY TO TEST!

Your local API is now exposed publicly through a secure tunnel.

## Quick Start (2 steps)

### Option 1: Direct URL (Fastest)
1. Open this URL on your Mac: **https://provides-areas-incredible-ears.trycloudflare.com**
2. Click "Click & Speak" and test your voice!

### Option 2: Download the HTML File
1. Download `handy-voice-mac-test.html` from this directory to your Mac
2. Open it in Safari or Chrome
3. Click "Click & Speak" and test your voice!

## What's Running

- **Local API**: `http://localhost:8080` on your Linux machine
- **Public Tunnel**: `https://provides-areas-incredible-ears.trycloudflare.com` (via Cloudflare, accessible from anywhere)
- **Processor**: Ollama qwen2.5:1.5b (fast mode, ~1-2 second latency)
- **Status**: ✅ Running and tested (Health check passed, full processing tested)

## Testing Steps

1. **Test API Connection** (click the "Test API Connection" button first)
   - Should show: ✓ API Connected with status info

2. **Test Voice Input** (click "Click & Speak")
   - Browser will ask for microphone permission - allow it
   - Start speaking when you see "🎤 Listening..."
   - Your speech will be transcribed and cleaned
   - Click "Copy to Clipboard" to copy the cleaned text

## Example Tests

Try saying:
- "um yeah so like this is a test and stuff"
  → "Yeah, so this is a test and stuff."

- "hey can you uh remind me to call john tomorrow"
  → "Hey, can you remind me to call John tomorrow?"

- "testing one two three four five"
  → "Testing one, two, three, four, five."

## Troubleshooting

### Microphone Permission Denied
- Safari: Safari menu → Settings → Websites → Microphone → Allow
- Chrome: Click the lock icon in the address bar → Site Settings → Microphone → Allow

### API Connection Failed
- Check if the tunnel is still running on the Linux machine
- Tunnel URL: https://fast-results-invent.loca.lt
- This tunnel stays active as long as the Linux machine is on

### CORS Errors
- This should not happen as the API has CORS enabled
- If you see CORS errors, try opening the page via the tunnel URL directly instead of the file

## What's Next

Once you verify it works on Mac:
1. We can configure context-aware processing (email vs terminal vs notes)
2. Add custom voice commands ("new line", "scratch that", etc.)
3. Set up app-specific profiles
4. Integrate with the Handy desktop app for hotkey support

## Technical Details

- **Tunnel**: Cloudflare Tunnel (cloudflared) - Fast, reliable, and secure
- **API Framework**: Flask with CORS enabled
- **Speech Recognition**: Web Speech API (browser-native)
- **Text Processing**: Ollama qwen2.5:1.5b model (local)
- **Fallback**: Can switch to Claude API for quality mode (requires API key)

---

**Note**: The tunnel URL (https://provides-areas-incredible-ears.trycloudflare.com) is temporary and will change if the tunnel restarts. The local API on your Linux machine remains stable at http://localhost:8080.
