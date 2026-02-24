"""
CORE: State Management.

How it works:
1.  Maintains a sliding window (deque) of the last N game events.
2.  Stores the 'Level Layout' (where the correct slots are located) upon 'level_start'.
3.  Provides helper methods to get context for the LLM (e.g., "What just happened?").
"""

from collections import deque
from typing import Dict, Optional, List
import time
from .events import GameEvent

class GameStateManager:
    def __init__(self, history_len: int = 5):
        self.history: deque = deque(maxlen=history_len)
        self.level_layout: Dict[str, Dict[str, float]] = {}
        self.last_interaction_time: float = time.time()
        self.current_held_shape: Optional[str] = None
        
    def update_history(self, event: GameEvent):
        """Adds event to history and updates timestamp."""
        self.history.append(event)
        self.last_interaction_time = time.time()
        
    def set_level_layout(self, slots: List[Dict]):
        """Parses the layout from Unity."""
        self.level_layout.clear()
        for slot in slots:
            # Assuming slot structure: {"slotType": "Square", "position": {"x": 1, "y": 2}}
            self.level_layout[slot["slotType"]] = slot["position"]
            
    def get_target_position(self, shape_type: str) -> Optional[Dict[str, float]]:
        return self.level_layout.get(shape_type)

    def get_history_summary(self) -> str:
        """Returns a string representation of recent events for the LLM."""
        lines = []
        for event in self.history:
            # We use the raw event type or a simplified version
            lines.append(f"- {event.eventType}: {event.raw_data}")
        return "\n".join(lines)
