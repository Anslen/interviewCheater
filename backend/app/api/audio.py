# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

"""Audio API router for real-time speech-to-text."""

import asyncio
import base64
import json
import logging
import os

import dashscope
from dashscope.audio.qwen_omni import (
    OmniRealtimeConversation,
    OmniRealtimeCallback,
    AudioFormat,
    MultiModality,
)
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.config import settings
from app.services.ai_service import LLMService

router = APIRouter(prefix="/audio", tags=["Audio Transcription"])
logger = logging.getLogger(__name__)


class StreamRecognitionCallback(OmniRealtimeCallback):
    """Callback for handling real-time ASR events from Dashscope Qwen Omni."""

    def __init__(self, websocket: WebSocket, loop: asyncio.AbstractEventLoop):
        self.websocket = websocket
        self.loop = loop
        self.conversation = None

    def on_open(self) -> None:
        logger.info("Dashscope ASR connection opened.")
        asyncio.run_coroutine_threadsafe(
            self.websocket.send_json({"event": "connected", "message": "ASR engine ready."}),
            self.loop,
        )

    def on_close(self, close_status_code, close_msg) -> None:
        logger.info(f"Dashscope ASR connection closed: code {close_status_code}, msg {close_msg}")

    async def process_qa_results(self, transcript: str) -> None:
        """Process transcribed text to extract questions and answer them concurrently."""
        try:
            llm_service = LLMService()
            # Send an indicator that we are analyzing
            await self.websocket.send_json(
                {"event": "qa_status", "message": "Analyzing question..."}
            )

            qa_results = await llm_service.process_interviewer_transcript(transcript)

            if qa_results:
                await self.websocket.send_json({"event": "qa_results", "data": qa_results})
            else:
                await self.websocket.send_json(
                    {"event": "qa_status", "message": "No questions detected."}
                )
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(f"Error in processing QA results: {e}")
            try:
                await self.websocket.send_json(
                    {"event": "error", "message": f"QA Processing failed: {str(e)}"}
                )
            except Exception:
                pass

    def on_event(self, response) -> None:
        try:
            if isinstance(response, str):
                response = json.loads(response)

            event_type = response.get("type", "")

            # 根据千问实时语音识别文档解析回调事件：
            if event_type == "conversation.item.input_audio_transcription.text":
                # Some API versions return 'text', others use 'stash'
                text = response.get("text", response.get("stash", ""))
                if text:
                    asyncio.run_coroutine_threadsafe(
                        self.websocket.send_json(
                            {"event": "transcription", "text": text, "is_final": False}
                        ),
                        self.loop,
                    )
            elif event_type == "conversation.item.input_audio_transcription.completed":
                text = response.get("transcript", "")
                if text:
                    asyncio.run_coroutine_threadsafe(
                        self.websocket.send_json(
                            {"event": "transcription", "text": text, "is_final": True}
                        ),
                        self.loop,
                    )

                    # Launch concurrent process for question extraction and QA answering
                    asyncio.run_coroutine_threadsafe(
                        self.process_qa_results(text),
                        self.loop,
                    )
            elif event_type == "error":
                err_msg = response.get("error", {}).get("message", "Unknown error")
                logger.error(f"Dashscope ASR error: {err_msg}")
                asyncio.run_coroutine_threadsafe(
                    self.websocket.send_json({"event": "error", "message": err_msg}), self.loop
                )
        except Exception as e:
            logger.error(f"Error parsing on_event message: {e}")


@router.websocket("/stream")
async def audio_stream_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time audio transcription."""
    await websocket.accept()
    loop = asyncio.get_running_loop()
    callback = StreamRecognitionCallback(websocket, loop)

    model = os.getenv(
        "DASHSCOPE_MODEL",
        getattr(settings, "DASHSCOPE_MODEL", "qwen3-asr-flash-realtime-2026-02-10"),
    )
    api_key = os.getenv("DASHSCOPE_API_KEY", getattr(settings, "DASHSCOPE_API_KEY", ""))

    if not api_key:
        logger.error("DASHSCOPE_API_KEY is not set.")
        await websocket.close(code=1011, reason="API key is missing")
        return

    dashscope.api_key = api_key

    # Passing url to connect successfully and avoiding unnecessary manual headers override
    recognition = OmniRealtimeConversation(
        model=model,
        api_key=api_key,  # pass the api_key directly here
        url="wss://dashscope.aliyuncs.com/api-ws/v1/realtime",
        callback=callback,
    )

    # 注入自身到回调
    callback.conversation = recognition

    try:
        recognition.connect()
        # Keep a small buffer to avoid overwhelming the SDK's internal loop
        # Sending chunks too fast can sometimes cause the SDK's websocket to drop without error
        chunk_counter = 0

        recognition.update_session(
            output_modalities=[MultiModality.TEXT],
            input_audio_format=AudioFormat.PCM_16000HZ_MONO_16BIT,
            enable_input_audio_transcription=True,
            enable_turn_detection=True,
            turn_detection_type="server_vad",
            turn_detection_threshold=0.0,
            turn_detection_silence_duration_ms=400,
        )
    except Exception as e:
        logger.error(f"Session update failed: {e}")
        await websocket.close(code=1011, reason="Server session setup failed")
        return

    try:
        while True:
            data = await websocket.receive_bytes()
            if data:
                audio_b64 = base64.b64encode(data).decode("utf-8")
                recognition.append_audio(audio_b64)

                # Tiny yield to prevent CPU starvation and allow the SDK callback thread to breathe
                chunk_counter += 1
                if chunk_counter % 5 == 0:
                    await asyncio.sleep(0.01)
    except WebSocketDisconnect:
        logger.info("Client disconnected from WebSocket stream.")
    except Exception as e:
        logger.error(f"WebSocket processing error: {str(e)}")
    finally:
        try:
            recognition.close()
        except Exception:
            pass
