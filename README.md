# The Inkwell Collective

A multi-agent creative writing system powered by [LangGraph](https://github.com/langchain-ai/langgraph).

This project demonstrates how multiple AI agents—a **Researcher**, a **Writer**, and an **Editor**—can collaborate to produce high-quality content with human oversight.

## 🌟 Features

- **Multi-Agent Collaboration**: Three specialized agents working in a directed graph.
- **Human-in-the-Loop**: You (the human) approve the research direction before writing begins.
- **Iterative Refinement**: The Editor reviews drafts and requests revisions from the Writer.
- **Agent Memory**: Agents "learn" from feedback over time, persisting lessons to JSON files to improve future performance.
- **Rich Terminal UI**: Beautiful, color-coded output for real-time visibility into agent actions.
- **Web Research**: Integrated with Perplexity API for up-to-date information (with graceful fallback).

## 🚀 Quick Start

1. **Prerequisites**: Python 3.11+

2. **Install Dependencies**:
   ```bash
   pip install poetry
   poetry install
   ```

3. **Configure Environment**:
   Copy `example.env` to `.env` and add your API keys:
   ```bash
   cp example.env .env
   # Edit .env with your OPENAI_API_KEY (required) and PERPLEXITY_API_KEY (optional)
   ```

4. **Run the Newsroom**:
   ```bash
   poetry run newsroom
   # OR
   poetry run newsroom "The Future of Space Travel"
   ```

## 📚 Documentation

- [Development Guide](docs/DEVELOPMENT.md): Setup, testing, and local dev workflow.
- [Architecture](docs/ARCHITECTURE.md): How the agents, state, and graph are wired.
- [Extension Guide](docs/EXTEND.md): How to add new agents or tools.

## 🧩 How It Works

1. **Researcher**: Scours the web for facts about your topic and proposes a brief.
2. **Human (You)**: Reviews the brief. If you approve, it goes to the Writer. If not, the Researcher tries again.
3. **Writer**: Drafts an article based on the approved brief.
4. **Editor**: Critiques the draft. If it needs work, it's sent back to the Writer. If it's good, it's published!

## License

MIT

