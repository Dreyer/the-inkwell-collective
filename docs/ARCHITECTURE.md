# Architecture

The Inkwell Collective uses **LangGraph** to orchestrate a stateful workflow between agents.

## The Graph

The workflow is a directed cyclic graph (DCG) with the following flow:

```mermaid
graph TD
    Start --> Researcher
    Researcher -->|Wait for Input| HumanCheck{Human Approved?}
    HumanCheck -->|No| Researcher
    HumanCheck -->|Yes| Writer
    Writer --> Editor
    Editor -->|Needs Revision| Writer
    Editor -->|Approved| End
```

## Shared State (`AgentState`)

All agents share a single state object (TypedDict) that evolves as the workflow progresses:

| Field | Type | Description |
|-------|------|-------------|
| `topic` | `str` | The user's input topic. |
| `research_notes` | `List[str]` | Raw facts collected by the Researcher. |
| `research_brief` | `str` | A synthesized summary of the research. |
| `draft` | `str` | The current article text. |
| `critique` | `str` | Feedback from the Editor (if any). |
| `revision_count` | `int` | Tracks loops to prevent infinite cycles (Max 3). |
| `status` | `str` | Current step (e.g., "researching", "approved"). |

## Agents

### 1. Researcher
- **Role**: Information gathering.
- **Tools**: Perplexity API, Human Input.
- **Output**: Populates `research_notes` and `research_brief`.

### 2. Writer
- **Role**: Content creation.
- **Input**: `research_brief` and `critique`.
- **Output**: Populates or updates `draft`.

### 3. Editor
- **Role**: Quality assurance.
- **Logic**: Uses an LLM to evaluate the draft against set criteria.
- **Output**: Updates `status` to "approved" or "revision_requested" and sets `critique`.

## Persistence
Currently, the graph runs in-memory. For production, LangGraph supports persistent checkpointers (e.g., SQLite, Postgres) to resume workflows after long pauses or server restarts.

