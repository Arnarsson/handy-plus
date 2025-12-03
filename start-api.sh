#!/bin/bash
# Start the handy-plus API server

cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Set Claude API key if provided
if [ -n "$ANTHROPIC_API_KEY" ]; then
    export ANTHROPIC_API_KEY
fi

# Start the API server
echo "Starting Handy-Plus API Server..."
echo "Fast Processor (Ollama): Available"
echo "Quality Processor (Claude): ${ANTHROPIC_API_KEY:+Available}${ANTHROPIC_API_KEY:-Not configured}"
echo ""
echo "Server will be available at: http://localhost:8080"
echo "Press Ctrl+C to stop"
echo ""

python api.py
