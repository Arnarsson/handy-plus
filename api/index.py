from flask import Flask, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

# Simple quality processor inline (no imports needed)
def process_with_claude(text, context=None):
    """Process text with Claude API."""
    import time
    from anthropic import Anthropic

    start = time.time()
    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        return text, 0

    try:
        client = Anthropic(api_key=api_key)

        # Simple prompt
        prompt = f"Clean up this voice-to-text transcription. Fix grammar, punctuation, and capitalization. Keep the meaning exact. Return only the cleaned text.\n\nText: {text}\n\nCleaned text:"

        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=1024,
            temperature=0.3,
            messages=[{"role": "user", "content": prompt}]
        )

        processed = message.content[0].text.strip()
        latency = (time.time() - start) * 1000
        return processed, latency
    except Exception as e:
        print(f"Error: {e}")
        return text, 0

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "name": "Handy-Plus API",
        "version": "1.0.0",
        "status": "running",
        "mode": "cloud",
        "endpoints": {
            "/health": "GET - Health check",
            "/process": "POST - Process text",
            "/": "GET - API info"
        }
    })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "mode": "cloud",
        "processor_available": bool(os.getenv("ANTHROPIC_API_KEY"))
    })

@app.route('/process', methods=['POST'])
def process_text():
    data = request.get_json()

    if not data or 'text' not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    text = data['text']

    # Skip very short text
    if len(text.strip()) < 5 or len(text.split()) == 1:
        return jsonify({
            "original": text,
            "processed": text,
            "mode": "skipped",
            "latency_ms": 0
        })

    # Process with Claude
    processed, latency = process_with_claude(text)

    return jsonify({
        "original": text,
        "processed": processed,
        "mode": "quality",
        "latency_ms": round(latency, 2)
    })

# Vercel handler
def handler(environ, start_response):
    return app(environ, start_response)

if __name__ == '__main__':
    app.run(debug=False)
