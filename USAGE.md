# How to Use Handy-Plus

## Quick Start: Using the API Right Now

Your API is **already running** at `http://localhost:8080`

### 1. From Command Line

```bash
# Clean up voice transcription
curl -X POST http://localhost:8080/process \
  -H "Content-Type: application/json" \
  -d '{"text": "um so yeah i think we should uh fix this bug"}'

# Returns:
# {
#   "original": "um so yeah i think we should uh fix this bug",
#   "processed": "So, I think we should fix this bug.",
#   "mode": "fast",
#   "latency_ms": 563.9
# }
```

### 2. From Browser Console

Open any webpage, press F12, and paste this in the console:

```javascript
async function cleanText(text) {
  const response = await fetch('http://localhost:8080/process', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  });
  const result = await response.json();
  console.log('Original:', result.original);
  console.log('Cleaned:', result.processed);
  return result.processed;
}

// Try it:
cleanText("um yeah so like this is a test and stuff");
```

### 3. From Python Script

```python
import requests

def clean_text(text):
    response = requests.post('http://localhost:8080/process',
        json={"text": text})
    return response.json()['processed']

# Use it
result = clean_text("um so yeah we should probably test this")
print(result)  # "So, yeah, we should probably test this."
```

### 4. With Voice Input (Manual Process)

**Current workflow while Handy is building:**

1. Use any voice recorder or browser speech-to-text
2. Get the transcribed text
3. Send it to the API
4. Get cleaned result

**Browser example:**
```javascript
// Use Web Speech API
const recognition = new webkitSpeechRecognition();
recognition.continuous = false;
recognition.interimResults = false;

recognition.onresult = async (event) => {
  const transcript = event.results[0][0].transcript;
  console.log('Heard:', transcript);

  const response = await fetch('http://localhost:8080/process', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: transcript })
  });

  const result = await response.json();
  console.log('Cleaned:', result.processed);
};

recognition.start();
```

## Complete Workflow (Once Handy is Ready)

### 1. Start Everything

```bash
# Terminal 1: Start handy-plus API
cd /home/sven/Documents/VOICE/handy-plus
./start-api.sh

# Terminal 2: Start Handy (once built)
cd /home/sven/Documents/VOICE/Handy
./target/release/handy  # or run the installed app
```

### 2. Configure Handy

1. Open Handy settings
2. Set keyboard shortcut (e.g., `Ctrl+Shift+Space`)
3. Enable Parakeet V3 model for multi-language
4. Set output mode to "clipboard"

### 3. Use It

1. **Press your shortcut** (e.g., Ctrl+Shift+Space)
2. **Speak** your text
3. **Release** the shortcut
4. Text is transcribed → sent to API → cleaned → ready to paste

## Simple Browser Bookmarklet

Save this as a bookmark for instant voice-to-text anywhere:

```javascript
javascript:(function(){const r=new webkitSpeechRecognition();r.continuous=false;r.onresult=async(e)=>{const t=e.results[0][0].transcript;const res=await fetch('http://localhost:8080/process',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})});const d=await res.json();navigator.clipboard.writeText(d.processed);alert('Copied: '+d.processed);};r.start();})();
```

Click the bookmark → speak → cleaned text copied to clipboard!

## Context-Specific Processing

Tell the API what app you're using for better results:

```bash
# For terminal/code
curl -X POST http://localhost:8080/process \
  -H "Content-Type: application/json" \
  -d '{
    "text": "um yeah so define function hello world",
    "context": {"app": "terminal", "mode": "code"}
  }'

# For email
curl -X POST http://localhost:8080/process \
  -H "Content-Type: application/json" \
  -d '{
    "text": "hey john um i wanted to follow up on that thing",
    "context": {"app": "email", "mode": "formal"}
  }'
```

## Mobile Usage

From your phone (on same WiFi network):

1. Open browser
2. Go to `http://192.168.50.227:8080`
3. You can build a simple web UI or use voice-to-text apps that can call APIs

## Advanced: Browser Extension

Create a simple Chrome/Firefox extension:

**manifest.json:**
```json
{
  "manifest_version": 3,
  "name": "Handy Voice",
  "version": "1.0",
  "permissions": ["activeTab"],
  "action": {
    "default_title": "Voice to Text"
  },
  "background": {
    "service_worker": "background.js"
  }
}
```

**background.js:**
```javascript
chrome.action.onClicked.addListener(async (tab) => {
  const recognition = new webkitSpeechRecognition();
  recognition.onresult = async (event) => {
    const text = event.results[0][0].transcript;
    const response = await fetch('http://localhost:8080/process', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });
    const result = await response.json();
    // Insert into active field
    chrome.tabs.executeScript(tab.id, {
      code: `document.activeElement.value = "${result.processed}";`
    });
  };
  recognition.start();
});
```

## Troubleshooting

**API not responding?**
```bash
# Check if running
curl http://localhost:8080/health

# Restart if needed
cd /home/sven/Documents/VOICE/handy-plus
pkill -f "python api.py"
./start-api.sh
```

**Slow processing?**
- Check if Ollama is running: `systemctl status ollama`
- Restart Ollama: `sudo systemctl restart ollama`

**Want better quality?**
Add Claude API key:
```bash
export ANTHROPIC_API_KEY="your_key_here"
cd /home/sven/Documents/VOICE/handy-plus
./start-api.sh
```

Then use quality mode:
```bash
curl -X POST http://localhost:8080/process \
  -H "Content-Type: application/json" \
  -d '{"text": "your text", "context": {"user_preference": "quality"}}'
```
