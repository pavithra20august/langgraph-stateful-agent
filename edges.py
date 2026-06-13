"""
Conditional Edges — The ROUTING LOGIC of our state machine.

These functions inspect the current state and decide which node
to visit next. This is what makes the graph dynamic — instead of
a fixed path, the agent adapts based on what it finds.

Key concept: A conditional edge returns the NAME of the next node
as a string. LangGraph uses this to route execution.
"""


def should_continue_research(state: dict) -> str:
    """After evaluation, decide: search more or start writing?

    This is the CORE LOOP of the research agent:

        researcher → evaluator → [decision]
                                    │
                        ┌───────────┼───────────┐
                        ▼           ▼           ▼
                   next_query    researcher    writer
                  (more queries)  (retry)    (enough!)
    """
    # Hit max iterations — stop regardless
    if state["iteration"] >= state["max_iterations"]:
        print("   ⚠️  Max iterations reached — moving to writing")
        return "writer"

    # Findings are sufficient — write the report
    if state["is_sufficient"]:
        return "writer"

    # More queries available — try the next one
    if state["current_query_index"] < len(state["research_queries"]) - 1:
        return "next_query"

    # All queries exhausted but not sufficient — write with what we have
    return "writer"


def should_revise(state: dict) -> str:
    """After review, decide: revise the draft or move to human approval?

        reviewer → [decision]
                      │
              ┌───────┼────────┐
              ▼                ▼
           writer          human_gate
         (revise)          (approve)
    """
    # Approved by reviewer — ask the human
    if state["status"] == "approved":
        return "human_gate"

    # Too many revisions — send to human anyway
    if state["revision_count"] >= state.get("max_revisions", 2):
        print("   ⚠️  Max revisions reached — sending to human")
        return "human_gate"

    # Needs revision — loop back to writer
    return "writer"
