"""
FastAPI backend — serves the frontend and streams agent events via SSE.

Run:
    python api.py
    → http://localhost:8000
"""

import uuid
import threading

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sse_starlette.sse import EventSourceResponse
from pydantic import BaseModel

import event_bus
from graph import build_graph

app = FastAPI()


class ResearchRequest(BaseModel):
    topic: str


class ApprovalRequest(BaseModel):
    approved: bool


def _run_agent(session_id: str, topic: str):
    try:
        graph = build_graph()
        initial_state = {
            "topic": topic,
            "research_queries": [],
            "current_query_index": 0,
            "findings": [],
            "iteration": 0,
            "max_iterations": 10,
            "is_sufficient": False,
            "draft_report": "",
            "review_feedback": "",
            "revision_count": 0,
            "max_revisions": 2,
            "final_report": "",
            "status": "starting",
            "human_approved": False,
        }
        config = {"configurable": {"session_id": session_id}}
        graph.invoke(initial_state, config)
    except Exception as e:
        event_bus.emit(session_id, "error", "system", {"message": str(e)})


@app.post("/api/research")
def start_research(req: ResearchRequest):
    session_id = str(uuid.uuid4())[:8]
    event_bus.create_session(session_id)
    thread = threading.Thread(target=_run_agent, args=(session_id, req.topic), daemon=True)
    thread.start()
    return {"session_id": session_id}


@app.get("/api/research/{session_id}/stream")
async def stream_events(session_id: str):
    def generate():
        for event_data in event_bus.listen(session_id):
            yield {"event": "message", "data": event_data}
        event_bus.cleanup(session_id)

    return EventSourceResponse(generate())


@app.post("/api/research/{session_id}/approve")
def approve_research(session_id: str, req: ApprovalRequest):
    event_bus.approve(session_id, req.approved)
    return {"ok": True}


app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)
