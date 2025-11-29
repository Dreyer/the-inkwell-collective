"""
Writer Agent Module.

The Writer is responsible for taking the research brief and crafting a narrative.
It also handles revisions based on feedback from the Editor.
"""

from langchain_core.messages import HumanMessage
from src.state import AgentState
from src.llm import get_llm
from src.utils.logger import print_agent_step, print_thinking
from src.agents.personas import WRITER_PERSONA

def writer_node(state: AgentState) -> AgentState:
    """
    The Writer agent node.

    1. Reads research brief.
    2. Writes or revises the article.
    """
    brief = state["research_brief"]
    critique = state.get("critique")
    topic = state["topic"]

    llm = get_llm(temperature=0.8) # Higher temperature for creativity

    if critique:
        print_agent_step("Writer", "Revising draft based on critique...")
        print_thinking("Writer", f"Addressing feedback: {critique}")
        prompt = f"""
        {WRITER_PERSONA}

        You previously wrote a draft about '{topic}'.

        Research Brief:
        {brief}

        Previous Draft:
        {state.get('draft', 'N/A')}

        Editor's Critique:
        {critique}

        Please rewrite the article to address the critique while maintaining the facts from the brief.
        """
    else:
        print_agent_step("Writer", "Drafting initial article...")
        print_thinking("Writer", "Synthesizing research into a narrative.")
        prompt = f"""
        {WRITER_PERSONA}

        Write an engaging article about '{topic}'.

        Research Brief:
        {brief}

        Requirements:
        - Use a journalistic style.
        - Be engaging and informative.
        - Use markdown formatting.
        """

    response = llm.invoke([HumanMessage(content=prompt)])
    draft = response.content

    print_agent_step("Writer", "Draft completed.", content=draft)

    return {
        "draft": draft,
        "status": "written"
    }

