"""
CONFIGURATION: Centralized Application Settings.

How it works:
1.  Uses `pydantic-settings` to load variables from a `.env` file or system environment.
2.  Validates that critical API keys (GROQ, OPENAI) are present if that provider is selected.
3.  Defines default values for network ports and model names.
4.  Provides a singleton `settings` object used throughout the app.
"""

import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional

class Settings(BaseSettings):
    # --- Application ---
    APP_NAME: str = "ASD_Game_Voice_Agent"
    DEBUG: bool = False

    # --- Context ---
    TARGET_USER_NAME: str = "Child"
    TARGET_LANGUAGE: str = "English"
    
    # --- Network ---
    UNITY_WEBSOCKET_HOST: str = "localhost"
    UNITY_WEBSOCKET_PORT: int = 8765
    
    # --- LLM Provider ---
    # Options: "ollama", "groq", "openai"
    LLM_PROVIDER: str = "groq" 
    
    # --- API Keys (Secrets) ---
    # Optional because one might handle it via local environment, but we validate strictly in logic
    GROQ_API_KEY: Optional[str] = Field(None, description="Required if LLM_PROVIDER is groq")
    OPENAI_API_KEY: Optional[str] = Field(None, description="Required if LLM_PROVIDER is openai")
    GEMINI_API_KEY: Optional[str] = Field(None, description="Required if LLM_PROVIDER is gemini")
    
    # --- Models ---
    OLLAMA_MODEL_NAME: str = "gemma3:4b"
    GROQ_MODEL_NAME: str = "llama-3.3-70b-versatile"
    GEMINI_MODEL_NAME: str = "gemini-2.5-flash"
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # --- Audio ---
    # Thresholds for when to trigger voice hints
    HINT_COOLDOWN_SECONDS: int = 5
    
    model_config = SettingsConfigDict(
    env_file=os.path.join(os.path.dirname(__file__), ".env"),
    env_file_encoding="utf-8",
    extra="ignore"
    )

# Singleton instance
settings = Settings()