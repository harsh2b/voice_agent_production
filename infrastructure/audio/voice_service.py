"""
INFRASTRUCTURE: Audio Adapter (FastRTC).

How it works:
1.  Implements the `AudioInterface` using the `fastrtc` library (based on HF Transformers).
2.  Handles Text-to-Speech (TTS) generation using a locally cached model.
3.  Handles Speech-to-Text (STT) transcription from microphone input.
4.  Directly streams audio to the system speakers using `pyaudio`.
"""

import asyncio
import threading
import pyaudio
import numpy as np
import time
from fastrtc import get_tts_model, get_stt_model
from interfaces.agent_interface import AudioInterface
from config import settings

class FastRTCAudioService(AudioInterface):
    def __init__(self):
        # self.tts_model = get_tts_model() # Replaced with Hybrid
        self.stt_model = get_stt_model()
        self.audio_lock = None # Lazy initialized asyncio.Lock
        
        # Voice Constants
        self.VOICE_EN = "en-IN-NeerjaNeural"
        self.VOICE_HI = "hi-IN-SwaraNeural"
        
        # Helper map for strategy
        # 'edge': English, Hindi
        # 'gtts': Punjabi
        
    def _detect_language_strategy(self, text: str):
        """
        Determines the TTS strategy and parameters based on text script.
        Returns: (strategy_name, lang_code_or_voice)
        """
        import re
        
        # Punjabi (Gurmukhi Script): \u0A00-\u0A7F
        if re.search(r'[\u0A00-\u0A7F]', text):
            return 'gtts', 'pa'
            
        # Hindi (Devanagari Script): \u0900-\u097F
        if re.search(r'[\u0900-\u097F]', text):
            return 'edge', self.VOICE_HI
            
        # Default to English (Edge TTS)
        return 'edge', self.VOICE_EN

    async def stream_tts(self, text: str):
        """
        Universal generator that yields audio chunks (rate, channels, bytes).
        Strategies:
        - Edge TTS: Streamed MP3 -> Decoded PCM
        - gTTS: Buffered MP3 -> Decoded PCM
        """
        import edge_tts
        import av
        import io
        from gtts import gTTS
        
        strategy, param = self._detect_language_strategy(text)
        print(f"[Audio] Strategy: {strategy.upper()} | Param: {param} | Text: '{text[:20]}...'")
        
        try:
            # --- STRATEGY: EDGE TTS (Streaming) ---
            if strategy == 'edge':
                communicate = edge_tts.Communicate(text, param)
                codec = av.CodecContext.create("mp3", "r")
                
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        packets = codec.parse(chunk["data"])
                        for packet in packets:
                            frames = codec.decode(packet)
                            for frame in frames:
                                audio_data = frame.to_ndarray() # Native
                                
                                # Process Audio (Mono Mixdown if needed)
                                if audio_data.ndim == 2:
                                    audio_data = audio_data[0] # Take first channel for Mono
                                    
                                # Convert to Int16 if needed
                                if audio_data.dtype == np.float32:
                                    audio_data = (audio_data * 32767).astype(np.int16)
                                elif audio_data.dtype != np.int16:
                                    audio_data = audio_data.astype(np.int16)
                                    
                                yield (frame.rate, 1, audio_data.tobytes())

            # --- STRATEGY: gTTS (Buffered) ---
            elif strategy == 'gtts':
                # Generate full audio first (gTTS doesn't support true chunked streaming easily)
                fp = io.BytesIO()
                # Run in thread to avoid blocking event loop
                tts = gTTS(text=text, lang=param)
                await asyncio.to_thread(tts.write_to_fp, fp)
                fp.seek(0)
                
                # Decode using PyAV
                container = av.open(fp)
                stream = container.decode(audio=0)
                
                for frame in stream:
                    audio_data = frame.to_ndarray()
                    
                    if audio_data.ndim == 2:
                        audio_data = audio_data[0] # Mono
                    
                    if audio_data.dtype == np.float32:
                        audio_data = (audio_data * 32767).astype(np.int16)
                    elif audio_data.dtype != np.int16:
                        audio_data = audio_data.astype(np.int16)
                        
                    yield (frame.rate, 1, audio_data.tobytes())
                    
        except Exception as e:
            print(f"[Audio Error] Generation failed: {e}")

    async def play_audio(self, text: str):
        """
        Directly plays the audio on the server's speakers using PyAudio.
        Now non-blocking using asyncio.to_thread.
        """
        if not text: return
        
        # Lazy init the lock if it doesn't exist (ensures it's on the right loop)
        if self.audio_lock is None:
            self.audio_lock = asyncio.Lock()

        async with self.audio_lock:
            p = pyaudio.PyAudio()
            stream = None
            try:
                # We iterate the generator asynchronously
                i = 0
                async for chunk in self.stream_tts(text):
                    # stream_tts yields (rate, channels, data_bytes)
                    sample_rate, channels, audio_bytes = chunk
                    
                    if i == 0:
                        # Ensure we open as Int16, dynamic channels
                        stream = p.open(format=pyaudio.paInt16, channels=channels, rate=sample_rate, output=True)
                    
                    if stream and len(audio_bytes) > 0:
                        await asyncio.to_thread(stream.write, audio_bytes)
                    
                    i += 1
            except Exception as e:
                print(f"[Audio Error] Playback failed: {e}")
            finally:
                if stream:
                    stream.stop_stream()
                    stream.close()
                p.terminate()

    async def process_input(self, audio_data) -> str:
        """Transcribes microphone input."""
        # This mirrors the 'echo' function logic from the original script
        try:
            prompt = self.stt_model.stt(audio_data)
            return prompt
        except Exception as e:
            print(f"[Audio Error] STT failed: {e}")
            return ""