#!/bin/bash
# Start handy-plus voice input daemon
# This runs in the background and listens for Ctrl key presses

cd "$(dirname "$0")"

echo "Starting handy-plus voice input daemon..."
echo "Press and hold Ctrl to record voice"
echo ""

# Activate venv and run daemon
source venv/bin/activate
python hotkey_daemon.py
