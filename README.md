# Build a Stateful Agent with LangGraph — State Machines Explained

> A deep research agent that plans, searches, evaluates, writes, reviews, and gets human approval — all orchestrated as a state machine.

## The State Machine

```
START
  │
  ▼
┌──────────┐
│  PLANNER │  ← Generates research queries from the topic
└────┬─────┘
     │
     ▼
┌────────────┐
│ RESEARCHER │◄──── NEXT QUERY (advance to next query)
└────┬───────┘          ▲
     │                  │
     ▼                  │
┌────────────┐          │
│ EVALUATOR  │──────────┘  ← Not sufficient? Try next query
└────┬───────┘
     │ sufficient
     ▼
┌──────────┐
│  WRITER  │◄─────────┐
└────┬─────┘          │
     │                │
     ▼                │
┌──────────┐          │
│ REVIEWER │──────────┘  ← Needs revision? Loop back
└────┬─────┘
     │ approved
     ▼
┌────────────┐
│ HUMAN GATE │  ← Pause for user approval
└────┬───────┘
     │
     ▼
┌───────────┐
│ FINALIZER │
└────┬──────┘
     │
    END
```

## Project Structure

| File | What it teaches |
|------|----------------|
| `state.py` | State schema with `TypedDict` and `Annotated` reducers |
| `nodes.py` | Node functions — each transforms state |
| `edges.py` | Conditional edges — dynamic routing logic |
| `graph.py` | Graph assembly — wiring nodes + edges + compile |
| `tools.py` | Tool integration (Tavily web search) |
| `prompts.py` | All LLM prompts centralized |
| `main.py` | Basic execution — run the agent |
| `step_by_step.py` | Stream mode — watch each state transition |
| `visualize.py` | Generate Mermaid diagrams and PNGs |
| `with_checkpointing.py` | Persistence — save and resume state |

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up API keys
cp .env.example .env
# Add your Gemini API key (works without Tavily — falls back to mock search)

# 3. Run the agent
python main.py

# Or with a custom topic
python main.py "the future of quantum computing"
```

## Demo Scripts (for the video)

```bash
# Watch state transitions step by step
python step_by_step.py

# Generate a graph diagram
python visualize.py

# Run with state persistence
python with_checkpointing.py
```

---

## Key Concepts Demonstrated

| Concept | Where in the code |
|---------|------------------|
| **State schema** | `state.py` — `TypedDict` with `Annotated` reducers |
| **Nodes** | `nodes.py` — functions that transform state |
| **Fixed edges** | `graph.py` — `add_edge(A, B)` |
| **Conditional edges** | `graph.py` + `edges.py` — `add_conditional_edges()` |
| **Cycles / loops** | evaluator → next_query → researcher (research loop) |
| **Human-in-the-loop** | `nodes.py` — `human_gate()` with `input()` |
| **Checkpointing** | `with_checkpointing.py` — `MemorySaver` |
| **Streaming** | `step_by_step.py` — `graph.stream()` |
| **Tool integration** | `tools.py` — Tavily search with `@tool` |
| **Visualization** | `visualize.py` — Mermaid + PNG output |
