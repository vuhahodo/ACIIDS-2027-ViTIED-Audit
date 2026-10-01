const targets = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const target = targets.find((item) => item.type === "page" && item.url.includes("workbench.html"));
if (!target) throw new Error("No Antigravity workbench CDP target found");
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  const resolve = pending.get(message.id);
  if (resolve) { pending.delete(message.id); resolve(message); }
};
const call = (method, params = {}) => new Promise((resolve) => {
  const requestId = ++id;
  pending.set(requestId, resolve);
  ws.send(JSON.stringify({ id: requestId, method, params }));
});
await new Promise((resolve) => { ws.onopen = resolve; });

const prompt = `CODEX TASK DIRECTIVE — TASK_B05 CONTAMINATION SENSITIVITY

Workspace: D:\\HocTap\\NCKH_2026\\RIVF
Codex is the scientific lead; you are the research engineer. Execute this task carefully and report exact evidence back to Codex. Do not declare the paper ready.

Objective: determine whether exact normalized caption/hashtag reuse materially inflates the accepted creator-disjoint benchmark. This is a bounded sensitivity analysis, not a new model study.

Authoritative inputs:
- paper_upgrade/benchmark_scripts/task_b02_benchmark.py
- paper_upgrade/artifacts/SPLIT_MANIFEST.csv
- paper_upgrade/artifacts/ROW_LEVEL_PREDICTIONS.csv
- paper_upgrade/artifacts/DUPLICATE_AUDIT.csv and .md
- data/training_data.csv and data/streaming_data.csv

Requirements:
1. First audit the authoritative inputs and stop if row IDs, creators, targets, seeds, or budget definitions do not reconcile.
2. Create one new script only: paper_upgrade/benchmark_scripts/task_b05_contamination_sensitivity.py.
3. Prefer a prediction-level paired sensitivity using existing row-level predictions: for every seed/model/budget, recompute metrics after excluding held-out test rows whose normalized caption OR normalized hashtag key appears in that seed's training rows. Do not retrain unless scientifically necessary; if retraining is necessary, stop and explain before doing it.
4. Keep the original five creator-disjoint seeds and all A-D/model pairings. Report retained test rows/creators and excluded rows by collision type per seed.
5. Primary comparison is change in Spearman; secondary MAE and Precision@Top10%. Use creator-cluster paired bootstrap CIs for the metric change where valid. Clearly distinguish filtering sensitivity from a fully content-cluster-disjoint retraining design.
6. Do not use raw media claims because media files/fingerprints are unavailable. Do not treat shared music IDs as duplicates.
7. Create only new artifacts under paper_upgrade/artifacts/: B05_CONTAMINATION_RESULTS.csv, B05_CONTAMINATION_CONTRASTS.csv, B05_CONTAMINATION_REPORT.md, and a run log/runtime metadata file.
8. Do not edit manuscripts, raw data, existing scripts/results, GEMINI_TASKS.md, or the experiment registry. Do not browse, push, delete, or overwrite existing artifacts.
9. Validate row reconciliation, zero creator overlap, deterministic normalization, no train/test key leakage in the filtered evaluation subset, and bootstrap clustering by creator.
10. In the final report state the exact command, runtime, files created, counts/checks, result summary, limitations, and any discrepancy. Ask Codex to review; do not interpret a favorable result as proof of media independence.

If an existing output filename already exists, stop and report instead of overwriting it.`;

const focus = await call("Runtime.evaluate", {
  expression: `(() => { const el=document.querySelector('div[role="combobox"][aria-label="Message input"]'); if(!el) return false; el.focus(); return true; })()`,
  returnByValue: true,
});
if (!focus.result?.result?.value) throw new Error("Gemini message input not found");
await call("Input.insertText", { text: prompt });
await call("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
await call("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
console.log("TASK_B05_SENT");
setTimeout(() => ws.close(), 1000);
