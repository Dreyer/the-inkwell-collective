# Development Guide

## Environment Setup

We strictly enforce versions using **asdf** and manage dependencies with **Poetry**.

### 1. Prerequisites
Ensure you have `asdf` installed.
```bash
asdf --version
```

### 2. Install Python & Poetry
Use the versions specified in `.tool-versions`:
```bash
asdf install
```

### 3. Configure & Install Dependencies
This project is configured to install the virtual environment in `.venv` (via `poetry.toml`).

```bash
poetry install
```

### 4. Activate Environment
You can activate the virtual environment created in `.venv`:
```bash
source .venv/bin/activate
```

### 5. Environment Variables
The application requires an OpenAI API key. Perplexity is optional but recommended for real web search.

Create a `.env` file in the root directory (copy from `example.env`):
```ini
OPENAI_API_KEY=sk-your-key-here
PERPLEXITY_API_KEY=pplx-your-key-here
```

## Running Locally

Run the application via the configured script:
```bash
poetry run newsroom
# OR with a topic
poetry run newsroom "The Future of AI"
```

Or via Python directly:
```bash
poetry run python main.py
```

Or spawn a shell:
```bash
poetry shell
newsroom
```

## Code Structure

- `src/agents/`: Contains the logic for Researcher, Writer, and Editor.
- `src/tools/`: External integrations (Search, Human input).
- `src/state.py`: Defines the data structure passed between agents.
- `src/graph.py`: Wires the agents together using LangGraph.
- `main.py`: The entry point.

## Testing
To run tests (if implemented):
```bash
poetry run pytest
```

