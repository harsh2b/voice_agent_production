import time
from collections import deque
from typing import Dict, Any, List, Optional
from .base_game import GameAdapter
from Game_Voice_Agent.core.prompts.reflexes import REFLEX_INSTRUCTIONS
from Game_Voice_Agent.core.prompts.personas import COACH_PERSONA

class BallBasketGame(GameAdapter):
    def __init__(self):
        # State Management
        self.history = deque(maxlen=5)
        self.basket_layout: Dict[str, Dict[str, float]] = {}
        self.target_basket_name: Optional[str] = None
        self.last_interaction_time = time.time()
        self.hint_cooldown = 5.0 # Seconds

    def get_game_config(self) -> Dict[str, Any]:
        return {
            "game_id": "ball_basket_game",
            "version": "1.0",
            "description": "A game where the child grabs a ball and places it in specific baskets."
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
            "LEVEL_START", 
            "BALL_GRABBED", 
            "BALL_RELEASED", 
            "LEVEL_COMPLETE", 
            "GAME_COMPLETE",
            "MISSED_DROP",
            "CORRECT_MATCH",
            "PERIODIC_ACTIVITY_REPORT",
            "BASKET_INFO"
        ]
        
        if event_type in priority_events:
            return True
            
        # Rate limit frequent events like updates
        if event_type == "BALL_POSITION_UPDATE":
            if time.time() - self.last_interaction_time > self.hint_cooldown:
                return True
                
        return False

    def handle_event(self, event_type: str, event_data: Dict[str, Any]) -> str:
        """
        Updates state and calculates hints.
        """
        # 1. Update Internal State
        if event_type == "BASKET_INFO":
            # We track this state but we don't necessarily prompt the LLM immediately
            basket_name = event_data.get("basketName", "")
            if basket_name:
                self.basket_layout[basket_name] = event_data.get("basketPosition", {})
                if event_data.get("isTarget"):
                    self.target_basket_name = basket_name
            return "" # Don't send BASKET_INFO to LLM directly if it's just setup metadata
            
        if event_type in ["LEVEL_START", "BALL_GRABBED", "BALL_RELEASED", "LEVEL_COMPLETE", "BALL_POSITION_UPDATE"]:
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

    def _calculate_hint(self, event_type: str, data: Dict[str, Any]) -> str:
        if event_type not in ["BALL_GRABBED", "BALL_POSITION_UPDATE"]:
            return ""

        ball_pos = data.get("ballPosition")
        
        if not self.target_basket_name or not ball_pos:
            return ""

        target_pos = self.basket_layout.get(self.target_basket_name)

        if ball_pos and target_pos:
            dx = ball_pos.get('x', 0) - target_pos.get('x', 0)
            dy = ball_pos.get('y', 0) - target_pos.get('y', 0)
            
            direction = []
            if dx > 1.0: direction.append("left")
            elif dx < -1.0: direction.append("right")
            
            if dy > 1.0: direction.append("down")
            elif dy < -1.0: direction.append("up")
            
            if direction:
                direction_str = " and ".join(direction)
                return f"Extra: The child is holding the ball. The target is {self.target_basket_name}. Guide them to move {direction_str} to find the target basket."
            else:
                return f"Extra: The child is holding the ball. They are very close to {self.target_basket_name}. Tell them to drop the ball in the basket."
        
        return ""
