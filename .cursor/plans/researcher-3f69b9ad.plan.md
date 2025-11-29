<!-- 3f69b9ad-59bf-4bb2-bf32-21989021d994 6c367f35-a1a7-4e1e-8e71-def52af96844 -->
# Researcher Transparency and Feedback Loop

## Summary

Enhance the researcher workflow with two improvements:

1. Display Perplexity search queries prominently in the terminal UI
2. Replace the simple approve/reject flow with approve-or-feedback, where feedback is passed back to the researcher for adjustments

## Files to Modify

### 1. State Schema - [src/state.py](src/state.py)

Add a new field to capture user feedback when the research brief is rejected:

```python
research_feedback: Optional[str]  # Add after critique field
```

### 2. Human Tools - [src/tools/human.py](src/tools/human.py)

Add a new `review_with_feedback` function that returns both approval status and optional feedback:

```python
def review_with_feedback(content: str, agent_name: str = "Researcher") -> dict:
    """Returns {"approved": bool, "feedback": str | None}"""
    # Display content in panel
    # Ask for approval
    # If rejected, prompt for feedback
    # Return structured result
```

### 3. Researcher Agent - [src/agents/researcher.py](src/agents/researcher.py)

Two changes:

**A. Enhanced Query Transparency** (line ~42): Replace `print_thinking` with `print_agent_step` to make the search query more visible:

```python
print_agent_step("Researcher", "Running Perplexity Search", content=f"**Query:** `{search_query}`")
```

**B. Handle Feedback Loop** (lines ~29-39): Check for `research_feedback` in state and incorporate it into the search query:

```python
research_feedback = state.get("research_feedback")

if research_feedback:
    # User rejected previous brief - adjust based on feedback
    search_query = f"{topic} {research_feedback}"
elif not state.get("research_notes"):
    # First run - ask for angle
    ...
```

Also add feedback context to the LLM prompt when re-compiling the brief.

### 4. Graph Wiring - [src/graph.py](src/graph.py)

Update `should_continue_from_researcher` (lines 16-35) to:

- Import and use `review_with_feedback` instead of `confirm_handoff`
- Return a state update with `research_feedback` when rejected
```python
from src.tools.human import review_with_feedback

def should_continue_from_researcher(state: AgentState):
    brief = state["research_brief"]
    result = review_with_feedback(brief, "Researcher")
    
    if result["approved"]:
        print_handoff("Researcher", "Writer")
        return "writer"
    else:
        # Store feedback in state for researcher to use
        state["research_feedback"] = result["feedback"]
        print_handoff("Human", "Researcher")
        return "researcher"
```


Note: Since conditional edge functions cannot directly modify state, we need to either:

- **Option A**: Move the human review into a dedicated node that can return state updates
- **Option B**: Keep the pattern but use a workaround (mutating state dict directly - not recommended)

**Recommended: Option A** - Add a `human_review` node between researcher and writer that handles the review and properly updates state.

## Recommended Graph Structure (Option A)

```
researcher -> human_review -> (conditional) -> writer OR researcher
```

This requires:

1. New `human_review_node` function in `graph.py` that calls `review_with_feedback` and returns state updates
2. Change edges: `researcher -> human_review`, then conditional from `human_review`

### To-dos

- [ ] Add research_feedback field to AgentState in src/state.py
- [ ] Add review_with_feedback function to src/tools/human.py
- [ ] Enhance search query visibility in researcher.py using print_agent_step
- [ ] Handle research_feedback in researcher.py to adjust search and prompt
- [ ] Add human_review node and update edges in src/graph.py