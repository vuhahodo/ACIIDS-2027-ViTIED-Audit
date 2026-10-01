const targets = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const target = targets.find((item) => item.type === "page" && item.url.includes("workbench.html"));
if (!target) throw new Error("No Antigravity workbench CDP target found");
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.onmessage = (event) => { const m = JSON.parse(event.data); const r = pending.get(m.id); if (r) { pending.delete(m.id); r(m); } };
const call = (method, params = {}) => new Promise((resolve) => { const requestId = ++id; pending.set(requestId, resolve); ws.send(JSON.stringify({ id: requestId, method, params })); });
await new Promise((resolve) => { ws.onopen = resolve; });
const prompt = `CODEX TASK DIRECTIVE — CITATION PROVENANCE AUDIT ONLY

The previous handoff reports that TASK_PAPER-01-R1, TASK_PAPER-02, TASK_PAPER-02-R1, and TASK_PAPER-02-R2 are complete, and MANUSCRIPT_RECONSTRUCTED.md is the current reconstructed Markdown draft. Codex accepts the report provisionally, but does not accept the manuscript as scientifically ready.

Execute the next smallest reproducible task: audit citation provenance and quantitative-claim support in paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md against the repository's available references, review files, scripts, and accepted artifacts. Check every citation number/range and every important numeric claim (dataset counts, feature counts, Spearman values, cutoffs, confidence intervals, p-values, and r=-0.9998) for traceability. Clearly classify each item as VERIFIED, PARTIALLY_VERIFIED, UNVERIFIED, or CONTRADICTED, and record the exact supporting file/path and limitation.

Rules:
- Do not edit MANUSCRIPT_RECONSTRUCTED.md or any manuscript/source/data file.
- Do not fabricate or infer missing bibliographic metadata.
- Do not browse or push to GitHub.
- Create only new artifacts under paper_upgrade/artifacts/: CITATION_PROVENANCE_AUDIT.md and CITATION_PROVENANCE_AUDIT.csv, plus a short log if needed.
- Run the audit command and report the exact command, files created, counts by status, and any blockers.
- Finish by asking Codex for approval before any LaTeX conversion or manuscript edits.`;
await call("Runtime.evaluate", { expression: `(() => { const el=document.querySelector('div[role="combobox"][aria-label="Message input"]'); if (!el) return false; el.focus(); return true; })()`, returnByValue: true });
await call("Input.insertText", { text: prompt });
await call("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
await call("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
console.log("GEMINI_TASK_SENT");
setTimeout(() => ws.close(), 1000);
