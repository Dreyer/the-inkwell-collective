"""
The Inkwell Collective - Main Entry Point.

This script initializes the multi-agent newsroom and orchestrates the
collaboration between Researcher, Writer, and Editor.
"""

import sys
import argparse
from rich.console import Console
from rich.panel import Panel
from src.graph import create_graph
from src.config import Config

# Initialize Rich console
console = Console()

def main():
    try:
        # 1. Setup and Config
        try:
            Config.validate()
        except ValueError as e:
            console.print(f"[bold red]Configuration Error:[/bold red] {e}")
            sys.exit(1)

        parser = argparse.ArgumentParser(description="The Inkwell Collective: Multi-Agent Newsroom")
        parser.add_argument("topic", nargs="?", help="The topic to write about")
        args = parser.parse_args()

        console.print(Panel.fit(
            "[bold magenta]The Inkwell Collective[/bold magenta]\n"
            "[italic]Collaborative AI Writing System[/italic]",
            border_style="magenta"
        ))

        # 2. Get Topic
        if args.topic:
            topic = args.topic
        else:
            console.print(Panel(
                "Hello! I am your [bold cyan]Lead Researcher[/bold cyan].\n"
                "My team and I are ready to investigate any subject for you.\n\n"
                "Please tell me:",
                title="[bold]Agent Newsroom[/bold]",
                border_style="cyan"
            ))
            topic = console.input("\n[bold cyan]Researcher >[/bold cyan] What topic should we write about today? ")

        if not topic:
            console.print("[red]No topic provided. Exiting.[/red]")
            sys.exit(1)

        # 3. Initialize Graph
        try:
            app = create_graph()
        except ValueError as e:
            console.print(f"[bold red]Graph Initialization Error:[/bold red] {e}")
            sys.exit(1)

        # 4. Run Workflow
        console.print(f"\n[bold]Starting workflow for topic:[/bold] [cyan]{topic}[/cyan]\n")

        initial_state = {
            "topic": topic,
            "research_notes": [],
            "research_brief": "",
            "draft": "",
            "critique": None,
            "revision_count": 0,
            "status": "start",
            "past_learnings": []
        }

        # Invoke the graph
        # Note: We are not using a checkpointer here for persistence across *restarts*,
        # but the graph maintains state during the run.
        final_state = app.invoke(initial_state)

        # 5. Display Result
        if final_state.get("status") == "published":
            console.print("\n" + "="*50 + "\n")
            console.print(Panel(
                final_state["draft"],
                title="[bold green]FINAL PUBLISHED ARTICLE[/bold green]",
                subtitle="Approved by Editor",
                border_style="green"
            ))

            if final_state.get("published_path"):
                console.print(f"\n[bold green]File saved to:[/bold green] {final_state['published_path']}")

            console.print(f"\n[dim]Process completed in {final_state['revision_count']} revision(s).[/dim]")
        else:
            console.print("[yellow]Workflow finished without final approval.[/yellow]")

    except KeyboardInterrupt:
        console.print("\n[bold red]Operation cancelled by user. Exiting gracefully.[/bold red]")
        sys.exit(0)
    except EOFError:
        console.print("\n[bold red]Input stream closed. Exiting gracefully.[/bold red]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[bold red]Unexpected Error:[/bold red] {e}")
        # In dev, might want to print traceback
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
