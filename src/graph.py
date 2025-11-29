"""
Graph Wiring Module.

This module defines the structure of the LangGraph, connecting agents (nodes)
via edges and conditional logic. It orchestrates the flow of data.
"""

from langgraph.graph import StateGraph, END
from src.state import AgentState
from src.agents.researcher import researcher_node
from src.agents.writer import writer_node
from src.agents.editor import editor_node
from src.agents.publisher import publisher_node
from src.tools.human import confirm_handoff, review_with_feedback
from src.utils.logger import print_handoff

def human_review_node(state: AgentState) -> AgentState:
    """
    Node for human review of the research brief.
    """
    brief = state["research_brief"]
    result = review_with_feedback(brief, "Researcher")

    if result["approved"]:
        return {"research_feedback": None}
    else:
        return {"research_feedback": result["feedback"]}

def should_continue_from_human_review(state: AgentState):
    """
    Conditional edge logic for Human Review -> Writer OR Researcher.
    """
    if state.get("research_feedback"):
        print_handoff("Human", "Researcher")
        return "researcher"
    else:
        print_handoff("Researcher", "Writer")
        return "writer"

def should_continue_from_editor(state: AgentState):
    """
    Conditional edge logic for Editor.
    Routes either to Publisher (approved) or back to Writer (revision).
    """
    status = state["status"]

    if status == "approved":
        print_handoff("Editor", "Publisher")
        return "publisher"
    else:
        print_handoff("Editor", "Writer")
        return "writer"

def create_graph():
    """
    Constructs the multi-agent workflow graph.
    """
    workflow = StateGraph(AgentState)

    # 1. Register Nodes
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("human_review", human_review_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("editor", editor_node)
    workflow.add_node("publisher", publisher_node)

    # 2. Define Edges
    workflow.set_entry_point("researcher")

    # Researcher -> Human Review
    workflow.add_edge("researcher", "human_review")

    # Human Review -> Writer OR Researcher
    workflow.add_conditional_edges(
        "human_review",
        should_continue_from_human_review,
        {
            "writer": "writer",
            "researcher": "researcher"
        }
    )

    # Writer -> Editor
    workflow.add_edge("writer", "editor")

    # Editor -> (Logic Check) -> Publisher OR Writer
    workflow.add_conditional_edges(
        "editor",
        should_continue_from_editor,
        {
            "publisher": "publisher",
            "writer": "writer"
        }
    )

    # Publisher -> END
    workflow.add_edge("publisher", END)

    # 3. Compile
    return workflow.compile()
