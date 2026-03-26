"""WebSocket Conversation endpoint — connects frontend to LangGraph agent"""

import asyncio
import json
import time
import uuid
from typing import Dict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from loguru import logger

router = APIRouter()

# Active sessions
active_sessions: Dict[str, dict] = {}


@router.websocket("/conversation")
async def conversation_ws(websocket: WebSocket):
    """
    Main WebSocket endpoint for AI agent conversation.
    
    Protocol:
    - Client sends: {"type": "text"|"language", "content": "..."} or binary audio chunks
    - Server sends: {"type": "message"|"typing"|"properties"|"appointment_slots"|"lifestyle_insight"|"agent_action"|"language_prompt", "data": ...}
    """
    await websocket.accept()
    session_id = str(uuid.uuid4())
    logger.info(f"🔌 New conversation session: {session_id}")

    # Initialize activity logger for this session
    from agent.activity_logger import set_session as set_log_session, log as alog
    set_log_session(session_id)
    alog("ws", "websocket_connected", {"session_id": session_id})

    # Initialize session
    active_sessions[session_id] = {
        "start_time": time.time(),
        "messages": [],
        "language": None,  # Set when user chooses
    }

    try:
        # Import agent graph (lazy to avoid circular imports)
        from agent.graph import create_agent_graph, run_conversation_turn

        graph = create_agent_graph()
        state = None
        session_language = None  # Track language for this session

        # Send language selection prompt instead of auto-greeting
        await websocket.send_json({
            "type": "language_prompt",
            "data": {
                "message_en": "Welcome to LuxeEstates! Please choose your language:",
                "message_ar": "أهلاً بك في لوكس إستيتس! يرجى اختيار اللغة:",
                "options": [
                    {"code": "en", "label": "English", "label_ar": "الإنجليزية"},
                    {"code": "ar", "label": "العربية", "label_ar": "Arabic"},
                ],
            },
        })

        # Conversation loop
        while True:
            data = await websocket.receive()

            if "text" in data:
                msg = json.loads(data["text"])
                msg_type = msg.get("type", "text")

                # ── Language selection ──
                if msg_type == "language":
                    session_language = msg.get("content", "en")
                    if session_language not in ("en", "ar"):
                        session_language = "en"
                    active_sessions[session_id]["language"] = session_language
                    logger.info(f"🌐 Language selected [{session_id[:8]}]: {session_language}")

                    # Now run the greeting with the chosen language
                    state, events = await run_conversation_turn(
                        graph, state, None, session_id, language=session_language
                    )
                    for event in events:
                        await websocket.send_json(event)
                    continue

                # ── Regular text message ──
                user_text = msg.get("content", "")
                if not user_text.strip():
                    continue

                logger.info(f"👤 User [{session_id[:8]}]: {user_text}")

                # Send typing indicator
                await websocket.send_json({"type": "typing", "data": True})

                # Run agent turn
                state, events = await run_conversation_turn(
                    graph, state, user_text, session_id, language=session_language
                )

                # Stop typing
                await websocket.send_json({"type": "typing", "data": False})

                # Send all events
                for event in events:
                    await websocket.send_json(event)
                    # Small delay between events for visual effect
                    if event.get("type") in ["properties", "lifestyle_insight", "appointment_slots"]:
                        await asyncio.sleep(0.3)

                # Check if conversation ended
                if state and state.get("stage") == "ended":
                    await websocket.send_json({
                        "type": "conversation_end",
                        "data": {"session_id": session_id}
                    })
                    break

            elif "bytes" in data:
                # Audio data — route to STT service
                audio_bytes = data["bytes"]
                try:
                    from services.stt import transcribe_audio
                    text = await asyncio.to_thread(
                        transcribe_audio, audio_bytes, language=session_language
                    )
                    if text and text.strip():
                        logger.info(f"🎤 Transcribed [{session_id[:8]}]: {text}")

                        await websocket.send_json({"type": "transcription", "data": text})
                        await websocket.send_json({"type": "typing", "data": True})

                        state, events = await run_conversation_turn(
                            graph, state, text, session_id, language=session_language
                        )

                        await websocket.send_json({"type": "typing", "data": False})

                        for event in events:
                            await websocket.send_json(event)
                            if event.get("type") in ["properties", "lifestyle_insight", "appointment_slots"]:
                                await asyncio.sleep(0.3)

                        if state and state.get("stage") == "ended":
                            await websocket.send_json({
                                "type": "conversation_end",
                                "data": {"session_id": session_id}
                            })
                            break
                except Exception as e:
                    logger.error(f"STT error: {e}")

    except WebSocketDisconnect:
        logger.info(f"🔌 Session {session_id[:8]} disconnected")
    except Exception as e:
        import traceback
        logger.error(f"❌ Conversation error: {e}\n{traceback.format_exc()}")
        try:
            await websocket.send_json({"type": "error", "data": str(e)})
        except:
            pass
    finally:
        # Save conversation to DB
        if session_id in active_sessions:
            try:
                from agent.graph import save_conversation
                await save_conversation(session_id, state)
            except Exception as e:
                logger.error(f"Failed to save conversation: {e}")
            del active_sessions[session_id]
