"""
INTERFACES: Contracts (ABCs).

How it works:
1.  Defines the 'Rules of Engagement' for any component that wants to act as an LLM or Audio Service.
2.  Ensures that the Core Logic never depends on specific libraries (like 'pyaudio' or 'autogen').
3.  Allows for dependency injection in `main.py`.
"""

from abc import ABC, abstractmethod
from typing import AsyncGenerator

class LLMInterface(ABC):
    @abstractmethod
    @abstractmethod
    async def generate_instruction(self, user_prompt: str, system_prompt: str = None) -> str:
        """Takes a prompt, returns a text instruction."""
        pass

class AudioInterface(ABC):
    @abstractmethod
    def stream_tts(self, text: str) -> AsyncGenerator[bytes, None]:
        """Converts text to audio stream."""
        pass
    
    @abstractmethod
    async def process_input(self, audio_data) -> str:
        """Converts audio input to text."""
        pass