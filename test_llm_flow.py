import asyncio
import json
import uuid
import time
from Game_Voice_Agent.config import settings
from Game_Voice_Agent.core.orchestration import Orchestrator
from Game_Voice_Agent.infrastructure.llm.autogen_service import AutoGenLLMService
from Game_Voice_Agent.infrastructure.audio.voice_service import FastRTCAudioService

async def main():
    print("==================================================")
    print("🧠 VOICE AGENT LLM & TTS DIAGNOSTIC TOOL")
    print("==================================================")
    
    # 1. Initialize Services
    print("\n[INIT] 1. Starting Services...")
    try:
        orchestrator = Orchestrator(
            default_game_id="ball_basket_game",
            user_name=settings.TARGET_USER_NAME,
            language=settings.TARGET_LANGUAGE
        )
        print("  ✅ Orchestrator Loaded (ball_basket_game adapter)")
        
        llm_service = AutoGenLLMService()
        print(f"  ✅ LLM Service Loaded (Provider: {settings.LLM_PROVIDER})")
        
        audio_service = FastRTCAudioService()
        print("  ✅ Audio Service Loaded")
    except Exception as e:
        print(f"  ❌ Initialization Failed: {e}")
        return

    # 2. Simulate Incoming Game Events
    print("\n[SIMULATION] 2. Generating Fake Game Events...")
    
    events = [
        {
            "type": "BASKET_INFO",
            "payload": {"basketName": "Basket", "position": "(-0.18, -2.60)", "isTarget": True}
        },
        {
            "type": "BALL_GRABBED",
            "payload": {"ballPosition": "(-4.76, 1.21)", "action": "grab", "timestamp": str(time.time())}
        }
    ]

    for data in events:
        event_type = data.get("type", "unknown")
        raw_payload = data.get("payload", {})
        
        print(f"\n--------------------------------------------------")
        print(f"📥 INCOMING EVENT: {event_type}")
        print(f"   Payload: {json.dumps(raw_payload)}")
        
        if orchestrator.should_process(event_type, raw_payload):
            print(f"   ✅ Event accepted by game adapter.")
            
            # 3. Prompt Building
            print(f"\n[PROMPT BUILDING] 3. Assembling context for the LLM...")
            system_prompt = orchestrator.get_system_prompt()
            user_prompt = orchestrator.build_user_prompt(event_type, raw_payload)
            
            print(f"\n--- 🤖 SYSTEM PROMPT SAYS ---\n{system_prompt.strip()}")
            print(f"\n--- 🗣️ USER PROMPT SAYS ---\n{user_prompt.strip()}")
            
            # 4. LLM Request
            print("\n[LLM] 4. Sending to Groq/LLM and waiting for response...")
            try:
                start_time = time.time()
                instruction = await llm_service.generate_instruction(
                    user_prompt=user_prompt, 
                    system_prompt=system_prompt
                )
                dt = time.time() - start_time
                print(f"   ⏱️ Response took {dt:.2f}s")
                print(f"\n✨ AI REPONSE ✨ -> \"{instruction}\"")
                
                # 5. Audio Playback
                if instruction:
                    print("\n[TTS] 5. Synthesizing AI text to speech and playing on speakers...")
                    await audio_service.play_audio(instruction)
                    print("   🔊 Finished playing audio.")
            except Exception as e:
                print(f"  ❌ LLM/Audio process failed: {e}")
        else:
            print(f"   ⏭️ Event skipped (Adapter says it's not high-priority or it's on cooldown).")

    print("\n==================================================")
    print("✅ TEST COMPLETE")
    print("==================================================")

if __name__ == "__main__":
    asyncio.run(main())
