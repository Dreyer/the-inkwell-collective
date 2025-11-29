"""
Perplexity Search Tool.

This module integrates with the Perplexity API to perform web research.
It includes error handling to ensure the agent system remains robust even if
the external API is down.
"""

from typing import List
from perplexity import Perplexity
from src.config import Config

def search_perplexity(query: str) -> List[str]:
    """
    Searches the web using the Perplexity API via the official SDK.

    Args:
        query (str): The search query.

    Returns:
        List[str]: A list of findings/citations.

    Raises:
        ValueError: If OPENAI_API_KEY is not found in environment variables.
    """
    # Validate configuration
    Config.validate()

    try:
        # LEARN: The SDK automatically uses PERPLEXITY_API_KEY from env if not passed explicitly,
        # but passing it explicitly ensures we use the one we checked for above.
        client = Perplexity(api_key=Config.PERPLEXITY_API_KEY)

        # Use the search endpoint (not chat) for pure research results
        search = client.search.create(
            query=query,
            max_results=5,
            # LEARN: max_tokens_per_page controls how much text is read from each site
            max_tokens_per_page=1024
        )

        results = []
        for result in search.results:
            # Format: "Title: Snippet (URL)"
            entry = f"{result.title}: {result.snippet} ({result.url})"
            results.append(entry)

        return results

    except Exception as e:
        print(f"Error searching Perplexity: {e}")
        return [f"Error retrieving search results for: {query}"]
