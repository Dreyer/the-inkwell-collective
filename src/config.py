"""
Configuration Module.

This module centralizes all configuration settings and environment variable loading.
It acts as the single source of truth for configuration across the application.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Central configuration class.
    """
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini")

    # Perplexity Configuration
    PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")

    @classmethod
    def validate(cls):
        """
        Validates that critical configuration is present.
        """
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found in environment variables. Please check your .env file.")

        if not cls.PERPLEXITY_API_KEY:
            raise ValueError("PERPLEXITY_API_KEY not found in environment variables. Please check your .env file.")

