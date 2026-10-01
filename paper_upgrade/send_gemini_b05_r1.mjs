const targets = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const target = targets.find((item) => item.type === "page" && item.url.includes("workbench.html"));
if (!target) throw new Error("No Antigravity workbench CDP target found");
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.onmessage = (event) => { const m = JSON.parse(event.data); const r = pending.get(m.id); if (r) { pending.delete(m.id); r(m); } };
const call = (method, params = {}) => new Promise((resolve) => { const requestId = ++id; pending.set(requestId, resolve); ws.send(JSON.stringify({ id: requestId, method, params })); });
await new Promise((resolve) => { ws.onopen = resolve; });

const prompt = `CODEX REVIEW — TASK_B05 STATUS: REVISE

I independently inspected task_b05_contamination_sensitivity.py, B05_CONTAMINATION_RESULTS.csv, B05_CONTAMINATION_CONTRASTS.csv, and B05_CONTAMINATION_REPORT.md. Do not edit the manuscript. The first B05 report is rejected as inferential evidence for these reasons:

1. The script averages five seed-specific lower CI bounds, upper CI bounds, and p-values. Averaging CI endpoints and p-values does not produce a valid pooled CI or p-value, especially because repeated GroupShuffleSplit test sets reuse creators/rows.
2. The report claims all Delta-Spearman CIs span zero, but its own table has positive lower bounds for RandomForest A/C and CatBoost A/C. The reported p-values also conflict with those averaged CIs, demonstrating the aggregation failure.
3. “Relative superiority ... fully preserved” is unsupported: all Holm-adjusted budget contrasts are null and Ridge C-vs-A is negative.
4. Filtering changes evaluation support rather than creating content-cluster-disjoint training. It may change target/age composition. “Does not inflate performance” is too strong; evidence only shows point estimates do not decline after excluding exact normalized caption/hashtag collisions.
5. Re-running budget-contrast hypothesis tests is outside the minimal contamination question and invites multiplicity/aggregation errors.

Execute TASK_B05-R1:
- Modify only task_b05_contamination_sensitivity.py.
- Preserve original B05 files unchanged. Write new artifacts only: B05_R1_SEED_INFERENCE.csv, B05_R1_REPORT.md, and task_b05_r1.log/runtime metadata.
- Report per-seed creator-cluster bootstrap estimates and CIs for filtered-minus-original Spearman, MAE, and P@Top10%; do not average CI bounds or p-values and do not create a pooled p-value.
- Across seeds, report only descriptive mean/range of point-estimate deltas, explicitly noting correlated repeated splits.
- Add retained-vs-excluded descriptive target and age distributions per seed if age can be joined deterministically; no significance tests are required.
- Remove filtered budget-contrast inference from B05-R1. Refer readers to the accepted B02 contrasts instead.
- Correct prose: no claim that all seed-specific CIs span zero unless literally true; no “fully preserved,” “confirms,” “proves,” or “does not inflate.” State only that performance point estimates did not materially decline on the filtered subsets, conditional on exact text matching and changed evaluation support.
- Keep the 10.50% exclusion inventory, zero creator loss, no-media limitation, and exact-text-only distinction if independently revalidated.
- Validate all row counts and ensure original B05 artifacts are not overwritten.
- Run the corrected script once and report exact command/runtime/files plus discrepancies. Ask Codex for review; do not declare PASS.
`;

const focus = await call("Runtime.evaluate", { expression: `(() => { const el=document.querySelector('div[role="combobox"][aria-label="Message input"]'); if(!el) return false; el.focus(); return true; })()`, returnByValue: true });
if (!focus.result?.result?.value) throw new Error("Gemini message input not found");
await call("Input.insertText", { text: prompt });
await call("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
await call("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
console.log("TASK_B05_R1_SENT");
setTimeout(() => ws.close(), 1000);
