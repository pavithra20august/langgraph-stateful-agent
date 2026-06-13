"""
Graph Assembly — Where the state machine comes together.

This is the CORE of LangGraph: we declare nodes, wire them
with edges (fixed and conditional), and compile into a
runnable graph.

The compiled graph IS the state machine. Each invocation
walks through nodes based on the edges we define here.
"""

from langgraph.graph import StateGraph, START, END
from state import ResearchState
from nodes import (
    planner,
    researcher,
    evaluator,
    next_query,
    writer,
    reviewer,
    human_gate,
    finalizer,
)
from edges import should_continue_research, should_revise


def build_graph() -> StateGraph:
    """Construct and compile the research agent graph.

    Visual representation:

    START
      │
      ▼
    planner
      │
      ▼
    researcher ◄─── next_query
      │                 ▲
      ▼                 │
    evaluator ──────────┘  (conditional: more queries?)
      │
      │ (sufficient or exhausted)
      ▼
    writer ◄────────┐
      │             │
      ▼             │
    reviewer ───────┘  (conditional: needs revision?)
      │
      │ (approved)
      ▼
    human_gate
      │
      ▼
    finalizer
      │
      ▼
     END
    """

    # Step 1: Create a StateGraph with our state schema
    graph = StateGraph(ResearchState)

    # Step 2: Add all nodes
    graph.add_node("planner", planner)
    graph.add_node("researcher", researcher)
    graph.add_node("evaluator", evaluator)
    graph.add_node("next_query", next_query)
    graph.add_node("writer", writer)
    graph.add_node("reviewer", reviewer)
    graph.add_node("human_gate", human_gate)
    graph.add_node("finalizer", finalizer)

    # Step 3: Add fixed edges (always go from A → B)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "evaluator")
    graph.add_edge("next_query", "researcher")  # loop back
    graph.add_edge("writer", "reviewer")
    graph.add_edge("human_gate", "finalizer")
    graph.add_edge("finalizer", END)

    # Step 4: Add conditional edges (dynamic routing)
    graph.add_conditional_edges(
        "evaluator",
        should_continue_research,
        {
            "next_query": "next_query",
            "writer": "writer",
        },
    )

    graph.add_conditional_edges(
        "reviewer",
        should_revise,
        {
            "writer": "writer",
            "human_gate": "human_gate",
        },
    )

    # Step 5: Compile the graph
    return graph.compile()
