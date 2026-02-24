import time
from collections import deque
from typing import Dict, Any, List, Optional
from .base_game import GameAdapter
from Game_Voice_Agent.core.prompts.reflexes import REFLEX_INSTRUCTIONS
from Game_Voice_Agent.core.prompts.personas import COACH_PERSONA

class SortingGame(GameAdapter):
    def __init__(self):
        # State Management
        self.history = deque(maxlen=5)
        self.level_layout: Dict[str, Dict[str, float]] = {}
        self.last_interaction_time = time.time()
        self.hint_cooldown = 5.0 # Seconds

    def get_game_config(self) -> Dict[str, Any]:
        return {
            "game_id": "asd_sorting_game",
            "version": "1.0",
            "description": "A drag-and-drop shape sorting game for ASD therapy."
        }

    def get_system_prompt(self, user_name: str = "Child", language: str = "English") -> str:
        return f"""
            Target User: {user_name}
            Target Language: {language}

            {COACH_PERSONA}
            {REFLEX_INSTRUCTIONS}
        """

    def should_process_event(self, event_type: str, event_data: Dict[str, Any]) -> bool:
        """
        Determines if this event is worth sending to the LLM.
        """
        # Always process high-priority events
        priority_events = [
            "level_start", 
            "shape_grabbed", 
            "shape_placed", 
            "level_complete", 
            "child_stuck"
        ]
        
        if event_type in priority_events:
            return True
            
        # Rate limit frequent events like dragging
        if event_type == "shape_dragging":
            if time.time() - self.last_interaction_time > self.hint_cooldown:
                return True
                
        return False

    def handle_event(self, event_type: str, event_data: Dict[str, Any]) -> str:
        """
        Updates state and calculates hints.
        """
        # 1. Update Internal State
        if event_type == "level_start":
            self._set_level_layout(event_data.get("slots", []))
            
        self._update_history(event_type, event_data)
        
        # 2. Calculate Context/Hints
        return self._calculate_hint(event_type, event_data)

    def get_history_summary(self) -> str:
        lines = []
        for event in self.history:
            lines.append(f"- {event['type']}: {event['data']}")
        return "\n".join(lines)

    # --- Internal Helpers ---

    def _update_history(self, event_type: str, data: Dict[str, Any]):
        self.history.append({"type": event_type, "data": data})
        self.last_interaction_time = time.time()

    def _set_level_layout(self, slots: List[Dict]):
        self.level_layout.clear()
        for slot in slots:
            self.level_layout[slot["slotType"]] = slot["position"]

    def _calculate_hint(self, event_type: str, data: Dict[str, Any]) -> str:
        if event_type not in ["shape_grabbed", "shape_dragging"]:
            return ""

        shape_pos = data.get("position")
        shape_type = data.get("shapeType")
        
        target_pos = self.level_layout.get(shape_type)

        if shape_pos and target_pos:
            dx = shape_pos['x'] - target_pos['x']
            dy = shape_pos['y'] - target_pos['y']
            
            direction = []
            if dx > 0.5: direction.append("left")
            elif dx < -0.5: direction.append("right")
            
            if dy > 0.5: direction.append("down")
            elif dy < -0.5: direction.append("up")
            
            if direction:
                direction_str = " and ".join(direction)
                return f"Extra: The child is holding the {data.get('shapeColor', '')} {shape_type}. Guide them to move {direction_str} to find the matching slot."
            else:
                return f"Extra: The child is holding the {data.get('shapeColor', '')} {shape_type}. They are very close to the correct slot. Tell them to drop the shape."
        
        return ""
