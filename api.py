#!/usr/bin/env python3
"""
Web API for handy-plus processing.
Allows instant text processing from anywhere via HTTP requests.
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys

# Add processors to path
sys.path.insert(0, os.path.dirname(__file__))

from processors.fast_processor import FastProcessor
from processors.quality_processor import QualityProcessor
from processors.router import SmartRouter, ProcessingMode

app = Flask(__name__, static_folder='public')
CORS(app)  # Enable CORS for web app access

# Initialize processors
fast_processor = FastProcessor()
quality_processor = None  # Lazy load
router = SmartRouter()

def get_quality_processor():
    """Lazy load quality processor only if API key is available."""
    global quality_processor
    if quality_processor is None and os.getenv("ANTHROPIC_API_KEY"):
        try:
            quality_processor = QualityProcessor()
        except:
            pass
    return quality_processor

@app.route('/')
def index():
    """Serve the frontend HTML."""
    return send_from_directory('public', 'index.html')

@app.route('/api', methods=['GET'])
def api_info():
    """API information."""
    return jsonify({
        "name": "Handy-Plus API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "/health": "GET - Health check",
            "/process": "POST - Process text with smart routing",
            "/route": "POST - Check routing decision"
        },
        "fast_processor": fast_processor.is_available(),
        "quality_processor": bool(get_quality_processor())
    })

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "fast_processor_available": fast_processor.is_available(),
        "quality_processor_available": bool(get_quality_processor())
    })

@app.route('/process', methods=['POST'])
def process_text():
    """
    Process transcribed text.

    Request body:
    {
        "text": "the transcribed text",
        "context": {
            "app": "optional app name",
            "mode": "optional mode (fast/quality/code/formal)",
            "user_preference": "optional explicit choice"
        }
    }

    Response:
    {
        "original": "original text",
        "processed": "processed text",
        "mode": "fast or quality",
        "latency_ms": 123.45
    }
    """
    data = request.get_json()

    if not data or 'text' not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    text = data['text']
    context = data.get('context', {})

    # Route to appropriate processor
    mode = router.route(text, context)

    if mode == ProcessingMode.OFF:
        return jsonify({
            "original": text,
            "processed": text,
            "mode": "off",
            "latency_ms": 0
        })

    # Check if should process
    if not router.should_process(text):
        return jsonify({
            "original": text,
            "processed": text,
            "mode": "skipped",
            "latency_ms": 0
        })

    # Process with selected processor
    try:
        if mode == ProcessingMode.QUALITY:
            processor = get_quality_processor()
            if processor:
                processed, latency = processor.process(text, context)
                used_mode = "quality"
            else:
                # Fallback to fast if quality not available
                processed, latency = fast_processor.process(text, context)
                used_mode = "fast (fallback)"
        else:  # FAST
            processed, latency = fast_processor.process(text, context)
            used_mode = "fast"

        return jsonify({
            "original": text,
            "processed": processed,
            "mode": used_mode,
            "latency_ms": round(latency, 2)
        })

    except Exception as e:
        return jsonify({
            "error": str(e),
            "original": text,
            "processed": text
        }), 500

@app.route('/route', methods=['POST'])
def check_routing():
    """
    Check which processor would be used without actually processing.

    Request body:
    {
        "text": "sample text",
        "context": {}
    }

    Response:
    {
        "mode": "fast or quality",
        "should_process": true/false,
        "reason": "explanation"
    }
    """
    data = request.get_json()

    if not data or 'text' not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    text = data['text']
    context = data.get('context', {})

    mode = router.route(text, context)
    should_process = router.should_process(text)

    return jsonify({
        "mode": mode.value,
        "should_process": should_process,
        "text_length": len(text),
        "word_count": len(text.split())
    })

if __name__ == '__main__':
    # Check if processors are available
    print("Handy-Plus API Server")
    print("=" * 50)
    print(f"Fast Processor (Ollama): {'✓' if fast_processor.is_available() else '✗'}")
    print(f"Quality Processor (Claude): {'✓' if get_quality_processor() else '✗'}")
    print("=" * 50)

    # Run server
    port = int(os.getenv('PORT', 8080))
    print(f"\nStarting server on http://0.0.0.0:{port}")
    print("Use Ctrl+C to stop\n")

    app.run(host='0.0.0.0', port=port, debug=False)
