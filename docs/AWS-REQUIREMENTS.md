# AWS Deployment Requirements

This document outlines what changes are required to deploy the Inkwell Collective on AWS, and the recommended approach using a Web UI.

## Current Architecture Limitations

The application currently runs as a terminal-based CLI with several characteristics that prevent cloud deployment:

### 1. Blocking Human-in-the-Loop

The `src/tools/human.py` module uses synchronous terminal prompts via Rich:

```python
approved = Confirm.ask(f"Do you approve this {agent_name} output?")
```

This blocks the entire process waiting for terminal input, which is incompatible with:
- AWS Lambda (no stdin)
- Container deployments (no interactive terminal)
- Multi-user scenarios (single blocking thread)

### 2. File-Based Storage

| Component | Current Location | Problem |
|-----------|------------------|---------|
| Agent Memory | `data/writer_memory.json` | Lost on container restart, no multi-instance support |
| Published Articles | `./publish/*.md` | Ephemeral filesystem in Lambda/containers |

### 3. In-Memory Workflow State

From `docs/ARCHITECTURE.md`:
> Currently, the graph runs in-memory. For production, LangGraph supports persistent checkpointers.

Without persistence, workflows cannot:
- Survive server restarts
- Pause for hours/days awaiting human input
- Scale across multiple instances

### 4. Secrets in `.env` File

The application loads secrets from a local `.env` file, which is not suitable for production. AWS provides:
- **Secrets Manager** for API keys
- **Parameter Store** for configuration

### 5. CLI Entry Point

`main.py` expects command-line arguments and terminal I/O, incompatible with HTTP-triggered or event-driven architectures.

---

## Recommended Solution: Web UI

Converting to a Web UI solves all deployment blockers while improving usability.

### Target Architecture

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

### How It Solves Each Problem

| Problem | Solution |
|---------|----------|
| Blocking human input | Workflow pauses via LangGraph interrupt; resumes on HTTP callback |
| File-based memory | SQLite initially; migrates to DynamoDB/S3 for production |
| In-memory state | LangGraph `SqliteSaver` checkpointer persists workflow state |
| Secrets in `.env` | Works locally; use AWS Secrets Manager in production |
| CLI entry point | FastAPI provides HTTP endpoints; serves static HTML |

---

## Implementation Plan

### Files to Create

| File | Purpose |
|------|---------|
| `src/api.py` | FastAPI application with workflow management endpoints |
| `static/index.html` | Minimal web UI (vanilla HTML/JS) |

### Files to Modify

| File | Changes |
|------|---------|
| `src/graph.py` | Accept checkpointer parameter; add `interrupt_before=["human_review"]` |
| `src/state.py` | Add `workflow_id: Optional[str]` field |
| `pyproject.toml` | Add `fastapi`, `uvicorn`, `langgraph-checkpoint-sqlite` |
| `main.py` | Add `--web` flag to start uvicorn server |

### API Endpoints

```
POST /api/workflows
  Request:  { "topic": "AI in healthcare" }
  Response: { "workflow_id": "abc-123", "status": "running" }

GET /api/workflows/{workflow_id}
  Response: {
    "workflow_id": "abc-123",
    "status": "awaiting_approval",
    "current_agent": "Researcher",
    "pending_content": "...",
    "draft": "...",
    "revision_count": 0
  }

POST /api/workflows/{workflow_id}/review
  Request:  { "approved": false, "feedback": "Add more sources" }
  Response: { "status": "resumed" }
```

### Workflow State Machine

```
START → researcher → [INTERRUPT] → human_review → writer → editor
                          ↑              │              │
                          │              ↓              ↓
                   (feedback loop)    writer ←── (revision)
                                         │
                                         ▼
                                     publisher → END
```

The workflow pauses at the `human_review` node using LangGraph's interrupt feature. The API:
1. Detects paused state via checkpointer
2. Returns `awaiting_approval` status with content to review
3. On POST to `/review`, resumes workflow with approval/feedback

---

## AWS Deployment Options

Once the Web UI is implemented, several AWS deployment patterns become viable:

### Option A: ECS/Fargate (Recommended for MVP)

```
┌─────────────────────────────────────────────────────────┐
│                    Application Load Balancer            │
└─────────────────────────┬───────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    ECS Fargate Service                  │
│              (FastAPI + LangGraph + SQLite)             │
└─────────────────────────┬───────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    EFS (Elastic File System)            │
│              (SQLite database, published files)         │
└─────────────────────────────────────────────────────────┘
```

**Pros**: Simple, single container, persistent storage via EFS
**Cons**: Single instance limits scale

### Option B: Lambda + Step Functions (Production Scale)

```
┌─────────────────────────────────────────────────────────┐
│                      API Gateway                         │
└─────────────────────────┬───────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    Step Functions                        │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐         │
│  │ Researcher │→ │Human Task  │→ │   Writer   │→ ...    │
│  │  (Lambda)  │  │ (callback) │  │  (Lambda)  │         │
│  └────────────┘  └────────────┘  └────────────┘         │
└─────────────────────────┬───────────────────────────────┘
                          ▼
        ┌─────────────────┴─────────────────┐
        ▼                                   ▼
┌───────────────────┐             ┌───────────────────┐
│     DynamoDB      │             │        S3         │
│  (State, Memory)  │             │ (Published files) │
└───────────────────┘             └───────────────────┘
```

**Pros**: Serverless, scales infinitely, built-in human approval tasks
**Cons**: More complex, requires refactoring agents into discrete Lambdas

---

## Migration Path

### Phase 1: Web UI (Local Development)
1. Add FastAPI backend with SQLite checkpointer
2. Create minimal HTML/JS frontend
3. Test locally with `python main.py --web`

### Phase 2: Containerization
1. Create `Dockerfile`
2. Test with Docker Compose locally
3. Push to Amazon ECR

### Phase 3: AWS Deployment (ECS)
1. Deploy ECS Fargate service
2. Attach EFS for SQLite persistence
3. Configure ALB with HTTPS
4. Move secrets to AWS Secrets Manager

### Phase 4: Production Hardening (Optional)
1. Replace SQLite with PostgreSQL (RDS)
2. Replace file storage with S3
3. Add CloudWatch logging/monitoring
4. Consider Step Functions for scale

---

## Dependencies to Add

```toml
# pyproject.toml additions
fastapi = "^0.115.0"
uvicorn = "^0.32.0"
langgraph-checkpoint-sqlite = "^2.0.0"
```

---

## Running the Web UI

After implementation:

```bash
# Start web server
python main.py --web

# Or with uvicorn directly
uvicorn src.api:app --reload --port 8000
```

Then open `http://localhost:8000` in your browser.

---

## Checklist

- [ ] Add FastAPI, uvicorn, and langgraph-checkpoint-sqlite to `pyproject.toml`
- [ ] Add `workflow_id` field to `AgentState` in `src/state.py`
- [ ] Modify `src/graph.py` to accept checkpointer and add `interrupt_before`
- [ ] Create `src/api.py` with FastAPI endpoints for workflow management
- [ ] Create `static/index.html` with minimal web UI
- [ ] Add `--web` flag to `main.py` to start uvicorn server
- [ ] Create `Dockerfile` for containerization
- [ ] Document environment variables for AWS deployment

