"""
Configuration management for Scripter application.
Loads settings from environment variables with secure defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent
DATABASE_DIR = BASE_DIR / "database"

# Ensure database directory exists
DATABASE_DIR.mkdir(exist_ok=True)


class Config:
    """Application configuration."""
    
    # Application settings
    APP_NAME = os.getenv("APP_NAME", "Scripter")
    DEBUG_MODE = os.getenv("DEBUG_MODE", "false").lower() == "true"
    
    # LLM Provider Configuration
    LLM_PROVIDER = "ollama"  # Only Ollama supported
    
    # Ollama configuration (local LLM)
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:270m")
    
    # Database configuration
    DATABASE_PATH = os.getenv(
        "DATABASE_PATH", 
        str(DATABASE_DIR / "scripter.db")
    )
    
    # Conversation types
    CONVERSATION_TYPES = [
        "Friendly Discussion",
        "Conflict Resolution",
        "Negotiation",
        "Clarification",
        "Persuasion",
        "Professional Meeting",
        "Difficult Conversation",
        "Personal Conversation"
    ]
    
    # Response tone variants
    RESPONSE_TONES = [
        "Polite",
        "Assertive",
        "Neutral",
        "Empathetic",
        "Professional",
        "Casual"
    ]
    
    # Validation
    @classmethod
    def validate(cls) -> tuple[bool, str]:
        """
        Validate configuration settings.
        Returns: (is_valid, error_message)
        """
        # Ollama doesn't require API key, just needs to be running
        # Validation happens during actual API call
        return True, ""


# Export singleton config instance
config = Config()
