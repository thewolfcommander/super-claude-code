"""WebSocket endpoint for real-time chat with Claude Code."""

import json
import logging
import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from core.claude_manager import claude_manager
from core.ws_manager import ws_manager
from features.chat.models import ChatInterruptPayload, ChatSendPayload, SessionResumePayload
from features.chat.service import handle_chat_send

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws/chat")
async def chat_websocket(websocket: WebSocket):
    client_id = str(uuid.uuid4())
    await ws_manager.connect(client_id, websocket)

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                await ws_manager.send_json(client_id, {
                    "type": "error",
                    "payload": {"code": "INVALID_JSON", "message": "Could not parse message"},
                })
                continue

            msg_type = data.get("type", "")
            payload = data.get("payload", {})
            request_id = data.get("requestId", "")

            if msg_type == "chat.send":
                await _handle_chat_send(client_id, payload, request_id)

            elif msg_type == "session.resume":
                await _handle_session_resume(client_id, payload, request_id)

            elif msg_type == "chat.interrupt":
                await _handle_interrupt(client_id, payload, request_id)

            elif msg_type == "ping":
                await ws_manager.send_json(client_id, {"type": "pong"})

            else:
                await ws_manager.send_json(client_id, {
                    "type": "error",
                    "payload": {"code": "UNKNOWN_TYPE", "message": f"Unknown type: {msg_type}"},
                    "requestId": request_id,
                })

    except WebSocketDisconnect:
        logger.info(f"Client {client_id} disconnected")
    except Exception as e:
        logger.error(f"WebSocket error for {client_id}: {e}")
    finally:
        ws_manager.disconnect(client_id)


async def _handle_chat_send(client_id: str, payload: dict, request_id: str):
    try:
        data = ChatSendPayload(**payload)
    except Exception as e:
        await ws_manager.send_json(client_id, {
            "type": "error",
            "payload": {"code": "INVALID_PAYLOAD", "message": str(e)},
            "requestId": request_id,
        })
        return

    project_dir = data.project_dir or "."

    async for message in handle_chat_send(
        prompt=data.prompt,
        project_dir=project_dir,
        session_id=data.session_id,
        model=data.model,
        permission_mode=data.permission_mode,
        system_prompt=data.system_prompt,
        allowed_tools=data.allowed_tools,
        max_turns=data.max_turns,
        max_budget_usd=data.max_budget_usd,
    ):
        message["requestId"] = request_id
        await ws_manager.send_json(client_id, message)


async def _handle_session_resume(client_id: str, payload: dict, request_id: str):
    try:
        data = SessionResumePayload(**payload)
    except Exception as e:
        await ws_manager.send_json(client_id, {
            "type": "error",
            "payload": {"code": "INVALID_PAYLOAD", "message": str(e)},
            "requestId": request_id,
        })
        return

    async for message in claude_manager.resume_session(
        session_id=data.session_id,
        prompt=data.prompt,
        fork=data.fork_session,
    ):
        message["requestId"] = request_id
        await ws_manager.send_json(client_id, message)


async def _handle_interrupt(client_id: str, payload: dict, request_id: str):
    session_id = payload.get("session_id", "")
    success = claude_manager.interrupt_session(session_id)
    await ws_manager.send_json(client_id, {
        "type": "chat.interrupted",
        "payload": {"sessionId": session_id, "success": success},
        "requestId": request_id,
    })
