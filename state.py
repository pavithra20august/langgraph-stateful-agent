"""
State Definition — The heart of every LangGraph agent.

This is where we define WHAT data flows through our state machine.
Think of it as the "memory" the agent carries between every step.

Key concept: LangGraph uses TypedDict to define a strict schema
for state. Each node reads from and writes to this shared state.
"""

import operator
from typing import Annotated, TypedDict


class ResearchState(TypedDict):
    # --- Input ---
    topic: str

    # --- Planning ---
    research_queries: list[str]
    current_query_index: int

    # --- Research loop ---
    # Annotated with operator.add so each node APPENDS to the list
    # instead of overwriting it. This is how state accumulates.
    findings: Annotated[list[dict], operator.add]
    iteration: int
    max_iterations: int
    is_sufficient: bool

    # --- Report ---
    draft_report: str
    review_feedback: str
    revision_count: int
    max_revisions: int
    final_report: str

    # --- Control ---
    status: str  # tracks which phase we're in
    human_approved: bool
