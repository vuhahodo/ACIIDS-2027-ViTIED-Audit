const targets=await(await fetch("http://127.0.0.1:9222/json/list")).json();const target=targets.find(x=>x.type==="page"&&x.url.includes("workbench.html"));if(!target)throw new Error("No workbench");const ws=new WebSocket(target.webSocketDebuggerUrl);let id=0;const p=new Map();ws.onmessage=e=>{const m=JSON.parse(e.data),r=p.get(m.id);if(r){p.delete(m.id);r(m)}};const call=(method,params={})=>new Promise(r=>{const i=++id;p.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});await new Promise(r=>ws.onopen=r);
const prompt=`CODEX B07-R2 REVIEW — FAIL DUE TO FORMAT CORRUPTION. LATEX REMAINS LOCKED.
Your R1 semantic corrections introduced shell-interpolation/escaping corruption. Repair using literal file edits/apply-patch only; do NOT use PowerShell/Python replacement strings containing dollar signs or backslashes.

Observed in MANUSCRIPT_RECONSTRUCTED.md:
- doubled commands such as $\\\\rho and $\\\\Delta instead of $\\rho and $\\Delta;
- missing math symbols: .3749$, " = -0.9998$", "$-value", "{\\text{adj}}", "=0.8412$";
- literal \\n embedded inside paragraphs, collapsing contributions and findings into single physical lines.
Observed in B07_MANUSCRIPT_AUDIT.md:
- missing math initials: "ordering  > C > B > A$", ">B$", and similar rows, despite the prior report claiming they were fixed.

Tasks:
1. Inspect the ENTIRE manuscript and B07 audit for malformed math delimiters, missing leading dollar content, doubled backslashes, and literal backslash-n sequences. Repair every occurrence.
2. Restore exact intended expressions including: $D > C > B > A$, $D > B$, $C > B$, $\\rho$, $\\Delta \\rho$, $p$, $p_{\\text{adj}}$, and $r=-0.9998$.
3. Preserve the accepted semantic corrections: authoritative 7/15; calibrated contamination language; no absolute leakage-free/causal/architectural claim.
4. Validate mechanically without shell interpolation. Report counts of literal \\n, doubled \\\\rho/\\\\Delta, malformed "$-value", and patterns "ordering  >" / "progression  >" / whitespace followed by "> B$". All must be zero.
5. Also scan balanced dollar delimiters per physical line and manually inspect every flagged line. Ensure numbered contributions and findings each occupy separate physical lines.
6. Update B07 audit to record R2 formatting repair. Do not touch main_lncs.tex. Ask Codex review.
`;
const f=await call("Runtime.evaluate",{expression:`(()=>{const e=document.querySelector('div[role="combobox"][aria-label="Message input"]');if(!e)return false;e.focus();return true})()`,returnByValue:true});if(!f.result?.result?.value)throw new Error("input missing");await call("Input.insertText",{text:prompt});await call("Input.dispatchKeyEvent",{type:"keyDown",key:"Enter",code:"Enter",windowsVirtualKeyCode:13,nativeVirtualKeyCode:13});await call("Input.dispatchKeyEvent",{type:"keyUp",key:"Enter",code:"Enter",windowsVirtualKeyCode:13,nativeVirtualKeyCode:13});console.log("B07_R2_SENT");setTimeout(()=>ws.close(),500);
