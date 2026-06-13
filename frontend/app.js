const { useState, useRef, useEffect, useCallback } = React;

const NODES = [
    { id: "planner",    label: "Planner",    icon: "📋", desc: "Generate research queries" },
    { id: "researcher", label: "Researcher", icon: "🔍", desc: "Search the web" },
    { id: "evaluator",  label: "Evaluator",  icon: "⚖️",  desc: "Assess findings", loopTo: "researcher" },
    { id: "writer",     label: "Writer",     icon: "✍️",  desc: "Draft report" },
    { id: "reviewer",   label: "Reviewer",   icon: "🔎", desc: "Quality check", loopTo: "writer" },
    { id: "human_gate", label: "Human Gate", icon: "🧑", desc: "Your approval" },
    { id: "finalizer",  label: "Finalizer",  icon: "✅", desc: "Deliver report" },
];

// ─── State Machine Visualization ────────────────────────────────

function StateMachine({ activeNode, completedNodes }) {
    const getStatus = (id) => {
        if (activeNode === id) return "active";
        if (completedNodes.has(id)) return "completed";
        return "idle";
    };

    const edgeStatus = (fromId) => {
        if (completedNodes.has(fromId)) return "completed";
        if (activeNode === fromId) return "active";
        return "";
    };

    return (
        <div className="flex flex-col items-center py-4">
            <div className="text-xs text-gray-500 mb-3 tracking-widest uppercase">State Machine</div>
            {NODES.map((node, i) => (
                <React.Fragment key={node.id}>
                    <div className="relative">
                        <div className={`node-box ${getStatus(node.id)}`}>
                            <span className="mr-1">{node.icon}</span>
                            {node.label}
                        </div>
                        {node.loopTo && (
                            <div className="loop-badge">
                                ↻ loop
                            </div>
                        )}
                    </div>
                    {i < NODES.length - 1 && (
                        <>
                            <div className={`edge-line ${edgeStatus(node.id)}`} />
                            <div className={`edge-arrow ${edgeStatus(node.id)}`} />
                        </>
                    )}
                </React.Fragment>
            ))}
        </div>
    );
}

// ─── Activity Log ───────────────────────────────────────────────

