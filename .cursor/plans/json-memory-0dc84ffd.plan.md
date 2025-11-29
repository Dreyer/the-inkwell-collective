<!-- 0dc84ffd-0e8d-4bc7-8a40-aad0f2ac1402 e81135c5-dad5-4b0f-84da-27b52db0aece -->
# JSON-Based Agent Memory System

## Overview

Add a `MemoryManager` class that reads/writes lessons to `data/agent_memory.json`. The Writer agent will **recall** past learnings before drafting, and a new `learn_from_feedback` function will **save** critiques when the human provides feedback.

## Files to Create

### 1. `src/memory.py` (New File)

A `MemoryManager` class with:

- `__init__(file_path)`: Initializes the JSON file path (default: `data/agent_memory.json`).
- `_ensure_file_exists()`: Creates the `data/` directory and an empty JSON array if missing.
- `add_memory(category, content, source)`: Appends a new lesson. `source` identifies where the lesson came from (e.g., "editor_critique", "human_feedback").
- `get_memories(category)`: Returns a list of content strings filtered by category.
- `get_all_memories()`: Returns the raw list for debugging.

Memory entry schema:

```json
{
  "category": "writing_style",
  "content": "Avoid passive voice in headlines.",
  "source": "editor_critique",
  "timestamp": "2025-11-29T10:00:00Z"
}
```

## Files to Modify

### 2. `src/state.py`

Add a new field to `AgentState`:

```python
past_learnings: List[str]  # Lessons loaded from memory at session start
```

### 3. `src/agents/writer.py`

**Recall Phase**: Before building the prompt, load memories from the `writing_style` category and inject them into the prompt as "Past Learnings" context.

```python
from src.memory import MemoryManager

# Inside writer_node, before building prompt:
memory = MemoryManager()
past_learnings = memory.get_memories(category="writing_style")
learnings_context = "\n".join([f"- {l}" for l in past_learnings]) if past_learnings else "None yet."

# Add to prompt:
# Past Learnings (apply these rules):
# {learnings_context}
```

### 4. `src/tools/human.py`

**Learn Phase**: Add a new function `learn_from_feedback(feedback, source)` that saves human-provided critique to memory.

```python
from src.memory import MemoryManager

def learn_from_feedback(feedback: str, source: str = "human_feedback"):
    """Saves feedback to long-term memory."""
    if feedback and feedback.strip():
        memory = MemoryManager()
        memory.add_memory(
            category="writing_style",
            content=feedback,
            source=source
        )
```

### 5. `src/graph.py`

Modify `should_continue_from_researcher` to call `learn_from_feedback` when the human rejects the brief and provides a reason. This requires capturing the rejection reason (currently not captured).

**Option A (Minimal)**: After the editor sends a critique that leads to a revision, save that critique automatically.

**Option B (More Interactive)**: Modify `confirm_handoff` to optionally capture a text reason on rejection and save it.

I recommend **Option A** for simplicity: add a call in `should_continue_from_editor` to save the critique when `status == "revision_requested"`.

```python
# In should_continue_from_editor:
if status != "approved":
    critique = state.get("critique")
    if critique:
        learn_from_feedback(critique, source="editor_critique")
```

### 6. `main.py`

Initialize `past_learnings: []` in the `initial_state` dictionary.

## Data Directory

Add `data/` to `.gitignore` (if not already) to avoid committing memory files. Alternatively, commit an empty `data/.gitkeep` to ensure the directory exists.

## Summary of Changes

| File | Change Type | Purpose |

| --- | --- | --- |

| `src/memory.py` | Create | Core memory read/write logic |

| `src/state.py` | Modify | Add `past_learnings` field |

| `src/agents/writer.py` | Modify | Recall learnings into prompt |

| `src/tools/human.py` | Modify | Add `learn_from_feedback` function |

| `src/graph.py` | Modify | Save critique on revision requests |

| `main.py` | Modify | Initialize `past_learnings` in state |

| `.gitignore` | Modify | Ignore `data/` directory |

### To-dos

- [ ] Create src/memory.py with MemoryManager class (JSON read/write)
- [ ] Add past_learnings field to AgentState in src/state.py
- [ ] Modify writer_node to recall and inject past learnings into prompt
- [ ] Add learn_from_feedback function to src/tools/human.py
- [ ] Call learn_from_feedback in graph.py when critique is given
- [ ] Initialize past_learnings in main.py initial_state
- [ ] Add data/ directory to .gitignore