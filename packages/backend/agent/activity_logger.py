"""
Activity Logger — Full transparency into every backend operation.

Captures LLM prompts/responses, tool calls, routing decisions, data extraction,
state transitions, RAG queries, database queries, and more. Sends everything
to the frontend as debug_log events via WebSocket.

Categories: ws, node, llm, tool, routing, extract, rag, db, state, error
"""

import time
import threading
from typing import Dict, List, Any, Optional

_lock = threading.Lock()
_session_logs: Dict[str, List[dict]] = {}
_current_session = threading.local()
# Module-level fallback: tool functions run inside ThreadPoolExecutor which
# spawns a NEW thread — the thread-local `_current_session` is empty there.
# We keep a module-level fallback so those threads can still log.
_fallback_session_id: Optional[str] = None


def set_session(session_id: str):
    """Set the active session for this thread AND the module-level fallback."""
    global _fallback_session_id
    _current_session.id = session_id
    _fallback_session_id = session_id
    with _lock:
        if session_id not in _session_logs:
            _session_logs[session_id] = []


def log(category: str, action: str, details: dict = None, node: str = None):
    """
    Log an activity for the current session.

    Categories:
        ws        — WebSocket events (connect, message received, event sent)
        node      — Node entry / exit
        llm       — LLM prompt sent / response received
        tool      — Tool invocation / result
        routing   — Intent classification & routing decisions
        extract   — Data extraction from user messages
        rag       — RAG / vector search queries & results
        db        — Database queries (SELECT / INSERT / UPDATE / COMMIT)
        state     — State transitions (stage changes)
        error     — Errors
    """
    # Try thread-local first, fall back to module-level for worker threads
    session_id = getattr(_current_session, 'id', None) or _fallback_session_id
    if not session_id:
        return

    entry = {
        "ts": round(time.time() * 1000),
        "cat": category,
        "action": action,
        "node": node or "",
        "details": details or {},
    }
    with _lock:
        _session_logs.setdefault(session_id, []).append(entry)


def flush(session_id: str) -> List[dict]:
    """Return and clear all accumulated logs for a session."""
    with _lock:
        return _session_logs.pop(session_id, [])


def cleanup(session_id: str):
    """Remove all data for a session."""
    with _lock:
        _session_logs.pop(session_id, None)


# ── Convenience helpers ──────────────────────────────────

def log_llm_call(prompt: str, node: str, model: str = ""):
    """Log an LLM prompt being sent."""
    log("llm", "prompt_sent", {
        "prompt": prompt,
        "model": model,
        "prompt_length": len(prompt),
    }, node=node)


def log_llm_response(response_text: str, node: str, duration_ms: int = 0):
    """Log an LLM response received."""
    log("llm", "response_received", {
        "response": response_text,
        "response_length": len(response_text),
        "duration_ms": duration_ms,
    }, node=node)


def log_tool_call(tool_name: str, args: dict, node: str):
    """Log a tool invocation."""
    log("tool", "invoked", {
        "tool": tool_name,
        "args": _safe_serialize(args),
    }, node=node)


def log_tool_result(tool_name: str, result_summary: str, node: str, duration_ms: int = 0):
    """Log a tool result."""
    log("tool", "result", {
        "tool": tool_name,
        "result": result_summary[:2000],
        "duration_ms": duration_ms,
    }, node=node)


def log_node_enter(node: str, extra: dict = None):
    """Log entering a graph node."""
    log("node", "enter", extra or {}, node=node)


def log_node_exit(node: str, extra: dict = None):
    """Log exiting a graph node."""
    log("node", "exit", extra or {}, node=node)


def _safe_serialize(obj):
    """Safely serialize for logging — avoid explosions on non-serializable types."""
    if isinstance(obj, dict):
        return {k: _safe_serialize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_safe_serialize(i) for i in obj]
    if isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    return str(obj)
