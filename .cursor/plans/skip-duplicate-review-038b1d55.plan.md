<!-- 038b1d55-5ef9-49fd-9361-25bdce0e83e7 d6906ffa-94bc-4e92-b090-8eae716fbeee -->
# Skip Duplicate Research Brief Display

## Problem

The research brief is displayed twice in succession:

1. By `researcher_node` via `print_agent_step("Researcher", "Research brief compiled.", content=brief)` - renders Markdown nicely
2. By `review_with_feedback` in `human_review_node` - displays plain text in a panel

## Solution

Add a `show_content` parameter to the human review functions and set it to `False` when called from `human_review_node`.

## Changes

### 1. Update [src/tools/human.py](src/tools/human.py)

- Add `from rich.markdown import Markdown` import
- Add `show_content: bool = True` parameter to `confirm_handoff` and `review_with_feedback`
- Wrap content display in conditional check
- Use `Markdown(content)` for proper rendering when content is displayed

### 2. Update [src/graph.py](src/graph.py)

- Pass `show_content=False` to `review_with_feedback` in `human_review_node`
- Add LEARN comment explaining why we skip the display

### To-dos

- [ ] Add show_content parameter and Markdown rendering to human.py
- [ ] Pass show_content=False in human_review_node