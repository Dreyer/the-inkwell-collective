# Agent Developer Guide & Codebase Context

This document is intended for AI coding assistants (LLMs) or human developers picking up this project. It captures architectural decisions, patterns, and implicit knowledge to ensure continuity.

## 🧠 Core Philosophy

1.  **Education First**: This is a teaching project. Every major function should include `LEARN:` comments explaining *why* something is done, not just *what* it does.
2.  **Explicit State**: We use a `TypedDict` (`AgentState`) for strict typing of the graph state. Avoid untyped dictionaries.
3.  **Rich UI**: Terminal output must be beautiful. Use the `src/utils/logger.py` helper functions (`print_agent_step`, `print_thinking`) instead of standard `print()`.

## 📂 Directory Structure & Responsibilities

*   `src/agents/`: Contains the logic for each node in the graph.
    *   **Pattern**: `personas.py` contains the static system prompts (as constants). Do not hardcode personas in the agent files.
*   `src/tools/`: Pure functions that interact with the outside world (APIs, Human Input).
*   `src/state.py`: The single source of truth for the data flowing through the graph.
*   `src/graph.py`: The "wiring" of the application. Defines nodes and edges.
*   `main.py`: Entry point. Handles CLI args and environment setup.

## 🏗️ Architectural Patterns

### 1. Agent Definitions
*   **Node Functions**: Each agent is a simple function `node(state) -> partial_update`.
*   **Personas**: Stored as UPPERCASE constants in `src/agents/personas.py`.
    *   *Why?* Separates prompt engineering from workflow logic.
    *   *Rule*: When adding a new agent, add its persona to `personas.py` first.

### 2. LangGraph Flow
*   **Conditional Edges**: We use conditional edges for logic checks (e.g., "Is the draft approved?").
*   **Human-in-the-loop**: Implemented via `src/tools/human.py`. Currently blocking/synchronous in the terminal.

### 3. Secrets Management
*   We use `python-dotenv`.
*   **Template**: `example.env` contains the keys needed.
*   **Git**: `.env` is gitignored. NEVER commit API keys.

## 🛠️ Common Tasks

### Adding a New Agent
1.  Define the persona in `src/agents/personas.py`.
2.  Create `src/agents/new_agent.py`.
3.  Update `src/state.py` if new state fields are needed.
4.  Register the node and edges in `src/graph.py`.

### Modifying Prompts
*   Edit `src/agents/personas.py` for personality/tone changes.
*   Edit the specific agent file for task-specific instructions (e.g., "Output JSON format").

## 📦 Dependency Management
*   **Version Control**: We use **asdf** to manage Python and Poetry versions.
    *   Always respect `.tool-versions`.
    *   Run `asdf install` to ensure you are using the correct versions.
*   **Package Management**: We use **Poetry**.
    *   `pyproject.toml` is the source of truth.
    *   If adding a package, run `poetry add <package>`.
*   **Virtual Environment**:
    *   We use a local `.venv` directory.
    *   Ensure poetry is configured to create the virtualenv in the project root: `poetry config virtualenvs.in-project true`.

## 📚 Documentation Policy

*   **Sync-Update Rule**: Any change to the codebase (logic, tools, agents) MUST be accompanied by a corresponding update to the relevant documentation:
    *   `docs/ARCHITECTURE.md` for structural changes.
    *   `docs/EXTEND.md` for new capabilities.
    *   `README.md` for feature additions or usage changes.
*   **Comments**: Ensure `LEARN:` comments are kept up to date if the logic they explain changes.

