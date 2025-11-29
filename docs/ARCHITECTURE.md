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
    Editor -->|Approved| Publisher
    Publisher --> End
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
| `published_path` | `str` | Path to the final published markdown file. |
| `past_learnings` | `List[str]` | Accumulated lessons/feedback for the agent to recall. |

## Memory System

The system implements a **Recall-Act-Learn** loop to allow agents to improve over time.

- **Storage**: JSON files in the `data/` directory (e.g., `data/writer_memory.json`).
- **Manager**: `src/memory.py` handles reading/writing.
- **Process**:
    1. **Recall**: Agents load relevant memories (e.g., "writing_style") at the start of their node.
    2. **Act**: Memories are injected into the LLM prompt as context/rules.
    3. **Learn**: Feedback (from Editor or Human) is captured and saved back to the JSON store for future runs.

## Agents

### 1. Researcher
- **Role**: Information gathering.
- **Tools**: Perplexity API, Human Input.
- **Output**: Populates `research_notes` and `research_brief`.

### 2. Writer
- **Role**: Content creation.
- **Input**: `research_brief`, `critique`, and `past_learnings` (from memory).
- **Output**: Populates or updates `draft`.
- **Memory**: Uses `data/writer_memory.json` to store and recall writing style preferences.

### 3. Editor
- **Role**: Quality assurance.
- **Logic**: Uses an LLM to evaluate the draft against set criteria.
- **Output**: Updates `status` to "approved" or "revision_requested" and sets `critique`.

### 4. Publisher
- **Role**: Final output generation.
- **Logic**: Formats the approved draft into a Markdown file with frontmatter.
- **Output**: Saves file to `./publish/` directory and updates `published_path`.

## Persistence
Currently, the graph runs in-memory. For production, LangGraph supports persistent checkpointers (e.g., SQLite, Postgres) to resume workflows after long pauses or server restarts.

