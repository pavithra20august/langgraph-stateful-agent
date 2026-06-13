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

## YouTube Video Outline (35 minutes)

### Act 1: Hook & Theory (0:00 — 8:00)

**0:00 — 2:00 | Hook**
- Show the final agent running: topic in → full research report out
- "This agent plans, searches the web, evaluates its own findings, writes a report, reviews it, and asks for your approval — all automatically."
- "The secret? It's a state machine. Let me show you how."

**2:00 — 5:00 | What is a state machine?**
- Simple analogy: a vending machine (idle → coin inserted → item selected → dispensing → idle)
- States = snapshots of the system
- Transitions = rules for moving between states
- Why this matters for AI agents: agents need to remember where they are, what they've done, and decide what to do next

**5:00 — 8:00 | Why LangGraph?**
- LangChain = chains (linear). LangGraph = graphs (branching, looping, conditional)
- The 3 building blocks: **State**, **Nodes**, **Edges**
- Show the state machine diagram for our agent

---

### Act 2: Build It (8:00 — 28:00)

**8:00 — 12:00 | Define the state (`state.py`)**
- TypedDict as the state schema
- Walk through each field: topic, queries, findings, draft, status
- KEY CONCEPT: `Annotated[list, operator.add]` — the reducer pattern
- "Every node reads from and writes to this shared state"

**12:00 — 14:00 | Set up tools (`tools.py`)**
- Tavily web search integration
- Mock fallback for demos without API keys
- LangChain `@tool` decorator

**14:00 — 20:00 | Build the nodes (`nodes.py`)**
- Build each node one by one, explaining the pattern:
  - Takes state → does work → returns partial state update
- Planner: LLM generates research queries
- Researcher: calls web search tool
- Evaluator: LLM decides if findings are sufficient
- Writer: LLM drafts the report
- Reviewer: LLM quality-checks the draft
- Human gate: `input()` for approval
- Finalizer: produces final output

**20:00 — 24:00 | Wire the edges (`edges.py` + `graph.py`)**
- Fixed edges: planner → researcher (always)
- Conditional edges: evaluator → writer OR next_query (depends on state)
- The research loop: researcher → evaluator → next_query → researcher
- The revision loop: writer → reviewer → writer
- Compile the graph
- "This is the moment — we've built a state machine"

**24:00 — 28:00 | Run & debug (`main.py` + `step_by_step.py`)**
- Run the basic agent end-to-end
- Switch to streaming mode — watch each state transition
- Show the state object evolving step by step
- Generate the Mermaid diagram with `visualize.py`

---

### Act 3: Level Up (28:00 — 35:00)

**28:00 — 31:00 | Checkpointing (`with_checkpointing.py`)**
- Add `MemorySaver` — state persists between runs
- Show state history (time travel)
- "Your agent can crash and resume exactly where it left off"

**31:00 — 33:00 | When to use state machines**
- Good for: multi-step workflows, research, customer support, code review
- Overkill for: simple Q&A, one-shot tasks
- LangGraph vs. plain function chains vs. multi-agent frameworks

**33:00 — 35:00 | Recap + call to action**
- Recap the 3 pillars: State, Nodes, Edges
- "State machines give your agent memory, structure, and decision-making"
- Next video ideas: multi-agent systems, tool-calling agents, deployment
- Like, subscribe, etc.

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