function ActivityLog({ logs }) {
    const endRef = useRef(null);

    useEffect(() => {
        endRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [logs.length]);

    const formatLog = (log) => {
        const nodeInfo = NODES.find(n => n.id === log.node);
        const icon = nodeInfo?.icon || "⚙️";

        switch (log.type) {
            case "node_start":
                return { icon, text: startText(log), cls: "node_start" };
            case "node_end":
                return { icon, text: endText(log), cls: "node_end" };
            case "awaiting_approval":
                return { icon: "⏳", text: "Waiting for your approval...", cls: "awaiting_approval" };
            case "complete":
                return { icon: "🏁", text: `Agent finished — ${log.data.status}`, cls: "node_end" };
            case "error":
                return { icon: "❌", text: `Error: ${log.data.message}`, cls: "error" };
            default:
                return { icon: "•", text: JSON.stringify(log.data), cls: "" };
        }
    };

    const startText = (log) => {
        const d = log.data;
        switch (log.node) {
            case "planner": return `Planning research for "${d.topic}"`;
            case "researcher": return `Searching: "${d.query}" (iteration ${d.iteration})`;
            case "evaluator": return `Evaluating ${d.total_findings} findings...`;
            case "next_query": return `Moving to query ${d.index + 1}/${d.total}`;
            case "writer": return d.revision > 0 ? `Revising report (revision #${d.revision})` : "Writing report draft...";
            case "reviewer": return "Reviewing report quality...";
            case "finalizer": return d.approved ? "Finalizing approved report" : "Processing rejection";
            default: return `${log.node} started`;
        }
    };

    const endText = (log) => {
        const d = log.data;
        switch (log.node) {
            case "planner": return `Generated ${d.queries?.length || 0} research queries`;
            case "researcher": return `Found ${d.count} results`;
            case "evaluator": return d.sufficient ? "✓ Findings sufficient" : `✗ Insufficient — ${d.reason?.substring(d.reason.indexOf('—') + 1).trim().substring(0, 80) || 'need more'}`;
            case "writer": return `Draft complete (${d.chars} chars)`;
            case "reviewer": return d.approved ? "✓ Report approved" : `Revision needed: ${d.feedback?.substring(0, 80)}...`;
            case "human_gate": return d.approved ? "✓ Human approved" : "✗ Human rejected";
            default: return `${log.node} completed`;
        }
    };

    return (
        <div className="overflow-y-auto h-full pr-2">
            <div className="text-xs text-gray-500 mb-3 tracking-widest uppercase sticky top-0 bg-dark-900 py-2 z-10">
                Activity Log
            </div>
            {logs.length === 0 && (
                <div className="text-gray-600 text-sm text-center py-10">
                    Enter a topic and click Start to begin...
                </div>
            )}
            {logs.map((log, i) => {
                const { icon, text, cls } = formatLog(log);
                return (
                    <div key={i} className={`log-entry ${cls}`}>
                        <span className="mr-2">{icon}</span>
                        <span className="text-gray-300">{text}</span>
                        <span className="text-gray-600 text-xs ml-2">
                            {new Date(log.timestamp).toLocaleTimeString()}
                        </span>
                    </div>
                );
            })}
            <div ref={endRef} />
        </div>
    );
}

// ─── Findings Panel ─────────────────────────────────────────────

function FindingsPanel({ findings }) {
    if (findings.length === 0) return null;

    return (
        <div className="mb-4">
            <div className="text-xs text-gray-500 mb-2 tracking-widest uppercase">
                Findings ({findings.length})
            </div>
            <div className="max-h-60 overflow-y-auto">
                {findings.map((f, i) => (
                    <div key={i} className="finding-card">
                        <div className="text-sm font-medium text-gray-200 mb-1">{f.title}</div>
                        <a href={f.url} target="_blank" rel="noopener">{f.url}</a>
                    </div>
                ))}
            </div>
        </div>
    );
}

// ─── Report Panel ───────────────────────────────────────────────

function ReportPanel({ report, awaitingApproval, onApprove, findings }) {
    const html = report ? marked.parse(report) : "";

    return (
        <div className="overflow-y-auto h-full pr-2">
            <div className="text-xs text-gray-500 mb-3 tracking-widest uppercase sticky top-0 bg-dark-900 py-2 z-10">
                {report ? "Report" : "Findings & Report"}
            </div>

            <FindingsPanel findings={findings} />

            {report && (
                <div className="report-content" dangerouslySetInnerHTML={{ __html: html }} />
            )}

            {awaitingApproval && (
                <div className="mt-6 p-6 rounded-xl border-2 border-yellow-500/30 bg-yellow-500/5 text-center">
                    <div className="text-yellow-400 font-semibold mb-4 text-lg">
                        Report ready for your review
                    </div>
                    <div className="flex gap-4 justify-center">
                        <button className="btn-approve" onClick={() => onApprove(true)}>
                            ✓ Approve
                        </button>
                        <button className="btn-reject" onClick={() => onApprove(false)}>
                            ✗ Reject
                        </button>
                    </div>
                </div>
            )}

            {!report && findings.length === 0 && (
                <div className="text-gray-600 text-sm text-center py-10">
                    Research findings and report will appear here...
                </div>
            )}
        </div>
    );
}

// ─── Main App ───────────────────────────────────────────────────

function App() {
    const [topic, setTopic] = useState("");
    const [sessionId, setSessionId] = useState(null);
    const [running, setRunning] = useState(false);
    const [done, setDone] = useState(false);
    const [activeNode, setActiveNode] = useState(null);
    const [completedNodes, setCompletedNodes] = useState(new Set());
    const [logs, setLogs] = useState([]);
    const [findings, setFindings] = useState([]);
    const [report, setReport] = useState("");
    const [awaitingApproval, setAwaitingApproval] = useState(false);

    const addLog = useCallback((event) => {
        setLogs(prev => [...prev, { ...event, timestamp: Date.now() }]);
    }, []);

    const handleEvent = useCallback((event) => {
        addLog(event);

        switch (event.type) {
            case "node_start":
                setActiveNode(event.node);
                break;

            case "node_end":
                setActiveNode(null);
                setCompletedNodes(prev => new Set([...prev, event.node]));
                // Collect findings from researcher
                if (event.node === "researcher" && event.data.findings) {
                    setFindings(prev => [...prev, ...event.data.findings]);
                }
                // Capture report from writer
                if (event.node === "writer" && event.data.report) {
                    setReport(event.data.report);
                }
                break;

            case "awaiting_approval":
                setActiveNode("human_gate");
                setAwaitingApproval(true);
                if (event.data.report) setReport(event.data.report);
                break;

            case "complete":
                setActiveNode(null);
                setRunning(false);
                setDone(true);
                break;

            case "error":
                setActiveNode(null);
                setRunning(false);
                break;
        }
    }, [addLog]);

    const startResearch = async () => {
        if (!topic.trim() || running) return;

        // Reset state
        setLogs([]);
        setFindings([]);
        setReport("");
        setActiveNode(null);
        setCompletedNodes(new Set());
        setAwaitingApproval(false);
        setDone(false);
        setRunning(true);

        const res = await fetch("/api/research", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ topic: topic.trim() }),
        });
        const { session_id } = await res.json();
        setSessionId(session_id);

        const evtSource = new EventSource(`/api/research/${session_id}/stream`);
        evtSource.onmessage = (e) => {
            try {
                const event = JSON.parse(e.data);
                if (event.type === "heartbeat") return;
                handleEvent(event);
                if (event.type === "complete" || event.type === "error") {
                    evtSource.close();
                }
            } catch (err) {
                console.error("Parse error:", err);
            }
        };
        evtSource.onerror = () => {
            evtSource.close();
            setRunning(false);
        };
    };

    const handleApproval = async (approved) => {
        setAwaitingApproval(false);
        await fetch(`/api/research/${sessionId}/approve`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ approved }),
        });
    };

    return (
        <div className="h-screen flex flex-col">
            {/* ── Header ── */}
            <header className="border-b border-gray-800 px-6 py-4">
                <div className="max-w-screen-2xl mx-auto flex items-center gap-4">
                    <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-lg bg-accent flex items-center justify-center text-white font-bold text-sm">
                            LG
                        </div>
                        <div>
                            <h1 className="text-lg font-bold text-white">Deep Research Agent</h1>
                            <p className="text-xs text-gray-500">Powered by LangGraph + Gemini</p>
                        </div>
                    </div>

                    <div className="flex-1 max-w-2xl mx-auto flex gap-3">
                        <input
                            type="text"
                            value={topic}
                            onChange={(e) => setTopic(e.target.value)}
                            onKeyDown={(e) => e.key === "Enter" && startResearch()}
                            placeholder="Enter a research topic..."
                            disabled={running}
                            className="flex-1 bg-dark-800 border border-gray-700 rounded-xl px-4 py-2.5 text-sm text-white placeholder-gray-500 input-glow disabled:opacity-50"
                        />
                        <button
                            onClick={startResearch}
                            disabled={running || !topic.trim()}
                            className="bg-accent hover:bg-accent-light text-white font-semibold px-6 py-2.5 rounded-xl text-sm transition-all disabled:opacity-40 disabled:cursor-not-allowed"
                        >
                            {running ? (
                                <span className="flex items-center gap-2">
                                    <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                                    </svg>
                                    Running
                                </span>
                            ) : "Start Research"}
                        </button>
                    </div>

                    {done && (
                        <div className="text-xs text-glow font-semibold px-3 py-1 border border-glow/30 rounded-full">
                            Complete
                        </div>
                    )}
                </div>
            </header>

            {/* ── 3 Columns ── */}
            <div className="flex-1 flex overflow-hidden">
                {/* Left: State Machine */}
                <div className="w-64 border-r border-gray-800 overflow-y-auto p-4 flex-shrink-0">
                    <StateMachine activeNode={activeNode} completedNodes={completedNodes} />
                </div>

                {/* Center: Activity Log */}
                <div className="flex-1 border-r border-gray-800 p-4 overflow-hidden">
                    <ActivityLog logs={logs} />
                </div>

                {/* Right: Report / Findings */}
                <div className="w-[480px] p-4 overflow-hidden flex-shrink-0">
                    <ReportPanel
                        report={report}
                        awaitingApproval={awaitingApproval}
                        onApprove={handleApproval}
                        findings={findings}
                    />
                </div>
            </div>
        </div>
    );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
