"""
LLM Configuration module.

This module handles the initialization of the Large Language Model (LLM)
used by the agents. It ensures environment variables are loaded and
provides a consistent LLM instance across the application.
"""

from langchain_openai import ChatOpenAI
from src.config import Config

def get_llm(temperature: float = 0.7) -> ChatOpenAI:
    """
    Factory function to get a configured ChatOpenAI instance.

    Args:
        temperature (float): The creativity setting for the model (0.0 to 1.0).
                        Higher values mean more creative/random outputs.
                        Default is 0.7.

    Returns:
        ChatOpenAI: A configured instance of the OpenAI chat model.

    Raises:
        ValueError: If OPENAI_API_KEY is not found in environment variables.
    """
    # Validate configuration
    Config.validate()

    # LEARN: We use the model defined in config (default gpt-4o-mini) for a balance of speed, cost, and performance
    return ChatOpenAI(
        model=Config.OPENAI_MODEL_NAME,
        temperature=temperature,
        api_key=Config.OPENAI_API_KEY
    )
