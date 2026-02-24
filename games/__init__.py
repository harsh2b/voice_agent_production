from .sorting_game import SortingGame
from .ball_basket_game import BallBasketGame
from .base_game import GameAdapter

# Registry of available games
GAME_REGISTRY = {
    "asd_sorting_game": SortingGame,
    "ball_basket_game": BallBasketGame
}

def get_game_adapter(game_id: str) -> GameAdapter:
    """Factory to return the correct game adapter."""
    game_class = GAME_REGISTRY.get(game_id)
    if not game_class:
        # Fallback or Error
        print(f"[Framework] Warning: Unknown Game ID '{game_id}'. Defaulting to SortingGame.")
        return SortingGame()
    
    return game_class()
