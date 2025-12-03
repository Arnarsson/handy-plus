# Handy-Plus

Enhanced voice transcription system with intelligent text processing, multi-language support, and instant web access.

## Features

- **Hybrid LLM Processing**: Fast local (Ollama) + Quality cloud (Claude API)
- **Smart Routing**: Automatic selection between fast/quality based on content and context
- **App-Specific Profiles**: Different processing rules for terminal, email, notes, etc.
- **Multi-Language Support**: Via Handy's Parakeet V3 model
- **Web API**: Access processing from anywhere via HTTP
- **Wayland + X11 Support**: Works on both display servers
- **Sub-200ms Latency**: For fast local processing

## Architecture

```
Voice Input → Handy (transcription) → handy-plus API
                                          ↓
                               Smart Router (context-aware)
                                    ↓          ↓
                              Ollama (fast)  Claude (quality)
                                          ↓
                                   Text Output
```

## Quick Start

### 1. Start the Web API

```bash
cd /home/sven/Documents/VOICE/handy-plus
export ANTHROPIC_API_KEY="your_api_key_here"  # optional, for quality mode
python api.py
```

The API will be available at `http://localhost:8080`

### 2. Process Text via API

```bash
# Fast processing
curl -X POST http://localhost:8080/process \
  -H "Content-Type: application/json" \
  -d '{"text": "um so yeah i think we should fix this bug"}'

# Quality processing (explicit)
curl -X POST http://localhost:8080/process \
  -H "Content-Type: application/json" \
  -d '{
    "text": "um so yeah i think we should fix this bug",
    "context": {"user_preference": "quality"}
  }'

# Check routing decision
curl -X POST http://localhost:8080/route \
  -H "Content-Type: application/json" \
  -d '{"text": "your text here"}'
```

### 3. Use with Handy

Handy will automatically output to clipboard. Configure handy-plus to:
1. Monitor clipboard changes
2. Detect active application
3. Route to appropriate processor
4. Insert processed text

## Configuration

### Profiles

Edit `~/.config/handy-plus/profiles.json` to customize behavior per application:

```json
{
  "terminal": {
    "apps": ["kitty", "alacritty"],
    "mode": "fast",
    "processing": "code"
  }
}
```

### Environment Variables

- `ANTHROPIC_API_KEY`: Claude API key for quality processing (optional)
- `PORT`: API server port (default: 8080)
- `OLLAMA_HOST`: Ollama server URL (default: http://localhost:11434)

## API Endpoints

### POST /process

Process text with automatic or explicit routing.

**Request:**
```json
{
  "text": "transcribed text",
  "context": {
    "app": "terminal",
    "mode": "fast",
    "user_preference": "quality"
  }
}
```

**Response:**
```json
{
  "original": "original text",
  "processed": "cleaned text",
  "mode": "fast",
  "latency_ms": 145.23
}
```

### POST /route

Check routing decision without processing.

### GET /health

Health check and processor availability.

## Performance

- **Fast Mode (Ollama qwen2.5:1.5b)**: ~100-200ms
- **Quality Mode (Claude)**: ~500-1500ms (network dependent)
- **Smart Routing**: Automatically chooses based on:
  - Text length (<150 chars → fast, >300 chars → quality)
  - Application context (terminal → fast, email → quality)
  - Content type (code → fast, formal writing → quality)

## Integration Examples

### Browser Extension

```javascript
async function processVoiceInput(text) {
  const response = await fetch('http://localhost:8080/process', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  });
  const result = await response.json();
  return result.processed;
}
```

### Python Script

```python
import requests

def process_text(text, mode="auto"):
    response = requests.post('http://localhost:8080/process', json={
        "text": text,
        "context": {"user_preference": mode} if mode != "auto" else {}
    })
    return response.json()

result = process_text("um so yeah this is a test")
print(result['processed'])
```

## Requirements

- Python 3.8+
- Ollama with qwen2.5:1.5b model
- Optional: Anthropic API key for Claude access
- Wayland: wtype, wl-clipboard
- X11: xdotool, xclip

## Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Wayland tools (if on Wayland)
sudo pacman -S wtype wl-clipboard

# Start Ollama
sudo systemctl start ollama

# Pull model
ollama pull qwen2.5:1.5b
```

## License

MIT
