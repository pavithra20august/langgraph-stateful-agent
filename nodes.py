"""
Nodes — Each function here is a STATE MACHINE NODE.

A node takes the current state, does some work, and returns
a partial state update (only the keys that changed).
LangGraph merges the update into the full state automatically.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import RunnableConfig
from tools import web_search
from prompts import PLANNER_PROMPT, EVALUATOR_PROMPT, WRITER_PROMPT, REVIEWER_PROMPT
import event_bus

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)


def _sid(config: RunnableConfig) -> str | None:
    return config.get("configurable", {}).get("session_id")


def _emit(config: RunnableConfig, event_type: str, node: str, data: dict | None = None):
    sid = _sid(config)
    if sid:
        event_bus.emit(sid, event_type, node, data)


# ─── Node 1: PLANNER ────────────────────────────────────────────────

def planner(state: dict, config: RunnableConfig) -> dict:
    _emit(config, "node_start", "planner", {"topic": state["topic"]})

    response = llm.invoke(PLANNER_PROMPT.format(topic=state["topic"]))
    content = response.content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    queries = json.loads(content)

    _emit(config, "node_end", "planner", {"queries": queries})

    return {
        "research_queries": queries,
        "current_query_index": 0,
        "iteration": 0,
        "findings": [],
        "is_sufficient": False,
        "revision_count": 0,
        "status": "planning_complete",
    }


# ─── Node 2: RESEARCHER ─────────────────────────────────────────────

def researcher(state: dict, config: RunnableConfig) -> dict:
    idx = state["current_query_index"]
    query = state["research_queries"][idx]
    iteration = state["iteration"] + 1

    _emit(config, "node_start", "researcher", {"query": query, "iteration": iteration})

    results = web_search.invoke(query)

    new_findings = [
        {
            "query": query,
            "iteration": iteration,
            "title": r["title"],
            "url": r["url"],
            "content": r["content"],
        }
        for r in results
    ]

    _emit(config, "node_end", "researcher", {
        "count": len(new_findings),
        "findings": [{"title": f["title"], "url": f["url"]} for f in new_findings],
    })

    return {
        "findings": new_findings,
        "iteration": iteration,
        "status": "researching",
    }


# ─── Node 3: EVALUATOR ──────────────────────────────────────────────

def evaluator(state: dict, config: RunnableConfig) -> dict:
    _emit(config, "node_start", "evaluator", {"total_findings": len(state["findings"])})

    findings_summary = "\n".join(
        f"- [{f['title']}] {f['content'][:150]}..."
        for f in state["findings"][-10:]
    )

    response = llm.invoke(
        EVALUATOR_PROMPT.format(
            topic=state["topic"],
            queries=state["research_queries"],
            completed=state["current_query_index"] + 1,
            num_findings=len(state["findings"]),
            findings_summary=findings_summary,
        )
    )

    is_sufficient = response.content.strip().startswith("SUFFICIENT")
    reason = response.content.strip()

    _emit(config, "node_end", "evaluator", {
        "sufficient": is_sufficient,
        "reason": reason,
    })

    return {
        "is_sufficient": is_sufficient,
        "status": "evaluated",
    }


# ─── Node 4: NEXT QUERY ─────────────────────────────────────────────

def next_query(state: dict, config: RunnableConfig) -> dict:
    new_index = state["current_query_index"] + 1
    total = len(state["research_queries"])

    _emit(config, "node_start", "next_query", {"index": new_index, "total": total})
    _emit(config, "node_end", "next_query", {"index": new_index, "total": total})

    return {
        "current_query_index": new_index,
        "status": "next_query",
    }


# ─── Node 5: WRITER ─────────────────────────────────────────────────

def writer(state: dict, config: RunnableConfig) -> dict:
    revision = state.get("revision_count", 0)
    _emit(config, "node_start", "writer", {"revision": revision})

    findings_text = "\n\n".join(
        f"### {f['title']}\nSource: {f['url']}\n{f['content']}"
        for f in state["findings"]
    )

    revision_note = ""
    if revision > 0 and state.get("review_feedback"):
        revision_note = (
            f"IMPORTANT — Reviewer feedback to address:\n{state['review_feedback']}"
        )

    response = llm.invoke(
        WRITER_PROMPT.format(
            topic=state["topic"],
            findings=findings_text,
            revision_note=revision_note,
        )
    )

    _emit(config, "node_end", "writer", {
        "chars": len(response.content),
        "report": response.content,
    })

    return {
        "draft_report": response.content,
        "status": "draft_complete",
    }


# ─── Node 6: REVIEWER ───────────────────────────────────────────────

def reviewer(state: dict, config: RunnableConfig) -> dict:
    _emit(config, "node_start", "reviewer", {})

    response = llm.invoke(
        REVIEWER_PROMPT.format(
            topic=state["topic"],
            draft=state["draft_report"],
        )
    )

    content = response.content.strip()
    approved = content.startswith("APPROVED")
    feedback = "" if approved else content.replace("REVISE:", "").strip()

    _emit(config, "node_end", "reviewer", {
        "approved": approved,
        "feedback": feedback,
    })

    return {
        "review_feedback": feedback,
        "revision_count": state.get("revision_count", 0) + 1,
        "status": "approved" if approved else "needs_revision",
    }


# ─── Node 7: HUMAN GATE ─────────────────────────────────────────────

def human_gate(state: dict, config: RunnableConfig) -> dict:
    sid = _sid(config)

    if sid:
        _emit(config, "awaiting_approval", "human_gate", {
            "report": state["draft_report"],
        })
        approved = event_bus.wait_for_approval(sid)
    else:
        print("\n🧑 HUMAN GATE: Report ready for your review.")
        print("=" * 60)
        print(state["draft_report"][:500])
        if len(state["draft_report"]) > 500:
            print(f"\n   ... ({len(state['draft_report']) - 500} more characters)")
        print("=" * 60)
        approval = input("\n👉 Approve this report? (yes/no): ").strip().lower()
        approved = approval in ("yes", "y")

    _emit(config, "node_end", "human_gate", {"approved": approved})

    return {
        "human_approved": approved,
        "status": "human_reviewed",
    }


# ─── Node 8: FINALIZER ──────────────────────────────────────────────

def finalizer(state: dict, config: RunnableConfig) -> dict:
    approved = state.get("human_approved")
    _emit(config, "node_start", "finalizer", {"approved": approved})

    if approved:
        result = {
            "final_report": state["draft_report"],
            "status": "complete",
        }
    else:
        result = {
            "final_report": "Report was not approved by the user.",
            "status": "rejected",
        }

    _emit(config, "complete", "finalizer", {"status": result["status"]})
    return result
