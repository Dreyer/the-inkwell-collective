# Extending the System

## Adding a New Agent

1. **Define the Node**: Create a new file in `src/agents/` (e.g., `fact_checker.py`).
   ```python
   def fact_checker_node(state: AgentState) -> AgentState:
       # logic here
       return {"status": "checked"}
   ```

2. **Register in Graph**: Update `src/graph.py`.
   ```python
   workflow.add_node("fact_checker", fact_checker_node)
   workflow.add_edge("writer", "fact_checker")
   workflow.add_edge("fact_checker", "editor")
   ```

## Adding New Tools

1. **Create Tool Module**: Add a file in `src/tools/` (e.g., `image_gen.py`).
2. **Implement Function**: Write a standard Python function.
3. **Integrate**: Import and call the tool within an agent's node function.

## Swapping LLMs

Modify `src/llm.py` to return a different LangChain model wrapper (e.g., `ChatAnthropic`, `ChatGooglePalm`).

```python
from langchain_anthropic import ChatAnthropic

def get_llm():
    return ChatAnthropic(model="claude-3-opus-20240229")
```

