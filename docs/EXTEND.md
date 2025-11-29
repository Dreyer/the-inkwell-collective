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

## Adding Memory to Agents

To give an agent long-term memory:

1.  **Initialize MemoryManager**: Inside the node function, point to a specific JSON file.
    ```python
    from src.memory import MemoryManager

    memory = MemoryManager(file_path="data/my_agent_memory.json")
    past_lessons = memory.get_memories(category="my_category")
    ```

2.  **Inject into Prompt**: Add `past_lessons` to the prompt string.

3.  **Save Feedback**: Use `learn_from_feedback` when a critique occurs.
    ```python
    from src.memory import learn_from_feedback

    if critique:
        learn_from_feedback(critique, source="editor", memory_file="data/my_agent_memory.json")
    ```

## Swapping LLMs

Modify `src/llm.py` to return a different LangChain model wrapper (e.g., `ChatAnthropic`, `ChatGooglePalm`).

```python
from langchain_anthropic import ChatAnthropic

def get_llm():
    return ChatAnthropic(model="claude-3-opus-20240229")
```

