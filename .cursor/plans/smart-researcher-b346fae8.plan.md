<!-- b346fae8-369d-433a-a139-33fd972bef7f fff044c5-7880-4864-883f-f26b1f35d8cc -->
# Smart Query Generation for Researcher Agent

## Problem

The researcher currently passes raw topic text directly to Perplexity (e.g., "The impact of AI on journalism in the 21st century"), which yields poor search results. Search engines work best with concise, keyword-focused queries.

## Solution

Add an LLM-powered query decomposition step that generates 3-5 targeted search queries before searching, then aggregates results from all queries.

## Changes

### 1. Add Query Generation Function

In [`src/agents/researcher.py`](src/agents/researcher.py), add a new function `generate_search_queries()` that:

- Takes the topic, optional angle, and optional feedback
- Prompts the LLM to generate 3-5 focused, keyword-based queries (3-8 words each)
- Returns a JSON array of query strings
- Falls back to the original topic if JSON parsing fails

### 2. Modify `researcher_node` Flow

Update the existing node to:

1. Call `generate_search_queries()` after gathering the angle from the user
2. Loop through each generated query, calling `search_perplexity()` for each
3. Aggregate all results before compiling the brief

### 3. Add Terminal Visibility

Use existing logger utilities to display:

- The generated queries list after decomposition (using `print_agent_step`)
- Each individual query as it's being searched

Example output:

```
[Researcher] Generated search queries
  • AI journalism automation statistics 2024
  • newsroom AI tools case studies  
  • journalists AI job displacement research

[Researcher] Searching
  Query: `AI journalism automation statistics 2024`
```

## Key Code Pattern

```python
# Generate queries via LLM
queries = generate_search_queries(llm, topic, angle, research_feedback)
print_agent_step("Researcher", "Generated search queries", 
                 content="\n".join(f"• {q}" for q in queries))

# Search each query and aggregate
all_results = []
for query in queries:
    print_agent_step("Researcher", "Searching", content=f"**Query:** `{query}`")
    results = search_perplexity(query)
    all_results.extend(results)
```

### To-dos

- [ ] Add generate_search_queries() function with LLM prompt and JSON parsing
- [ ] Modify researcher_node to use multi-query flow with aggregated results
- [ ] Add print_agent_step calls to display generated queries in terminal