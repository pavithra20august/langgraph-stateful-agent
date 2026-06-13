"""
Event Bus — bridges the LangGraph thread to the SSE stream.

Each research session gets its own queue. Nodes push events,
the SSE endpoint consumes them.
"""

import json
import threading
from queue import Queue, Empty


_sessions: dict[str, dict] = {}
_lock = threading.Lock()


def create_session(session_id: str):
    with _lock:
        _sessions[session_id] = {
            "queue": Queue(),
            "approval_event": threading.Event(),
            "approved": False,
        }


def emit(session_id: str, event_type: str, node: str = "", data: dict | None = None):
    with _lock:
        session = _sessions.get(session_id)
    if not session:
        return
    event = {"type": event_type, "node": node, "data": data or {}}
    session["queue"].put(event)


def listen(session_id: str):
    with _lock:
        session = _sessions.get(session_id)
    if not session:
        return
    q = session["queue"]
    while True:
        try:
            event = q.get(timeout=120)
            yield json.dumps(event)
            if event["type"] in ("complete", "error"):
                break
        except Empty:
            yield json.dumps({"type": "heartbeat"})


def wait_for_approval(session_id: str) -> bool:
    with _lock:
        session = _sessions.get(session_id)
    if not session:
        return False
    session["approval_event"].wait()
    return session["approved"]


def approve(session_id: str, approved: bool):
    with _lock:
        session = _sessions.get(session_id)
    if not session:
        return
    session["approved"] = approved
    session["approval_event"].set()


def cleanup(session_id: str):
    with _lock:
        _sessions.pop(session_id, None)
