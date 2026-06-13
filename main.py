"""
Deep Research Agent — A Stateful Agent Built with LangGraph

This agent takes a topic, plans research queries, searches the web
iteratively, evaluates findings, writes a report, reviews it for
quality, and asks for human approval — all orchestrated as a
state machine.

Run:
    python main.py

Or with a custom topic:
    python main.py "quantum computing breakthroughs 2025"
"""

import sys
from dotenv import load_dotenv

load_dotenv()

from graph import build_graph


def run_agent(topic: str) -> str:
    print("=" * 60)
    print("🤖 DEEP RESEARCH AGENT")
    print(f"   Topic: {topic}")
    print("=" * 60)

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

    result = graph.invoke(initial_state)

    print("\n" + "=" * 60)
    print("📄 FINAL REPORT")
    print("=" * 60)
    print(result["final_report"])
    print("=" * 60)
    print(f"Status: {result['status']}")
    print(f"Total findings: {len(result['findings'])}")
    print(f"Iterations: {result['iteration']}")
    print(f"Revisions: {result['revision_count']}")
    print("=" * 60)

    return result["final_report"]


if __name__ == "__main__":
    topic = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "The current state and future of AI agents in 2025"
    )
    run_agent(topic)
