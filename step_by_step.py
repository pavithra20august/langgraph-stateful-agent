"""
Step-by-Step Execution — Watch each state transition in detail.

This file shows how to use stream_mode to observe the agent's
state machine in action. Great for debugging and understanding
how state flows through the graph.

Use this to demonstrate LangGraph's observability in the video.
"""

from dotenv import load_dotenv

load_dotenv()

from graph import build_graph


def run_with_streaming(topic: str):
    print("=" * 60)
    print("🔬 STEP-BY-STEP EXECUTION MODE")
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

    # stream_mode="updates" shows only what each node changed
    print("\n🎬 Starting state machine execution...\n")

    for step_num, event in enumerate(graph.stream(initial_state), 1):
        for node_name, state_update in event.items():
            print(f"\n{'─' * 50}")
            print(f"Step {step_num} │ Node: {node_name}")
            print(f"{'─' * 50}")

            # Show what this node changed in the state
            for key, value in state_update.items():
                if key == "findings" and isinstance(value, list):
                    print(f"  {key}: +{len(value)} new findings")
                elif key == "draft_report":
                    preview = value[:100] + "..." if len(value) > 100 else value
                    print(f"  {key}: {preview}")
                elif key == "research_queries":
                    print(f"  {key}: {value}")
                else:
                    print(f"  {key}: {value}")

    print(f"\n{'=' * 50}")
    print("🏁 State machine execution complete!")
    print(f"{'=' * 50}")


if __name__ == "__main__":
    run_with_streaming("How do state machines work in AI agent frameworks?")
