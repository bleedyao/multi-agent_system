"""Memory persistence using JSON file."""
import json
import os
from pathlib import Path

MEMORY_FILE = "conversation_memory.json"


def load_memory() -> dict:
    """Load conversation memory from JSON file.
    
    Returns:
        Dictionary with 'messages' and 'summary' keys.
    """
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {
                    "messages": data.get("messages", []),
                    "summary": data.get("summary", "")
                }
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load memory file: {e}")
            return {"messages": [], "summary": ""}
    return {"messages": [], "summary": ""}


def save_memory(messages: list, summary: str):
    """Save conversation memory to JSON file.
    
    Args:
        messages: List of message dictionaries.
        summary: Conversation summary string.
    """
    data = {
        "messages": messages,
        "summary": summary
    }
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except IOError as e:
        print(f"Warning: Could not save memory file: {e}")
