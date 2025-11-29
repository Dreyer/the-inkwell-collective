"""
Rich Logger utility.

This module provides visualization tools using the Rich library to create
a terminal-based UI for the agent workflow. It helps tracking agent actions,
handoffs, and internal "thinking" processes.
"""

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.text import Text
from typing import Optional

console = Console()

# Define agent colors for consistent UI
AGENT_COLORS = {
    "Researcher": "cyan",
    "Writer": "yellow",
    "Editor": "magenta",
    "Publisher": "green",
    "System": "white"
}

def print_agent_step(agent_name: str, step_description: str, content: Optional[str] = None):
    """
    Prints a step taken by an agent in a colored panel.

    Args:
        agent_name (str): The name of the agent (Researcher, Writer, Editor).
        step_description (str): A brief description of what the agent is doing.
        content (Optional[str]): Detailed content (e.g., draft, notes) to display.
    """
    color = AGENT_COLORS.get(agent_name, "white")

    title = f"[{color} bold]{agent_name}[/]"
    subtitle = f"[{color}]{step_description}[/]"

    if content:
        panel_content = Markdown(content)
    else:
        panel_content = Text("Working...", style="italic dim")

    console.print(Panel(
        panel_content,
        title=title,
        subtitle=subtitle,
        border_style=color,
        expand=False
    ))

def print_handoff(from_agent: str, to_agent: str):
    """
    Prints a visual indicator of a handoff between agents.

    Args:
        from_agent (str): Name of the agent finishing its task.
        to_agent (str): Name of the agent starting its task.
    """
    from_color = AGENT_COLORS.get(from_agent, "white")
    to_color = AGENT_COLORS.get(to_agent, "white")

    console.print(f"\n[{from_color}]{from_agent}[/] 👉 [{to_color}]{to_agent}[/]\n", justify="center")

def print_thinking(agent_name: str, thought: str):
    """
    Prints a 'thinking' line to show internal process.

    Args:
        agent_name (str): The agent having the thought.
        thought (str): The thought content.
    """
    color = AGENT_COLORS.get(agent_name, "white")
    console.print(f"[{color} dim]💭 {agent_name}: {thought}[/]")

def print_error(message: str):
    """Prints an error message."""
    console.print(f"[bold red]ERROR:[/bold red] {message}")

