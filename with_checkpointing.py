"""
Checkpointing — Persist and resume agent state.

This is one of LangGraph's killer features: you can save the
state machine's state at any point and resume later. This enables:
  - Crash recovery
  - Human-in-the-loop with async approval
  - Time-travel debugging (rewind to any state)
"""

from dotenv import load_dotenv

load_dotenv()

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from state import ResearchState
from nodes import planner, researcher, evaluator, next_query, writer, reviewer, finalizer
from edges import should_continue_research, should_revise


def build_graph_with_checkpointing():
    graph = StateGraph(ResearchState)

    graph.add_node("planner", planner)
    graph.add_node("researcher", researcher)
    graph.add_node("evaluator", evaluator)
    graph.add_node("next_query", next_query)
    graph.add_node("writer", writer)
    graph.add_node("reviewer", reviewer)
    graph.add_node("finalizer", finalizer)

    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "evaluator")
    graph.add_edge("next_query", "researcher")
    graph.add_edge("writer", "reviewer")
    graph.add_edge("finalizer", END)

    graph.add_conditional_edges(
        "evaluator",
        should_continue_research,
        {"next_query": "next_query", "writer": "writer"},
    )

    graph.add_conditional_edges(
        "reviewer",
        should_revise,
        {"writer": "writer", "human_gate": "finalizer"},
    )

    # Compile WITH a checkpointer — this enables persistence
    memory = MemorySaver()
    return graph.compile(checkpointer=memory)


def run_with_checkpointing():
    graph = build_graph_with_checkpointing()

    # thread_id groups related invocations together
    config = {"configurable": {"thread_id": "research-session-1"}}

    initial_state = {
        "topic": "LangGraph state machines and their applications",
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

    print("🚀 Running with checkpointing enabled...\n")
    result = graph.invoke(initial_state, config)

    # Inspect saved state snapshots
    print("\n📸 State snapshots saved:")
    for i, snapshot in enumerate(graph.get_state_history(config)):
        node = snapshot.metadata.get("source", "unknown")
        step = snapshot.metadata.get("step", "?")
        print(f"  Step {step}: {node} → status={snapshot.values.get('status', '?')}")
        if i >= 15:
            print("  ... (more snapshots available)")
            break

    print(f"\n✅ Final status: {result['status']}")
    print(f"   Thread ID: research-session-1")
    print("   (State is persisted — you can resume this session!)")


if __name__ == "__main__":
    run_with_checkpointing()
