"""
Researcher Agent Module.

The Researcher is responsible for gathering information on the user's topic.
It uses web search and human interaction to refine the research focus.
"""

from langchain_core.messages import SystemMessage, HumanMessage
from src.state import AgentState
from src.llm import get_llm
from src.tools.search import search_perplexity
from src.tools.human import ask_human
from src.utils.logger import print_agent_step, print_thinking
from src.agents.personas import RESEARCHER_PERSONA

def researcher_node(state: AgentState) -> AgentState:
    """
    The Researcher agent node.

    1. Analyses the topic.
    2. Asks the human for a specific angle (optional, but good for demo).
    3. Searches for information.
    4. Compiles a research brief.
    """
    print_agent_step("Researcher", "Analyzing topic and gathering facts...")

    topic = state["topic"]
    research_feedback = state.get("research_feedback")

    # 1. Ask human for specific angle if we haven't already (checking research_notes length as a proxy)
    # In a real app, you might have a specific flag for "requirements_gathered"
    if research_feedback:
         # User rejected previous brief - adjust based on feedback
         search_query = f"{topic} {research_feedback}"
    elif not state.get("research_notes"):
        print_thinking("Researcher", "I need to know what angle to take.")
        angle = ask_human(f"I'm researching '{topic}'. Is there a specific angle you want me to focus on?")
        search_query = f"{topic} focused on {angle}" if angle else topic
    else:
        # If we are looping back (rejected brief), use the feedback (critique) if available?
        # Actually, researcher loop usually happens if human rejects the brief.
        # Let's assume we re-search based on the original topic + maybe some implicit knowledge.
        search_query = topic

    # 2. Perform Search
    print_agent_step("Researcher", "Running Perplexity Search", content=f"**Query:** `{search_query}`")
    results = search_perplexity(search_query)

    # 3. Compile Brief using LLM
    llm = get_llm()

    print_thinking("Researcher", "Compiling research brief...")

    prompt = f"""
    {RESEARCHER_PERSONA}

    Your goal is to write a research brief for a Writer.

    Topic: {topic}
    Search Results:
    {str(results)}

    Please compile a structured research brief that summarizes the key facts, context, and interesting angles.
    The brief should be clear and concise.
    """

    if research_feedback:
        prompt += f"\n\nIMPORTANT: You have received the following feedback on a previous draft. Please address it:\n{research_feedback}"

    response = llm.invoke([HumanMessage(content=prompt)])
    brief = response.content

    print_agent_step("Researcher", "Research brief compiled.", content=brief)

    return {
        "research_notes": results,
        "research_brief": brief,
        "status": "researched"
    }
