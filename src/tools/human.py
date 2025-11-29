"""
Human Interaction Tools.

This module provides tools for agents to interact with the human user via the terminal.
It's a key part of the "Human-in-the-loop" design pattern.
"""

from rich.prompt import Prompt, Confirm
from rich.console import Console
from rich.panel import Panel

console = Console()

def ask_human(question: str) -> str:
    """
    Asks the human user a question and returns their response.

    Args:
        question (str): The question to ask the user.

    Returns:
        str: The user's input.
    """
    # LEARN: Using Rich's Prompt makes interaction cleaner and supports defaults if needed
    console.print(f"\n[bold cyan]🤖 Agent Question:[/bold cyan] {question}")
    response = Prompt.ask("[bold green]👤 You[/bold green]")
    return response

def confirm_handoff(content: str, agent_name: str = "Researcher") -> bool:
    """
    Displays content to the user and asks for approval to proceed.

    Args:
        content (str): The content (e.g., research brief) to review.
        agent_name (str): The name of the requesting agent.

    Returns:
        bool: True if approved, False if rejected (requires feedback).
    """
    console.print(Panel(content, title=f"{agent_name} Output Review", border_style="cyan"))

    # LEARN: Confirm.ask returns a boolean, simplifying conditional logic
    return Confirm.ask(f"Do you approve this {agent_name} output?")

def review_with_feedback(content: str, agent_name: str = "Researcher") -> dict:
    """
    Displays content to the user and asks for approval or feedback.

    Args:
        content (str): The content to review.
        agent_name (str): The name of the requesting agent.

    Returns:
        dict: {"approved": bool, "feedback": str | None}
    """
    console.print(Panel(content, title=f"{agent_name} Output Review", border_style="cyan"))

    approved = Confirm.ask(f"Do you approve this {agent_name} output?")

    if approved:
        return {"approved": True, "feedback": None}
    else:
        feedback = Prompt.ask(f"[bold yellow]Please provide feedback for the {agent_name}:[/bold yellow]")
        return {"approved": False, "feedback": feedback}
