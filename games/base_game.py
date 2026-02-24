from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class GameAdapter(ABC):
    """
    Abstract Base Class that all Game Adapters must inherit from.
    This defines the contract between the Voice Agent Framework and specific Game Logic.
    """

    @abstractmethod
    def get_game_config(self) -> Dict[str, Any]:
        """
        Returns metadata about the game (e.g., name, version).
        """
        pass

    @abstractmethod
    def get_system_prompt(self, user_name: str = "Child", language: str = "English") -> str:
        """
        Returns the core Persona and Instructions for the LLM.
        """
        pass

    @abstractmethod
    def should_process_event(self, event_type: str, event_data: Dict[str, Any]) -> bool:
        """
        Filter: Should this event trigger an LLM call?
        Return True to process, False to ignore.
        """
        pass

    @abstractmethod
    def handle_event(self, event_type: str, event_data: Dict[str, Any]) -> str:
        """
        Process the event and return any internal state updates or specific string context.
        This is where 'math' or 'logic' happens (e.g., calculating distance).
        Returns a context string (e.g., "Hint: Move Left") or empty string.
        """
        pass
    
    @abstractmethod
    def get_history_summary(self) -> str:
        """
        Returns a formatted string of recent events for the LLM prompt.
        """
        pass
