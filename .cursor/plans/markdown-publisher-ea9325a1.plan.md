<!-- ea9325a1-b030-4e84-b3b3-63f0d17346c6 d0a11bf5-10c0-4dcb-87da-c4136863cd73 -->
# Markdown Publisher Node

## Summary

Add a publisher node to the graph that saves the approved article as a Markdown file to `./publish/` when the editor approves. Follows the existing agent pattern with persona, logger integration, and documentation.

## Implementation

### 1. Add Publisher Persona

In [src/agents/personas.py](src/agents/personas.py), add:

```python
PUBLISHER_PERSONA = """You are a "Meticulous Archivist" publisher. You take pride in 
preserving and presenting the final work. You ensure proper formatting, add metadata, 
and create a polished final document ready for the world to see."""
```

### 2. Add Publisher Color to Logger

In [src/utils/logger.py](src/utils/logger.py), add `"Publisher": "green"` to `AGENT_COLORS` dict (line 18-23).

### 3. Update State Schema

In [src/state.py](src/state.py), add:

```python
published_path: Optional[str]  # Path to the published markdown file
```

### 4. Create Publisher Agent

Create [src/agents/publisher.py](src/agents/publisher.py) following the editor.py pattern:

- Import `PUBLISHER_PERSONA` from personas
- Use `print_agent_step` and `print_thinking` from logger
- Include `LEARN:` comments explaining file I/O patterns
- Sanitize topic for filename, add timestamp
- Create `./publish/` directory if needed
- Write markdown with frontmatter (title, date, topic)
- Return `{"published_path": path, "status": "published"}`

### 5. Wire Publisher into Graph

In [src/graph.py](src/graph.py):

- Import `publisher_node`
- Register node: `workflow.add_node("publisher", publisher_node)`
- Update `should_continue_from_editor`: route to `"publisher"` instead of `END`
- Add edge: `workflow.add_edge("publisher", END)`

### 6. Update Main Display

In [main.py](main.py) (lines 79-88):

- Print published file path after the article panel
- Check for `published_path` in final state

## Documentation Updates

### Update [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

- Update mermaid diagram: `Editor -->|Approved| Publisher --> End`
- Add `published_path` to state table
- Add Publisher agent section (Role: File output, Output: Markdown file)

## Output Format

```
publish/
  └── <YYYYMMDD-HHMMSS>-<sanitized-topic>.md
```

Markdown file structure:

```markdown
---
title: <Topic>
date: <ISO timestamp>
---

# <Topic>

<Article content>
```

### To-dos

- [ ] Create src/agents/publisher.py with publisher_node function
- [ ] Add published_path field to AgentState in src/state.py
- [ ] Register publisher node and update edges in src/graph.py
- [ ] Display published file path in main.py output