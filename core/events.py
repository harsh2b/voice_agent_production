"""
CORE: Event Definitions.

How it works:
1.  Defines Pydantic Models for strict type validation of game events.
2.  Ensures that 'raw_data' from JSON is converted into structured objects.
3.  Acts as the common language between the Network Layer and the Core Logic.
"""

from pydantic import BaseModel
from typing import Optional, Dict, List, Any

class GameEvent(BaseModel):
    """Base class for all game events."""
    eventType: str
    timestamp: float
    raw_data: Dict[str, Any]

class LevelStartEvent(GameEvent):
    levelNumber: int
    slots: List[Dict[str, Any]] # e.g. [{"slotType": "Square", "position": {"x":1, "y":2}}]

class ShapeGrabbedEvent(GameEvent):
    shapeType: str
    shapeColor: str
    position: Dict[str, float]

class PlayerPositionEvent(GameEvent):
    position: Dict[str, float]

class InstructionEvent(BaseModel):
    """The output of our logic engine."""
    text: str
    priority: int = 1 # 1=Normal, 2=High (Interrupt)