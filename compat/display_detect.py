#!/usr/bin/env python3
"""
Display server detection module for handy-plus.
Detects whether the system is running X11 or Wayland.
"""

import os
import subprocess
from enum import Enum

class DisplayServer(Enum):
    X11 = "x11"
    WAYLAND = "wayland"
    UNKNOWN = "unknown"

def detect_display_server() -> DisplayServer:
    """
    Detect the current display server.

    Returns:
        DisplayServer enum indicating the detected display server
    """
    # Check XDG_SESSION_TYPE environment variable
    session_type = os.environ.get('XDG_SESSION_TYPE', '').lower()

    if session_type == 'wayland':
        return DisplayServer.WAYLAND
    elif session_type == 'x11':
        return DisplayServer.X11

    # Fallback: check for WAYLAND_DISPLAY
    if os.environ.get('WAYLAND_DISPLAY'):
        return DisplayServer.WAYLAND

    # Fallback: check for DISPLAY (X11)
    if os.environ.get('DISPLAY'):
        return DisplayServer.X11

    return DisplayServer.UNKNOWN

def check_tool_available(tool: str) -> bool:
    """
    Check if a command-line tool is available.

    Args:
        tool: Name of the tool to check

    Returns:
        True if the tool is available, False otherwise
    """
    try:
        subprocess.run(['which', tool], capture_output=True, check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def get_required_tools(display_server: DisplayServer) -> dict:
    """
    Get the required tools for the detected display server.

    Args:
        display_server: The detected display server

    Returns:
        Dictionary with tool names as keys and availability as values
    """
    if display_server == DisplayServer.X11:
        tools = ['xdotool', 'xclip']
    elif display_server == DisplayServer.WAYLAND:
        tools = ['wtype', 'dotool', 'wl-clipboard', 'wl-paste']
    else:
        tools = []

    return {tool: check_tool_available(tool) for tool in tools}

def print_system_info():
    """Print system information for debugging."""
    display_server = detect_display_server()
    tools = get_required_tools(display_server)

    print(f"Display Server: {display_server.value}")
    print(f"\nRequired Tools:")
    for tool, available in tools.items():
        status = "✓" if available else "✗"
        print(f"  {status} {tool}")

if __name__ == "__main__":
    print_system_info()
