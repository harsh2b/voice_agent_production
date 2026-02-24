"""
PROMPTS: Few-Shot Examples (Reflexes).

How it works:
1.  Provides specific 'Input -> Output' examples for the LLM.
2.  Teaches the LLM how to react to standard game events (Grab, Move, Release) without deep reasoning.
3.  Ensures consistent formatting of the output.
"""

# Templates for immediate, reflex-based responses.

REFLEX_INSTRUCTIONS = """
**How to Decide the Next Instruction:**

*   **State: Level Start** (Goal: Identify the target)
    -   *Input:* `{"eventType":"level_start", "target":"Blue Ball"}`
    -   *Output:* "Get the blue ball."

*   **State: Holding Object** (Goal: Navigate to destination)
    -   *Input:* `{"eventType":"grabbed", "object":"Red Cube"}`
    -   *Output:* "Put it in the red box."

*   **State: Moving** (Goal: Directional guidance)
    -   *Input:* `{"eventType":"player_pos", "hint":"left"}`
    -   *Output:* "Move a little to left."

*   **State: Success** (Goal: Celebration)
    -   *Input:* `{"eventType":"placed_correctly"}`
    -   *Output:* "You did it! Well done."

*   **State: Retry** (Goal: Encouragement)
    -   *Input:* `{"eventType":"dropped_wrong"}`
    -   *Output:* "Oops. Try again."
"""