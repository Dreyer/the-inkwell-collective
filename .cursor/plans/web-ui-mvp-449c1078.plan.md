<!-- 449c1078-4bda-4f20-9d46-20c3cdcae8f2 5d9946ef-2ddc-4673-9f3e-3e288f33ab31 -->
# Web UI MVP Implementation Plan

## Summary

Transform the blocking TUI into an async web application where workflows pause at human checkpoints and resume via HTTP callbacks. Uses FastAPI for the backend, SQLite for state persistence, and a single HTML file for the UI.

## Architecture Overview

```
Browser (index.html)
    │
    ├── POST /api/workflows         → Start new workflow
    ├── GET  /api/workflows/{id}    → Poll for status
    └── POST /api/workflows/{id}/review → Submit approval/feedback
                │
                ▼
        FastAPI Backend (api.py)
                │
                ▼
        LangGraph + SQLite Checkpointer
```

## Key Files to Create/Modify

| File | Action | Purpose |

|------|--------|---------|

| [src/api.py](src/api.py) | Create | FastAPI app with workflow endpoints |

| [src/graph.py](src/graph.py) | Modify | Add SQLite checkpointer, add interrupt |

| [src/state.py](src/state.py) | Modify | Add `workflow_id` field |

| [src/tools/human.py](src/tools/human.py) | Keep | Unchanged (API handles human input) |

| [static/index.html](static/index.html) | Create | Minimal web UI |

| [pyproject.toml](pyproject.toml) | Modify | Add `fastapi`, `uvicorn` dependencies |

| [main.py](main.py) | Modify | Add `--web` flag to start API server |

---

## Implementation Details

### 1. Create FastAPI Backend - `src/api.py`

Three endpoints:

```python
POST /api/workflows
  Request:  { "topic": "AI in healthcare" }
  Response: { "workflow_id": "abc-123", "status": "running" }

GET /api/workflows/{workflow_id}
  Response: {
    "workflow_id": "abc-123",
    "status": "awaiting_approval",  # or "running", "published", "error"
    "current_agent": "Researcher",
    "pending_content": "...",       # Content to review (if awaiting)
    "draft": "...",                 # Current draft (if available)
    "revision_count": 0
  }

POST /api/workflows/{workflow_id}/review
  Request:  { "approved": false, "feedback": "Add more sources" }
  Response: { "status": "resumed" }
```

Key implementation details:

- Use `langgraph.checkpoint.sqlite.SqliteSaver` for persistence
- Use LangGraph's `interrupt_before` to pause at human review node
- Resume workflow using `app.invoke(None, config)` with the same thread_id

### 2. Modify Graph - `src/graph.py`

Changes needed:

- Accept a `checkpointer` parameter in `create_graph()`
- Return compiled graph with checkpointer attached
- Add `interrupt_before=["human_review"]` to pause workflow
```python
def create_graph(checkpointer=None):
    workflow = StateGraph(AgentState)
    # ... existing node setup ...
    
    return workflow.compile(
        checkpointer=checkpointer,
        interrupt_before=["human_review"]
    )
```


### 3. Update State - `src/state.py`

Add optional `workflow_id` field to track workflows:

```python
class AgentState(TypedDict):
    # ... existing fields ...
    workflow_id: Optional[str]  # NEW: For tracking in web mode
```

### 4. Create Web UI - `static/index.html`

Single-page interface with three states:

1. **Start Form**: Topic input + "Start Writing" button
2. **Running**: Shows current agent, spinner, auto-polls status
3. **Review**: Shows content, "Approve" / "Request Changes" buttons, feedback textarea

Uses vanilla JavaScript with `fetch()` for API calls and `setInterval()` for polling (every 2 seconds).

### 5. Update Dependencies - `pyproject.toml`

Add:

```toml
fastapi = "^0.115.0"
uvicorn = "^0.32.0"
langgraph-checkpoint-sqlite = "^2.0.0"
```

### 6. Update Entry Point - `main.py`

Add `--web` flag:

```bash
python main.py --web        # Start web server on port 8000
python main.py "topic"      # Original CLI mode (unchanged)
```

---

## Workflow State Machine

```
START → researcher → [INTERRUPT] → human_review → writer → editor
                          ↑              │              │
                          │              ↓              ↓
                   (feedback loop)    writer ←── (revision)
                                         │
                                         ▼
                                     publisher → END
```

The workflow pauses at `human_review` node. The API:

1. Detects paused state via checkpointer
2. Returns `awaiting_approval` status with content
3. On POST to `/review`, resumes with approval/feedback

---

## Testing the Implementation

1. Start server: `python main.py --web`
2. Open `http://localhost:8000`
3. Enter topic, click "Start"
4. Wait for researcher to complete
5. Review brief, approve or provide feedback
6. Watch writer/editor cycle
7. Final article appears when published

### To-dos

- [ ] Add FastAPI, uvicorn, and langgraph-checkpoint-sqlite to pyproject.toml
- [ ] Add workflow_id field to AgentState in src/state.py
- [ ] Modify src/graph.py to accept checkpointer and add interrupt_before
- [ ] Create src/api.py with FastAPI endpoints for workflow management
- [ ] Create static/index.html with minimal web UI
- [ ] Add --web flag to main.py to start uvicorn server