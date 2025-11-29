"""
Publisher Agent Module.

The Publisher is responsible for final output. It takes the approved draft,
formats it as a Markdown file, and saves it to the ./publish/ directory
with appropriate metadata.
"""

import os
import re
from datetime import datetime
from src.state import AgentState
from src.utils.logger import print_agent_step, print_thinking
from src.agents.personas import PUBLISHER_PERSONA

def publisher_node(state: AgentState) -> AgentState:
    """
    The Publisher agent node.

    1. Sanitizes the topic to create a filename.
    2. Creates the publish directory if it doesn't exist.
    3. Writes the draft to a markdown file with frontmatter.
    4. Returns the path to the published file.
    """
    print_agent_step("Publisher", "Formatting and publishing article...")
    print_thinking("Publisher", "Preparing final document structure and metadata.")

    topic = state["topic"]
    draft = state["draft"]

    # LEARN: Sanitize filename to be safe for all filesystems
    # Replace non-alphanumeric characters with hyphens, convert to lowercase
    sanitized_topic = re.sub(r'[^a-zA-Z0-9]+', '-', topic).lower().strip('-')

    # Generate timestamp for uniqueness and ordering
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"{timestamp}-{sanitized_topic}.md"

    # LEARN: Ensure directory exists before writing
    publish_dir = "./publish"
    if not os.path.exists(publish_dir):
        print_thinking("Publisher", f"Creating directory: {publish_dir}")
        os.makedirs(publish_dir)

    filepath = os.path.join(publish_dir, filename)

    # Create Markdown content with frontmatter
    # LEARN: Frontmatter is standard for static site generators and CMS
    content = f"""---
title: {topic}
date: {datetime.now().isoformat()}
---

# {topic}

{draft}
"""

    print_thinking("Publisher", f"Writing file to {filepath}")

    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        print_agent_step("Publisher", "Article published successfully!", content=f"Saved to: `{filepath}`")

        return {
            "published_path": filepath,
            "status": "published"
        }

    except Exception as e:
        # Handle file I/O errors gracefully
        print_agent_step("Publisher", f"Error publishing file: {e}")
        # Even if file write fails, we mark as published to end the flow,
        # but without a path.
        return {
            "published_path": None,
            "status": "published"
        }

