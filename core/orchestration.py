"""
CORE: The Brain (Logic Engine).

How it works:
1.  Acts as a wrapper around the specific `GameAdapter`.
2.  Handles the "Handshake" to switch games.
3.  Delegates event processing and prompt assembly to the generic adapter.
"""

from typing import Optional
from Game_Voice_Agent.games import get_game_adapter
from Game_Voice_Agent.games.base_game import GameAdapter

class Orchestrator:
    def __init__(self, default_game_id: str = "asd_sorting_game", user_name: str = "Child", language: str = "English"):
        self.adapter: GameAdapter = get_game_adapter(default_game_id)
        self.user_name = user_name
        self.language = language
        
    def load_game(self, game_id: str):
        """Switches the active game logic."""
        print(f"[Orchestrator] Switching to Game: {game_id}")
        self.adapter = get_game_adapter(game_id)

    def should_process(self, event_type: str, raw_data: dict) -> bool:
        """ask the adapter if we should allow this event."""
        return self.adapter.should_process_event(event_type, raw_data)

    def get_system_prompt(self) -> str:
        return self.adapter.get_system_prompt(self.user_name, self.language)

    def build_user_prompt(self, event_type: str, raw_data: dict) -> str:
        """Constructs the prompt using the adapter's logic."""
        
        # 1. Let the game update its state and calculate specific hints
        extra_context = self.adapter.handle_event(event_type, raw_data)
        
        # 2. Assemble the final generic prompt structure
        prompt = f"""
            **Recent Game Events:**
            {self.adapter.get_history_summary()}

            **Current Event:**
            {event_type}: {raw_data}

            {extra_context}

            Instruction (Max 6 words):
            """
        return prompt