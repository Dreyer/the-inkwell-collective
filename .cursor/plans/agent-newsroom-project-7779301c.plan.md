<!-- 7779301c-a41a-40cf-baa6-b9ad71ac331e ab67d8ee-9a45-4faf-878e-4bf7fba85432 -->
# The Inkwell Collective: Multi-Agent LangGraph Project

## Project Summary

A whimsically-named Python project demonstrating multi-agent collaboration using LangGraph. Three agents (Researcher, Writer, Editor) work together as a creative collective to produce polished content from a user-provided topic, with full terminal visualization and human-in-the-loop checkpoints.

## Code Documentation Philosophy

All code includes extensive inline comments serving as a **teaching aide**:

- **WHY comments**: Explain the reasoning behind design decisions
- **WHAT comments**: Describe what each section/function does
- **HOW comments**: Clarify non-obvious implementation details
- **LEARN comments**: Highlight key LangGraph/LangChain concepts
- Each file begins with a docstring explaining its role in the system

## Tech Stack

- **Runtime**: Python 3.11+ (managed via ASDF)
- **Dependencies**: Poetry for specification, UV for fast installation
- **Framework**: LangGraph + LangChain
- **LLM**: OpenAI API (gpt-4o-mini)
- **Search**: Perplexity API for web research
- **UI**: Rich library for terminal visualization

---

## Phase 1: Project Scaffolding

### 1.1 Initialize Project Structure

Create the base directory structure:

```
agent_newsroom/
├── .python-version
├── .tool-versions
├── pyproject.toml
├── .env.example
├── .gitignore
├── README.md
├── main.py
├── docs/
│   ├── DEVELOPMENT.md
│   ├── ARCHITECTURE.md
│   └── EXTEND.md
└── src/
    ├── __init__.py
    ├── state.py
    ├── graph.py
    ├── llm.py
    ├── utils/
    │   ├── __init__.py
    │   └── logger.py
    ├── tools/
    │   ├── __init__.py
    │   ├── human.py
    │   └── search.py
    └── agents/
        ├── __init__.py
        ├── researcher.py
        ├── writer.py
        └── editor.py
```

### 1.2 Configure Dependencies

`pyproject.toml` with:

- langchain, langchain-openai, langgraph
- pydantic, python-dotenv
- rich (for terminal UI)
- httpx (for Perplexity API)

---

## Phase 2: Core Infrastructure

### 2.1 State Schema (`src/state.py`)

Define the shared `AgentState` TypedDict:

- `topic`: User input
- `research_notes`: List of facts from Researcher
- `research_brief`: Compiled summary for Writer
- `draft`: Current article draft
- `critique`: Editor feedback
- `revision_count`: Loop safety counter
- `status`: Current workflow stage

### 2.2 LLM Configuration (`src/llm.py`)

- Load OpenAI API key from environment
- Factory function `get_llm()` returning configured ChatOpenAI instance

### 2.3 Rich Logger (`src/utils/logger.py`)

- `print_agent_step()`: Colored panels per agent
- `print_handoff()`: Transition markers between agents
- `print_thinking()`: Streaming thought display
- Color scheme: Researcher=cyan, Writer=yellow, Editor=magenta

---

## Phase 3: Tools Implementation

### 3.1 Human Interaction Tool (`src/tools/human.py`)

- `ask_human(question)`: Prompts user via terminal input
- `confirm_handoff(brief)`: Displays research brief, asks for approval
- Returns user response to calling agent

### 3.2 Perplexity Search Tool (`src/tools/search.py`)

- `search_perplexity(query)`: HTTP call to Perplexity API
- Returns structured results with citations
- Graceful fallback if API unavailable

---

## Phase 4: Agent Implementation

### 4.1 Researcher Agent (`src/agents/researcher.py`)

**Tools**: `ask_human`, `search_perplexity`

**Workflow**:

1. Receive topic from state
2. Ask human for specific angle/focus
3. Search Perplexity for supporting facts
4. Compile research brief
5. Display brief and request human approval
6. On approval: update state, handoff to Writer
7. On rejection: loop back with feedback

### 4.2 Writer Agent (`src/agents/writer.py`)

**Input**: `research_brief`, `critique` (if revision)

**Workflow**:

1. Read research brief
2. If critique exists: address specific feedback
3. Generate/revise draft
4. Display draft in terminal
5. Handoff to Editor

### 4.3 Editor Agent (`src/agents/editor.py`)

**Input**: `draft`, `revision_count`

**Workflow**:

1. Evaluate draft against criteria (length, structure, sources)
2. If pass OR revision_count >= 3: Approve and finish
3. If fail: Generate specific critique, increment counter, return to Writer

---

## Phase 5: Graph Wiring (`src/graph.py`)

### 5.1 Node Registration

- Register all three agents as nodes
- Register human confirmation as interrupt point

### 5.2 Edge Definition

```
START -> researcher
researcher -> (conditional: approved?) -> writer
researcher -> (loop: not approved) -> researcher
writer -> editor
editor -> (conditional: approved?) -> END
editor -> (loop: needs revision) -> writer
```

### 5.3 Compile Graph

- Create StateGraph with AgentState
- Set entry point and finish point
- Compile with checkpointer for state persistence

---

## Phase 6: Entry Point (`main.py`)

- CLI argument parsing for topic input
- Load environment variables
- Initialize and invoke graph
- Handle keyboard interrupts gracefully
- Display final published article

---

## Phase 7: Documentation

### 7.1 README.md

- Project overview and features
- Quick start instructions
- Links to detailed docs

### 7.2 docs/DEVELOPMENT.md

- ASDF setup for Python version
- Poetry + UV installation steps
- Environment variable configuration
- Running and testing locally

### 7.3 docs/ARCHITECTURE.md

- State schema explanation
- Agent responsibilities
- Graph flow diagram (Mermaid)
- Conditional logic explanation

### 7.4 docs/EXTEND.md

- Adding new agents
- Adding new tools
- Swapping LLM providers
- Customizing the workflow

---

## Deliverables Checklist

- [ ] Working multi-agent system with 3 agents
- [ ] Human-in-the-loop at Researcher handoff
- [ ] Perplexity integration for web search
- [ ] Rich terminal visualization with colored panels
- [ ] Writer/Editor revision loop (max 3 iterations)
- [ ] Complete documentation suite
- [ ] Well-commented code throughout

### To-dos

- [ ] Create project structure, pyproject.toml, .env.example, .gitignore
- [ ] Define AgentState TypedDict in src/state.py
- [ ] Create LLM factory in src/llm.py with OpenAI configuration
- [ ] Implement Rich-based logger in src/utils/logger.py
- [ ] Build human interaction tools (ask_human, confirm_handoff)
- [ ] Build Perplexity search tool with fallback
- [ ] Implement Researcher agent with human approval loop
- [ ] Implement Writer agent with revision support
- [ ] Implement Editor agent with approval/critique logic
- [ ] Wire agents into LangGraph StateGraph with conditional edges
- [ ] Create main.py entry point with CLI and rich output
- [ ] Write README.md, DEVELOPMENT.md, ARCHITECTURE.md, EXTEND.md