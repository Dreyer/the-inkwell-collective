"""
Editor Agent Module.

The Editor is responsible for quality control. It reviews the draft, provides feedback,
and decides whether the article is ready for publication.
"""

from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
from src.state import AgentState
from src.llm import get_llm
from src.utils.logger import print_agent_step, print_thinking
from src.agents.personas import EDITOR_PERSONA

class EditorEvaluation(BaseModel):
    """Structured output for the Editor's evaluation."""
    is_approved: bool = Field(description="Whether the draft is approved for publication.")
    critique: str = Field(description="Specific feedback for improvement if not approved, or praise if approved.")

def editor_node(state: AgentState) -> AgentState:
    """
    The Editor agent node.

    1. Reviews the draft.
    2. Decides if it needs revision.
    3. Provides critique.
    """
    print_agent_step("Editor", "Reviewing draft...")

    draft = state["draft"]
    revision_count = state.get("revision_count", 0)

    # LEARN: Max revision check prevents infinite loops
    if revision_count >= 3:
        print_thinking("Editor", "Max revisions reached. Approving to move forward.")
        return {
            "critique": None,
            "status": "approved",
            "revision_count": revision_count
        }

    llm = get_llm(temperature=0.2) # Low temperature for critical analysis
    structured_llm = llm.with_structured_output(EditorEvaluation)

    print_thinking("Editor", "Analyzing structure, tone, and clarity.")

    prompt = f"""
    {EDITOR_PERSONA}

    Review the following draft.

    Draft:
    {draft}

    Criteria:
    1. Is the content engaging and clear?
    2. Is the structure logical?
    3. Are there any obvious errors?

    If it meets the criteria, approve it.
    If not, provide specific, actionable feedback for the Writer.
    """

    evaluation: EditorEvaluation = structured_llm.invoke([HumanMessage(content=prompt)])

    if evaluation.is_approved:
        print_agent_step("Editor", "Draft approved!", content=evaluation.critique)
        return {
            "critique": None,
            "status": "approved",
            "revision_count": revision_count
        }
    else:
        print_agent_step("Editor", "Changes requested.", content=evaluation.critique)
        return {
            "critique": evaluation.critique,
            "status": "revision_requested",
            "revision_count": revision_count + 1
        }

