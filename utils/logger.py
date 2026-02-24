"""
UTILS: Observability (Logging).

How it works:
1.  Provides a `get_logger` factory function.
2.  Configures a standard logging format: `Time | Level | Component | Message`.
3.  Replaces raw `print()` statements with structured logs for production monitoring.
"""

import logging
import sys

def get_logger(name: str):
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Standard format for CLI readability
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%H:%M:%S'
        )
        
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
    return logger

# Example usage in other files:
# from Game_Voice_Agent.utils.logger import get_logger
# logger = get_logger(__name__)
# logger.info("Service Started")