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
from src.tools.human import confirm_handoff
from src.utils.logger import print_handoff

def should_continue_from_researcher(state: AgentState):
    """
    Conditional edge logic for Researcher -> Writer.
    Uses human input to validate the research brief.
    """
    # This function is called AFTER the researcher node finishes.
    # We can perform the human validation here or in the node.
    # For cleaner graph logic, doing it here allows us to route back.

    brief = state["research_brief"]
    approved = confirm_handoff(brief, "Researcher")

    if approved:
        print_handoff("Researcher", "Writer")
        return "writer"
    else:
        # In a real app, we'd capture feedback here to pass back.
        # For now, we just route back to researcher.
        print_handoff("Human", "Researcher")
        return "researcher"

def should_continue_from_editor(state: AgentState):
    """
    Conditional edge logic for Editor.
    Routes either to END (approved) or back to Writer (revision).
    """
    status = state["status"]

    if status == "approved":
        print_handoff("Editor", "Publisher")
        return END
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
    workflow.add_node("writer", writer_node)
    workflow.add_node("editor", editor_node)

    # 2. Define Edges
    workflow.set_entry_point("researcher")

    # Researcher -> (Human Check) -> Writer OR Researcher
    workflow.add_conditional_edges(
        "researcher",
        should_continue_from_researcher,
        {
            "writer": "writer",
            "researcher": "researcher"
        }
    )

    # Writer -> Editor
    workflow.add_edge("writer", "editor")

    # Editor -> (Logic Check) -> END OR Writer
    workflow.add_conditional_edges(
        "editor",
        should_continue_from_editor,
        {
            END: END,
            "writer": "writer"
        }
    )

    # 3. Compile
    return workflow.compile()

