const targets = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const target = targets.find((item) => item.type === "page" && item.url.includes("workbench.html"));
if (!target) throw new Error("No Antigravity workbench CDP target found");
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.onmessage = (event) => { const m = JSON.parse(event.data); const r = pending.get(m.id); if (r) { pending.delete(m.id); r(m); } };
const call = (method, params = {}) => new Promise((resolve) => { const requestId = ++id; pending.set(requestId, resolve); ws.send(JSON.stringify({ id: requestId, method, params })); });
await new Promise((resolve) => { ws.onopen = resolve; });
const prompt = `CODEX APPROVAL — BEGIN CONTROLLED LATEX CONVERSION

TASK_PAPER-03 has been reviewed. The citation/quantitative audit artifact reports 30/30 VERIFIED, 0 PARTIALLY_VERIFIED, 0 UNVERIFIED, 0 CONTRADICTED. The phrase “CONTRADICTED: 04” in the handoff was a reporting typo; use the artifact/log as authoritative.

You are authorized to convert paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md into an IEEE-style RIVF LaTeX DRAFT under a new directory only: paper_upgrade/latex_draft/. Do not modify or delete the Markdown manuscript, source code, data, accepted artifacts, or registry. Do not push to GitHub.

Requirements:
1) First inspect the repository for an existing IEEE/RIVF template; none is currently known. If no template exists, use IEEEtran only if installed/available and clearly label the output as a draft.
2) Preserve every accepted quantitative result, limitation, negative result, and non-causal/non-virality wording. Do not silently rewrite scientific claims.
3) Create the .tex source and any local bibliography/figure/table support files needed under paper_upgrade/latex_draft/ only. Keep citation keys traceable to the audited [1]–[15] references; do not invent bibliographic metadata.
4) Compile only if a working LaTeX toolchain/template is available. Record the exact command, compiler result, warnings, page count, and unresolved issues in paper_upgrade/latex_draft/LATEX_CONVERSION_REPORT.md. If compilation is unavailable, report that clearly and do not claim page compliance.
5) Do not make final submission claims. End with a concise report and ask Codex to review the generated draft before any formatting or scientific edits.

Proceed now with the controlled conversion.`;
await call("Runtime.evaluate", { expression: `(() => { const el=document.querySelector('div[role="combobox"][aria-label="Message input"]'); if (!el) return false; el.focus(); return true; })()`, returnByValue: true });
await call("Input.insertText", { text: prompt });
await call("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
await call("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
console.log("LATEX_TASK_SENT");
setTimeout(() => ws.close(), 1000);
