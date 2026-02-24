"""
INFRASTRUCTURE: Network Adapter (Unity).

How it works:
1.  Starts a WebSocket server on the configured port.
2.  Accepts connections from the Unity Game Client.
3.  Receives raw JSON messages and invokes the `message_handler` callback (in `main.py`).
4.  Handles connection errors gracefully.
"""

import asyncio
import json
import websockets
from typing import Callable, Awaitable
from ...config import settings
from ...core.events import GameEvent

class UnityWebSocketServer:
    def __init__(self, message_handler: Callable[[str], Awaitable[None]]):
        self.host = settings.UNITY_WEBSOCKET_HOST
        self.port = settings.UNITY_WEBSOCKET_PORT
        self.handler = message_handler
        self.server = None

    async def _handle_connection(self, websocket):
        print(f"[Network] Unity Connected: {websocket.remote_address}")
        try:
            async for message in websocket:
                # We offload the processing to the callback provided by main.py
                await self.handler(message)
        except websockets.exceptions.ConnectionClosedOK:
            print("[Network] Unity Disconnected (Graceful)")
        except Exception as e:
            print(f"[Network] Error: {e}")

    async def start(self):
        print(f"[Network] Starting Server on ws://{self.host}:{self.port}")
        self.server = await websockets.serve(self._handle_connection, self.host, self.port)
        await asyncio.Future() # Run forever