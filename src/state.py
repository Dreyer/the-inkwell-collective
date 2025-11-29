"""
State schema definition for the multi-agent newsroom.

This module defines the shared state that is passed between agents in the LangGraph.
"""

from typing import TypedDict, List, Optional

class AgentState(TypedDict):
    """
    Shared state for the newsroom workflow.

    Attributes:
        topic (str): The initial topic provided by the user.
        research_notes (List[str]): Collected facts and findings from the Researcher.
        research_brief (str): A compiled summary of research for the Writer.
        draft (str): The current article draft produced by the Writer.
        critique (str): Feedback from the Editor on the current draft.
        revision_count (int): Counter to track revision cycles and prevent infinite loops.
        status (str): The current stage of the workflow (e.g., "researching", "writing", "editing").
    """
    topic: str
    research_notes: List[str]
    research_brief: str
    draft: str
    critique: Optional[str]
    research_feedback: Optional[str]
    revision_count: int
    status: str
    published_path: Optional[str]
    past_learnings: List[str]

