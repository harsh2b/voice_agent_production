import asyncio
import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from infrastructure.llm.autogen_service import AutoGenLLMService
from infrastructure.audio.voice_service import FastRTCAudioService
# from core.models.interaction import InteractionContext # Removed (Not found)

async def test_loop():
    print("Initializing Services...")
    
    # 1. Initialize LLM
    try:
        llm = AutoGenLLMService()
        print("✅ LLM (AutoGen) Ready")
    except Exception as e:
        print(f"❌ LLM Failed: {e}")
        llm = None

    # 2. Initialize TTS
    try:
        audio = FastRTCAudioService()
        print("✅ TTS (Hybrid Edge/gTTS) Ready")
    except Exception as e:
        print(f"❌ TTS Failed: {e}")
        return

    print("\n" + "="*50)
    print(" INTEGRATION TEST: LLM + TTS")
    print(" Type 'exit' to quit.")
    print("="*50 + "\n")

    while True:
        # Get User Input
        user_text = input("\nUse Input (English/Hindi/Punjabi): ")
        if user_text.lower() in ["exit", "quit"]:
            break
            
        print(f"\n[Thinking] Sending '{user_text}' to Gemini...")
        
        try:
            response_text = "Echo: " + user_text # Default fallback
            
            if llm:
                # 1. Get Response from LLM
                response_text = await llm.generate_instruction(user_text)
            
            print(f"[Agent]: {response_text}")
            
            # 2. Speak Response
            print(f"[Speaking] generating audio for: {len(response_text)} chars...")
            await audio.play_audio(response_text)
            
        except Exception as e:
            print(f"\n[Error] {e}")

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(test_loop())
