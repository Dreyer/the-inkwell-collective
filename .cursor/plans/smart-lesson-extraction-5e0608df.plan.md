<!-- 5e0608df-2f61-4b1d-a1c0-23295719dddc f09244a2-5c76-4be6-9cb7-e0c18b42703b -->
# Smart Lesson Extraction from Editor Feedback

## Problem

Currently, `learn_from_feedback()` in [src/memory.py](src/memory.py) stores raw editor critiques verbatim. These blobs are context-specific and not reusable across writing tasks.

## Solution

Create a new `src/learning.py` module that uses an LLM to extract generalizable, categorized lessons. Keep `MemoryManager` as a pure storage layer.

---

## File Changes

### 1. Create `src/learning.py` (new file)

A configurable lesson extraction module with:

```python
class CategorizedLesson(BaseModel):
    category: str
    lesson: str

class ExtractedLessons(BaseModel):
    lessons: List[CategorizedLesson]

def extract_lessons(
    feedback: str,
    categories: dict[str, str],  # Caller provides valid categories
    existing_lessons: List[str], # For deduplication
    domain_context: str,         # e.g., "article writing"
) -> List[CategorizedLesson]:
    """Uses LLM to extract atomic, generalizable lessons."""
    # Prompt instructs LLM to:
    # - Extract only generalizable rules (not context-specific)
    # - Categorize into provided categories
    # - Skip lessons similar to existing ones
    # - Keep each lesson to max 15 words
```

### 2. Modify `src/memory.py`

Remove the `learn_from_feedback()` function (lines 91-99). It will be replaced by the logic in `src/learning.py`. The `MemoryManager` class stays unchanged.

### 3. Modify `src/agents/writer.py`

- Define writer-specific categories as a constant:
  ```python
  WRITER_LESSON_CATEGORIES = {
      "hook": "Opening lines, grabbing attention",
      "structure": "Organization, flow, transitions",
      "clarity": "Conciseness, jargon, readability",
      "evidence": "Examples, metrics, specificity",
      "conclusion": "Endings, calls to action",
  }
  ```

- Replace line 35 call to `learn_from_feedback()` with:
  ```python
  from src.learning import extract_lessons
  
  lessons = extract_lessons(
      feedback=critique,
      categories=WRITER_LESSON_CATEGORIES,
      existing_lessons=past_learnings,
      domain_context="article writing",
  )
  for lesson in lessons:
      memory.add_memory(
          category=lesson.category,
          content=lesson.lesson,
          source="editor_critique"
      )
  ```

- Update line 28 to retrieve all categories (not just "writing_style"):
  ```python
  past_learnings = memory.get_memories()  # Remove category filter
  ```


### 4. Clean up `data/writer_memory.json`

Remove the existing raw critique entries to start fresh with properly extracted lessons.

---

## Expected Result

After an editor critique, instead of storing:

```json
{"category": "writing_style", "content": "The draft has potential but suffers from several issues... [500 word blob]"}
```

The system stores:

```json
{"category": "hook", "content": "Lead with a question, not background context."}
{"category": "structure", "content": "Add transition sentences between major sections."}
{"category": "clarity", "content": "Avoid repeating key terms; use synonyms."}
```

### To-dos

- [ ] Create src/learning.py with extract_lessons() function and Pydantic models
- [ ] Remove learn_from_feedback() from src/memory.py
- [ ] Add WRITER_LESSON_CATEGORIES and integrate extract_lessons() in writer.py
- [ ] Clear raw critique entries from data/writer_memory.json