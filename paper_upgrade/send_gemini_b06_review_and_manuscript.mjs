const targets=await(await fetch("http://127.0.0.1:9222/json/list")).json();
const target=targets.find(x=>x.type==="page"&&x.url.includes("workbench.html"));
if(!target)throw new Error("No Antigravity workbench CDP target found");
const ws=new WebSocket(target.webSocketDebuggerUrl);let id=0;const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data),r=pending.get(m.id);if(r){pending.delete(m.id);r(m)}};
const call=(method,params={})=>new Promise(r=>{const i=++id;pending.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
await new Promise(r=>ws.onopen=r);
const prompt=`CODEX CORRECTION TO PRIOR INSTRUCTION — AUTHORITATIVE CSV COUNT
Workspace: D:\\HocTap\\NCKH_2026\\RIVF

Your direct pivot of B06_TARGET_RESULTS.csv is authoritative: strict D>C>B>A occurs 7/15, including seed 789 ENGAGEMENT_ONLY. My prior instruction saying 6/15 inherited a counting error in the report. Use 7/15 everywhere in B06_TARGET_REPORT.md, MANUSCRIPT_RECONSTRUCTED.md, and B07_MANUSCRIPT_AUDIT.md. Continue the previously assigned B06 correction and evidence-locked manuscript task. Also record this reconciliation explicitly in the audit. Do not use 6/15 or 14/15.
2) EQUAL_ALL deltas versus PRIMARY are mostly small negative, not positive.
3) D>B and C>B point estimates occur 15/15, but do not call this superiority, proof, significance, or hook validation. B02's planned Holm-adjusted contrasts are non-significant. Say only that the tested point-estimate ordering persisted across these target definitions.
4) Target sensitivity does not establish construct validity. ENGAGEMENT_ONLY's higher correlations do not select a better target.
5) Do not average CI endpoints or p-values across seeds and do not imply cross-seed inferential intervals from min/max ranges.

Then update MANUSCRIPT_RECONSTRUCTED.md using only accepted B02, B05-R2, and corrected B06 evidence. Required edits:
- Replace every absolute 'leakage-free' claim with leakage-controlled/audited wording.
- Remove unsupported 'upwards of 90%' unless an exact verified source supports it.
- Remove the causal claim that Ridge proves linear models cannot capture interactions; report only no resolved Ridge benefit.
- Remove or heavily bound SHAP claims. No cross-model SHAP comparison, no causal/dominance wording, and no exact feature interpretation unless artifact provenance is verified.
- Add concise contamination sensitivity: exact normalized caption OR hashtag filtering excludes ~10.5% test rows, loses zero test creators, 11/12 model-budget cross-seed means nonnegative, Ridge D -0.0011; explicitly state this is filtered-test sensitivity, not content-cluster-disjoint retraining, and no media fingerprints were available.
- Add concise target sensitivity: target rank correlations and CatBoost means, but emphasize descriptive point-estimate stability only; full monotonic order 7/15; C>B and D>B 15/15; no construct-validity/significance claim.
- Keep retrospective engagement velocity terminology; no early-virality claim.
- Preserve B02 Holm result: no planned contrast survives multiplicity correction.
- Check every number against machine-readable artifacts and every claim against REVIEWERS.md / RESEARCH_AUDIT.md.

Create paper_upgrade/artifacts/B07_MANUSCRIPT_AUDIT.md containing a claim-to-artifact table, removed/softened claims, unresolved limitations, and exact files changed. Do not edit LaTeX yet. Report precisely and wait for Codex review.`;
const focused=await call("Runtime.evaluate",{expression:`(()=>{const e=document.querySelector('div[role="combobox"][aria-label="Message input"]');if(!e)return false;e.focus();return true})()`,returnByValue:true});
if(!focused.result?.result?.value)throw new Error("Message input missing");
await call("Input.insertText",{text:prompt});
await call("Input.dispatchKeyEvent",{type:"keyDown",key:"Enter",code:"Enter",windowsVirtualKeyCode:13,nativeVirtualKeyCode:13});
await call("Input.dispatchKeyEvent",{type:"keyUp",key:"Enter",code:"Enter",windowsVirtualKeyCode:13,nativeVirtualKeyCode:13});
console.log("B06_REVIEW_MANUSCRIPT_SENT");setTimeout(()=>ws.close(),500);
