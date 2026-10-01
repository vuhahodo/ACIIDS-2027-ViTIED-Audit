const targets=await(await fetch("http://127.0.0.1:9222/json/list")).json();const target=targets.find(x=>x.type==="page"&&x.url.includes("workbench.html"));if(!target)throw new Error("No workbench");const ws=new WebSocket(target.webSocketDebuggerUrl);let id=0;const p=new Map();ws.onmessage=e=>{const m=JSON.parse(e.data),r=p.get(m.id);if(r){p.delete(m.id);r(m)}};const call=(method,params={})=>new Promise(r=>{const i=++id;p.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});await new Promise(r=>ws.onopen=r);
const prompt=`CODEX TASK B09 — P0 INFERENCE CONSISTENCY CORRECTION (NO MODEL RERUN)
Workspace D:\\HocTap\\NCKH_2026\\RIVF. LaTeX is locked until this passes.

Codex found implementation invalidity in task_b02_benchmark.py: it averages five seed-specific percentile CI endpoints and averages five seed-specific bootstrap tail p-values; those are not a valid pooled interval/test. Holm is applied to four contrasts separately within each model although manuscript states a 12-test family, and manual adjustment lacks the cumulative-max step-down monotonicity rule.

Use authoritative ROW_LEVEL_PREDICTIONS.csv and split/row metadata only. Do not retrain models or alter existing B02 artifacts. Create a new auditable script paper_upgrade/benchmark_scripts/task_b09_inference_consistency.py and new corrected artifacts (do not overwrite old):
- paper_upgrade/artifacts/STATISTICAL_CONTRASTS_CORRECTED.csv
- paper_upgrade/artifacts/INFERENCE_CONSISTENCY_AUDIT.md
- paper_upgrade/artifacts/task_b09_inference.log

Required estimand: for each of 3 models x 4 planned budget contrasts, observed statistic is the arithmetic mean of the five seed-specific paired Spearman differences (target minus base), computed from identical held-out rows per seed.

Dependency-aware CI: resample unique creators globally with replacement; for each sampled creator copy all of that creator's held-out occurrences across all seeds (including repeated appearances), compute each seed's paired Spearman delta, then average available five seed deltas. Use 10,000 deterministic replicates and a two-sided 95% percentile interval. Explain treatment of duplicate sampled creator clusters and invalid/constant replicate handling. Do not average CI endpoints.

P-value: use a two-sided paired randomization test under exchangeability by assigning one random swap/sign per unique creator globally and applying that same assignment to all appearances across seeds; swap base/target predictions for that creator, recompute five seed deltas and their mean. Use 10,000 deterministic permutations. Compute p=(1 + count(|T_perm| >= |T_obs|))/(B+1). This is a different valid procedure from the percentile CI; explicitly state that CI and p need not invert exactly.

Multiplicity: Holm-Bonferroni across the single preregistered family of all 12 contrasts, using a trusted implementation if available or correct sorted p*(m-rank) plus cumulative maximum and mapping back. Significance is adjusted p<.05 only; do not require CI exclusion additionally.

Validation: all budget predictions share rows per seed/model; zero missing; creators are global resampling/randomization units; exactly 12 results; deterministic rerun equality; report software versions/runtime/seeds and old-vs-corrected values. Preserve old artifact only as deprecated evidence. If this global-cluster scheme is not implementable cleanly, STOP and report rather than inventing.

Do not edit manuscript/LaTeX yet. Report exact CatBoost D-vs-B corrected estimate, CI, raw p, Holm p and whether the apparent inconsistency remains. Ask Codex review.`;
const f=await call("Runtime.evaluate",{expression:`(()=>{const e=document.querySelector('div[role="combobox"][aria-label="Message input"]');if(!e)return false;e.focus();return true})()`,returnByValue:true});if(!f.result?.result?.value)throw new Error("input missing");await call("Input.insertText",{text:prompt});await call("Input.dispatchKeyEvent",{type:"keyDown",key:"Enter",code:"Enter",windowsVirtualKeyCode:13,nativeVirtualKeyCode:13});await call("Input.dispatchKeyEvent",{type:"keyUp",key:"Enter",code:"Enter",windowsVirtualKeyCode:13,nativeVirtualKeyCode:13});console.log("B09_SENT");setTimeout(()=>ws.close(),500);
