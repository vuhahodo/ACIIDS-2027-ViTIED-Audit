const targets = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const target = targets.find((item) => item.type === "page" && item.url.includes("workbench.html"));
if (!target) throw new Error("No Antigravity workbench CDP target found");
const ws = new WebSocket(target.webSocketDebuggerUrl);
let nextId = 1;
const pending = new Map();
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  const resolve = pending.get(message.id);
  if (resolve) { pending.delete(message.id); resolve(message); }
};
const call = (method, params = {}) => new Promise((resolve) => {
  const id = nextId++;
  pending.set(id, resolve);
  ws.send(JSON.stringify({ id, method, params }));
});
await new Promise((resolve) => { ws.onopen = resolve; });
const prompt = `CDP HANDOFF TO GEMINI — PLEASE REPORT BACK TO CODEX

We are continuing the RIVF research-paper upgrade in workspace D:\\HocTap\\NCKH_2026\\RIVF. Codex is the research lead; you are the research engineer. Please first stop/finish any currently running action safely, then provide a concise but evidence-based handoff report to Codex.

Known project state from the repository:
- The controlled workflow is: paper/reviews -> code/data audit -> experiment design -> implementation -> scientific review -> evidence freeze -> rewrite.
- Stage A/B artifacts exist under paper_upgrade/artifacts. Current accepted status is mostly PASS_WITH_LIMITATIONS; chronological clean forecasting was judged NOT_FEASIBLE because posting date and scrape age are structurally confounded (r=-0.9998).
- Gemini must not declare the paper scientifically ready, fabricate results, or rewrite claims without verified evidence. Codex must review all Gemini work.
- The most recent visible conversation discussed LaTeX overflow and a possible abstract/citation wording edit, but those claims need verification against the actual RIVF repository before acceptance.

In your report, include:
1) what task you were last doing and whether it actually completed;
2) exact files changed and commands/artifacts produced, with any unverified claims clearly labeled;
3) current scientific blockers/risks and the next smallest reproducible task;
4) ask Codex for approval before making any manuscript or source changes.

Do not push to GitHub, delete files, or make broad edits. Reply in this Gemini chat with the report only.`;
await call("Runtime.evaluate", { expression: `(() => { const el=document.querySelector('div[role="combobox"][aria-label="Message input"]'); if(!el) return false; el.focus(); return true; })()`, returnByValue: true });
await call("Input.insertText", { text: prompt });
await call("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
await call("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
console.log("HANDOFF_SENT");
setTimeout(() => ws.close(), 1000);
