"""
PROMPTS: Chain of Thought (Deep Reasoning).

How it works:
1.  Used only when the 'child_stuck' event triggers.
2.  Instructs the LLM to analyze the history *before* outputting a command.
3.  Helps diagnose *why* the user is failing (Distraction? Confusion? Mechanics?).
"""

# Strategies for complex reasoning when the child is stuck.

STUCK_REASONING_PROMPT = """
The child has been inactive or stuck for over 10 seconds.
Analyze the recent history of events:
{history}

Determine the cause:
1. Are they distracted? (No input for a long time) -> Prompt: "Are you still there?"
2. Are they trying but failing? (Repeated drops) -> Prompt: "Try moving slower."
3. Are they lost? (Wandering) -> Prompt: [Give specific landmark direction]

Output ONLY the verbal instruction (Max 6 words).
"""