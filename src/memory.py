"""
Memory Manager Module.

This module handles the persistence of agent memories/learnings using a simple JSON file.
It allows agents to recall past lessons and save new ones.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class MemoryManager:
    """
    Manages long-term memory for agents using a JSON file store.
    """

    def __init__(self, file_path: str = "data/agent_memory.json"):
        """
        Initialize the MemoryManager.

        Args:
            file_path (str): Path to the JSON file storing memories.
        """
        self.file_path = file_path
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Creates the data directory and empty JSON file if they don't exist."""
        directory = os.path.dirname(self.file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                json.dump([], f)

    def add_memory(self, category: str, content: str, source: str = "unknown"):
        """
        Add a new lesson to memory.

        Args:
            category (str): The category of the memory (e.g., "writing_style").
            content (str): The actual lesson or feedback text.
            source (str): Where the memory came from (e.g., "editor_critique").
        """
        memories = self.get_all_memories()

        new_memory = {
            "category": category,
            "content": content,
            "source": source,
            "timestamp": datetime.utcnow().isoformat()
        }

        memories.append(new_memory)

        with open(self.file_path, 'w') as f:
            json.dump(memories, f, indent=2)

    def get_memories(self, category: Optional[str] = None) -> List[str]:
        """
        Retrieve relevant memories, optionally filtered by category.

        Args:
            category (str, optional): Filter memories by this category.

        Returns:
            List[str]: A list of memory content strings.
        """
        all_memories = self.get_all_memories()

        if category:
            return [m["content"] for m in all_memories if m.get("category") == category]

        return [m["content"] for m in all_memories]

    def get_all_memories(self) -> List[Dict]:
        """
        Retrieve all raw memory objects.

        Returns:
            List[Dict]: The full list of memory objects.
        """
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

def learn_from_feedback(feedback: str, source: str = "human_feedback", memory_file: str = "data/agent_memory.json"):
    """Saves feedback to long-term memory."""
    if feedback and feedback.strip():
        memory = MemoryManager(file_path=memory_file)
        memory.add_memory(
            category="writing_style",
            content=feedback,
            source=source
        )
