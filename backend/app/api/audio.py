"""Audio API router for real-time speech-to-text."""

import asyncio
import json
import logging
import os
from typing import Any

import dashscope
from dashscope.audio.asr import Recognition, RecognitionCallback, RecognitionResult
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.config import settings

router = APIRouter(prefix="/audio", tags=["Audio Transcription"])
logger = logging.getLogger(__name__)

# Initialize Dashscope API key
dashscope.api_key = os.getenv("DASHSCOPE_API_KEY", settings.API_KEY)


class StreamRecognitionCallback(RecognitionCallback):
    """Callback for handling real-time ASR events from Dashscope."""

    def __init__(self, websocket: WebSocket, loop: asyncio.AbstractEventLoop):
        self.websocket = websocket
        self.loop = loop

    def on_open(self) -> None:
        logger.info("Dashscope ASR connection opened.")
        asyncio.run_coroutine_threadsafe(
            self.websocket.send_json({"event": "connected", "message": "ASR engine ready."}), 
            self.loop
        )

    def on_close(self) -> None:
        logger.info("Dashscope ASR connection closed.")

    def on_event(self, result: RecognitionResult) -> None:
        sentence = result.get_sentence()
        if sentence and 'text' in sentence:
            # We forward what we got to the frontend exactly
            # Dashscope real-time paraformer usually streams partial/full text
            data = {
                "event": "transcription",
                "text": sentence['text'],
                # You can identify if the sentence is final if the API provides it or using heuristics
                "is_final": sentence.get('end_time') is not None
            }
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json(data), 
                self.loop
            )

    def on_error(self, message: str) -> None:
        logger.error(f"Dashscope ASR error: {message}")
        asyncio.run_coroutine_threadsafe(
            self.websocket.send_json({"event": "error", "message": message}), 
            self.loop
        )


@router.websocket("/stream")
async def audio_stream_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time audio transcription.
    The frontend should stream PCM 16kHz binary data to this WebSocket.
    """
    if not dashscope.api_key:
        await websocket.close(code=1011, reason="API key is missing")
        return

    await websocket.accept()
    loop = asyncio.get_running_loop()
    callback = StreamRecognitionCallback(websocket, loop)
    
    # Initialize Dashscope Recognition
    # paraformer-realtime-v1 handles live streaming speech to text
    recognition = Recognition(
        model='paraformer-realtime-v1',
        format='pcm',
        sample_rate=16000,
        callback=callback
    )
    
    # Start recognition (establishes WS to Aliyun in a background thread)
    recognition.start()
    
    try:
        while True:
            # Receive binary chunk from frontend (e.g. 100ms PCM 16-bit)
            data = await websocket.receive_bytes()
            if data:
                recognition.send_audio_frame(data)
    except WebSocketDisconnect:
        logger.info("Client disconnected from WebSocket stream.")
    except Exception as e:
        logger.error(f"WebSocket processing error: {str(e)}")
    finally:
        # Gracefully stop the recognizer when client disconnects
        try:
            recognition.stop()
        except:
            pass
