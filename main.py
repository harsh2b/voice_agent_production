"""
ENTRY POINT: Orchestrates the entire system.

How it works:
1.  Initializes the Core Services: StateManager, Orchestrator, LLM, and Audio.
2.  Starts the Unity WebSocket Server (to receive game events).
3.  Starts the Gradio UI (for microphone input/output) in a separate thread.
4.  Routes incoming events:
    - Unity Events -> Orchestrator -> LLM -> Audio Output (Speakers)
    - Microphone Input -> STT -> LLM -> TTS -> Audio Output (Browser)
"""

import asyncio
import json
import threading
import sys
import os

# Add the parent directory to sys.path to allow running as a script
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastrtc import ReplyOnPause, Stream

from Game_Voice_Agent.config import settings
from Game_Voice_Agent.core.orchestration import Orchestrator
# from Game_Voice_Agent.core.events import GameEvent # Deprecated
from Game_Voice_Agent.infrastructure.llm.autogen_service import AutoGenLLMService
from Game_Voice_Agent.infrastructure.audio.voice_service import FastRTCAudioService
from Game_Voice_Agent.infrastructure.network.websocket_server import UnityWebSocketServer

# 1. Initialize Global Services
# Note: StateManager is now internal to the specific GameAdapter running inside Orchestrator
orchestrator = Orchestrator(
    default_game_id="ball_basket_game",
    user_name=settings.TARGET_USER_NAME,
    language=settings.TARGET_LANGUAGE
)
llm_service = AutoGenLLMService()
audio_service = FastRTCAudioService()

async def unity_message_handler(message: str):
    """Callback for messages coming from Unity WebSocket."""
    # --- LOG TO FILE FOR EVENT TRACKER ---
    with open("raw_unity_events.log", "a", encoding="utf-8") as f:
        f.write(message + "\n")

    try:
        data = json.loads(message)
        
        # --- HANDSHAKE CHECK ---
        if data.get("type") == "handshake":
            game_id = data.get("gameId")
            if game_id:
                orchestrator.load_game(game_id)
            return
        # -----------------------

        event_type = data.get("type", "unknown")
        
        # Brain: Should we react?
        # Note: We pass raw keys now, delegating logic to the GameAdapter
        if orchestrator.should_process(event_type, data):
            # 2. [LOG] Processed Event
            print(f"[2. INPUT EVENT] Type: {event_type} | Data: {data}")

            # 1. Build Prompt
            system_prompt = orchestrator.get_system_prompt()
            user_prompt = orchestrator.build_user_prompt(event_type, data)
            
            # 3. [LOG] LLM Input
            print(f"[3. LLM PROMPT] \n--[SYSTEM]--\n{system_prompt.strip()}\n--[USER]--\n{user_prompt.strip()}\n---")

            # 2. Get AI Response
            instruction = await llm_service.generate_instruction(
                user_prompt=user_prompt, 
                system_prompt=system_prompt
            )
            
            # 4. [LOG] LLM Response
            print(f"[4. LLM RESPONSE] {instruction}")

            if instruction:
                # 3. Speak (Run in background to not block the network)
                asyncio.create_task(audio_service.play_audio(instruction))
        else:
            # Optional: Log skipped events if verbose
            # print(f"[SKIPPED] {event_type}")
            pass

    except Exception as e:
        print(f"[Main] Error handling Unity message: {e}")

async def mic_echo_handler(audio):
    """Callback for messages coming from the Microphone (FastRTC)."""
    # 1. STT
    user_text = await audio_service.process_input(audio)
    if not user_text: return
    
    print(f"[Mic] User said: {user_text}")

    # 2. LLM (Simple context-free for now, or we can use orchestrator)
    response = await llm_service.generate_instruction(f"The user said to the voice agent: {user_text}. Respond briefly.")
    
    # 3. TTS (Streaming back to browser)
    async for chunk in audio_service.stream_tts(response):
        yield chunk

def run_gradio():
    """Starts the Gradio UI in a separate thread."""
    stream = Stream(
        handler=ReplyOnPause(mic_echo_handler),
        modality="audio",
        mode="send-receive",
    )
    print("[Main] Starting Gradio UI...")
    stream.ui.launch()

async def main():
    # 1. Start Network Server (Unity Bridge)
    unity_server = UnityWebSocketServer(unity_message_handler)
    
    # 2. Start Gradio in a background thread
    threading.Thread(target=run_gradio, daemon=True).start()
    
    # 3. Keep Main Loop Running
    await unity_server.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Main] Shutting down...")