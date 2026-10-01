const targets = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const target = targets.find((item) => item.type === "page" && item.url.includes("workbench.html"));
if (!target) throw new Error("No Antigravity workbench CDP target found");
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.onmessage = (event) => { const m = JSON.parse(event.data); const r = pending.get(m.id); if (r) { pending.delete(m.id); r(m); } };
const call = (method, params = {}) => new Promise((resolve) => { const requestId = ++id; pending.set(requestId, resolve); ws.send(JSON.stringify({ id: requestId, method, params })); });
await new Promise((resolve) => { ws.onopen = resolve; });
const prompt = `CODEX REVIEW — TASK_B05-R2 TEXT-ONLY CORRECTION

B05-R1 fixes the main inference error, but B05_R1_REPORT.md still has three factual wording errors. Correct only B05_R1_REPORT.md and append a short correction entry to task_b05_r1.log. Do not rerun analysis or modify CSV/script/manuscript.

1. Section 4 says excluded rows have lower average age “across all seeds.” The table shows this for 4/5 seeds; seed 789 excluded mean age is higher (1615.6 vs 1317.3). State the exact heterogeneous pattern.
2. Section 7 says rank-correlation point estimates did not decline “across models or budgets.” Cross-seed means decline slightly for Ridge Budget D (-0.0011), and several seed-specific deltas are negative. State: 11/12 cross-seed model-budget means are nonnegative; Ridge-D is -0.0011; seed-specific changes vary.
3. Remove the unsupported phrase that positive CIs reflect excluding “older, lower-variance” colliding rows. Attribute no mechanism; note only changed target/age support.
4. Bootstrap p-values printed as 0.0000/0 in the 1,000-resample table must be displayed or footnoted as below Monte Carlo resolution (e.g. p < 0.002 for a two-sided empirical procedure), never exact zero.
5. Avoid wording implying the five repeated split seeds are independent. Each CI is conditional on its split; splits reuse observations/creators.

After editing, search the report for the stale phrases, report exact lines changed, and ask Codex to review. Do not declare PASS.`;
const focus = await call("Runtime.evaluate", { expression: `(() => { const el=document.querySelector('div[role="combobox"][aria-label="Message input"]'); if(!el) return false; el.focus(); return true; })()`, returnByValue: true });
if (!focus.result?.result?.value) throw new Error("Gemini message input not found");
await call("Input.insertText", { text: prompt });
await call("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
await call("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
console.log("TASK_B05_R2_SENT");
setTimeout(() => ws.close(), 1000);
