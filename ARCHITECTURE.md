# Game_Voice_Agent Architecture

## Design Philosophy: "Pluggable Industrial Agent"
This system is built using an **Adapter Pattern**. The core logic is isolated from the technology used (LLMs, Audio hardware, Network protocols).

### 1. Folder Structure & Responsibilities
- **`core/`**: The "Brain". Contains the game rules, state management, and prompt templates. It knows *nothing* about WebSockets or Groq.
- **`interfaces/`**: The "Contracts". Defines the standard way for the Brain to talk to the outside world.
- **`infrastructure/`**: The "Hands". Implementation of specific technologies.
    - `llm/`: AutoGen implementation (can be swapped for LangChain).
    - `audio/`: FastRTC and PyAudio implementation.
    - `network/`: WebSocket implementation for Unity.
- **`utils/`**: The "Eyes". Structured logging and debugging utilities.
- **`config.py`**: Centralized, validated configuration using Pydantic.

### 2. Data Flow
1. **Unity** sends a JSON message to `infrastructure/network`.
2. **Network** converts JSON into a `GameEvent` (typed object).
3. **Orchestrator** (Core) receives the event, updates the **StateManager**, and decides if the LLM is needed.
4. **LLM Adapter** (Infrastructure) sends the prompt to Groq/Ollama via **AutoGen**.
5. **Audio Adapter** (Infrastructure) receives the text, streams it to TTS, and plays it.

### 3. How to Plug in New Features
- **New AI Model:** Create a new file in `infrastructure/llm/` and implement the `LLMInterface`. Update `config.py`.
- **New Hardware (e.g. Haptics):** Create `infrastructure/haptics/` and call it from the `Orchestrator`.
- **Frontend (FastAPI):** Add a new entry point that imports `core` and exposes it via REST/FastAPI.