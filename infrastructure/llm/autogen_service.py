"""
INFRASTRUCTURE: LLM Adapter (AutoGen).

How it works:
1.  Implements the `LLMInterface`.
2.  Uses `autogen-ext` to create an OpenAI-compatible client (works for Groq and Ollama).
3.  Sends the prompt to the cloud/local model and returns the text response.
"""

import os
from autogen_core.models import UserMessage, SystemMessage
from autogen_ext.models.openai import OpenAIChatCompletionClient
from config import settings
from interfaces.agent_interface import LLMInterface

class AutoGenLLMService(LLMInterface):
    def __init__(self):
        self.client = self._create_client()

    def _create_client(self):
        """Factory to create the correct client based on config."""
        if settings.LLM_PROVIDER == "groq":
            return OpenAIChatCompletionClient(
                base_url="https://api.groq.com/openai/v1",
                api_key=settings.GROQ_API_KEY,
                model=settings.GROQ_MODEL_NAME,
                model_info={
                    "family": "llama",
                    "vision": False,
                    "json_output": True,
                    "function_calling":False    
                }

            )
        elif settings.LLM_PROVIDER == "ollama":
            # Using OpenAI compatible endpoint for Ollama for consistency
            return OpenAIChatCompletionClient(
                base_url=f"{settings.OLLAMA_BASE_URL}/v1",
                api_key="ollama", # Not used but required by client
                model=settings.OLLAMA_MODEL_NAME,
            )
        elif settings.LLM_PROVIDER == "gemini":
            return OpenAIChatCompletionClient(
                base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                api_key=settings.GEMINI_API_KEY,
                model=settings.GEMINI_MODEL_NAME,
                model_info={
                    "family": "gemini",
                    "vision": False,
                    "json_output": True,
                    "function_calling": False    
                }
            )
        else:
            raise ValueError(f"Unknown LLM Provider: {settings.LLM_PROVIDER}")

    async def generate_instruction(self, user_prompt: str, system_prompt: str = None) -> str:
        try:
            messages = []
            if system_prompt:
                messages.append(SystemMessage(content=system_prompt))
            
            messages.append(UserMessage(content=user_prompt, source="user"))
            
            response = await self.client.create(messages)
            return response.content
        except Exception as e:
            print(f"[LLM Error] {e}")
            return ""