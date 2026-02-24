# Work Tracking & Roadmap

## Phase 1: Core Architecture Refactoring (COMPLETED)
- [x] **Directory Scaffold**: Created `Game_Voice_Agent` with clean separation of concerns.
- [x] **Configuration**: Implemented `config.py` with Pydantic for secret validation.
- [x] **Core Domain**:
    - [x] `events.py`: Strictly typed GameEvents.
    - [x] `state_manager.py`: Game history and layout logic.
    - [x] `prompts/`: Centralized prompt engineering with headers.
- [x] **Infrastructure**:
    - [x] `llm/`: AutoGen adapter for Groq/Ollama.
    - [x] `network/`: WebSocket server for Unity.
    - [x] `audio/`: Implement TTS and Microphone handling (FastRTC).
- [x] **Integration**:
    - [x] `main.py`: Wire the dependencies and start the loop.
    - [x] **Documentation**: Added `ARCHITECTURE.md` and file headers.

## Phase 2: Production Readiness (Next)
- [ ] **Frontend Integration**: Create `api_server.py` (FastAPI) for React/Next.js dashboard.
- [ ] **Logging**: Implement `utils/logger.py` with JSON formatting for analytics.
- [ ] **Testing**: Add `pytest` suite for `core/` logic (mocking the LLM).

## Phase 3: Future Features
- [ ] **Vision Support**: Add `VisionInterface` to accept camera frames from Unity.
- [ ] **Analytics Dashboard**: Store event history in a lightweight DB (SQLite) for progress tracking.