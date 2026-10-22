// Three-way message bus for the Antigravity IDE window: claude <-> codex <-> gemini.
// Durable store: paper_upgrade/artifacts/agent_bus/messages.jsonl (append-only).
// Delivery: CDP (127.0.0.1:9222) types a one-line nudge into the recipient's input.
//   gemini -> native panel "Message input" combobox
//   codex  -> xterm terminal running `codex` (verified against the Codex rollout log)
//   claude -> no nudge; read with `inbox claude` or stream with `watch claude`.
// Usage: node agent_bus.mjs <status|post|inbox|read|watch|gemini-tail|codex-tail> [options]
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const BUS_DIR = path.resolve(HERE, "..", "artifacts", "agent_bus");
const STORE = path.join(BUS_DIR, "messages.jsonl");
const CDP = process.env.CDP_URL || "http://127.0.0.1:9222";
const AGENTS = ["claude", "codex", "gemini"];
const SELF = path.relative(process.cwd(), fileURLToPath(import.meta.url)).replace(/\\/g, "/");

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const oneLine = (s, n = 400) => String(s).replace(/\s+/g, " ").trim().slice(0, n);

function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith("--")) {
      const k = a.slice(2);
      const next = argv[i + 1];
      if (next === undefined || next.startsWith("--")) out[k] = true;
      else { out[k] = next; i++; }
    } else out._.push(a);
  }
  return out;
}

// ---------- store ----------
function loadAll() {
  if (!fs.existsSync(STORE)) return [];
  return fs.readFileSync(STORE, "utf8").split("\n").filter(Boolean).map((l) => {
    try { return JSON.parse(l); } catch { return null; }
  }).filter(Boolean);
}
function append(msg) {
  fs.mkdirSync(BUS_DIR, { recursive: true });
  fs.appendFileSync(STORE, JSON.stringify(msg) + "\n", "utf8");
}
function newId() { return "m" + Date.now().toString(36); }

// ---------- CDP ----------
async function connect() {
  const res = await fetch(`${CDP}/json/list`);
  const target = (await res.json()).find((t) => t.type === "page" && t.url.includes("workbench.html"));
  if (!target) throw new Error("no Antigravity workbench target on " + CDP);
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = () => reject(new Error("websocket failed")); });
  let n = 1;
  const pending = new Map();
  ws.onmessage = (e) => { const m = JSON.parse(e.data); const r = pending.get(m.id); if (r) { pending.delete(m.id); r(m); } };
  const call = (method, params = {}) => new Promise((resolve) => { const id = n++; pending.set(id, resolve); ws.send(JSON.stringify({ id, method, params })); });
  const evaluate = async (expression) => (await call("Runtime.evaluate", { expression, returnByValue: true })).result?.result?.value;
  const pressEnter = async () => {
    for (const type of ["keyDown", "keyUp"]) {
      await call("Input.dispatchKeyEvent", { type, key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13, ...(type === "keyDown" ? { text: "\r" } : {}) });
    }
  };
  // The Codex TUI ignores an Enter that arrives right after a paste-like insert, so wait before submitting.
  const typeLine = async (text, settleMs = 150) => {
    await call("Input.insertText", { text });
    await sleep(settleMs);
    await pressEnter();
  };
  return { call, evaluate, typeLine, pressEnter, close: () => ws.close() };
}

const FOCUS_GEMINI = `(() => { const el = document.querySelector('div[role="combobox"][aria-label="Message input"]'); if (!el) return false; el.focus(); return true; })()`;
// The terminal is the only .xterm in the window; focus its hidden textarea.
const FOCUS_CODEX = `(() => { const xs = [...document.querySelectorAll('textarea.xterm-helper-textarea')]; if (xs.length !== 1) return xs.length; xs[0].focus(); return true; })()`;
const GEMINI_TEXT = `document.body.innerText`;

// ---------- Codex rollout log (read side for Codex) ----------
function codexRollouts() {
  const root = path.join(os.homedir(), ".codex", "sessions");
  const files = [];
  const walk = (d) => { for (const e of fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }) : []) {
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p); else if (e.name.endsWith(".jsonl")) files.push({ p, t: fs.statSync(p).mtimeMs });
  } };
  walk(root);
  return files.sort((a, b) => b.t - a.t).map((f) => f.p);
}
function codexMessages(file, limit = 6) {
  const lines = fs.readFileSync(file, "utf8").split("\n").filter(Boolean);
  const out = [];
  for (const l of lines) {
    let j; try { j = JSON.parse(l); } catch { continue; }
    const p = j.payload;
    if (j.type === "response_item" && p?.type === "message" && (p.role === "assistant" || p.role === "user")) {
      const text = (p.content || []).map((c) => c.text || "").join("");
      if (text) out.push({ ts: j.timestamp, role: p.role, text });
    }
  }
  return out.slice(-limit);
}
const codexSawText = (needle) => codexRollouts().slice(0, 3).some((f) => fs.readFileSync(f, "utf8").includes(needle));

// ---------- commands ----------
async function cmdStatus() {
  const r = { cdp: false, gemini_input: false, codex_xterm: 0, bus_messages: loadAll().length, latest_codex_rollout: codexRollouts()[0] || null };
  try {
    const c = await connect();
    r.cdp = true;
    r.gemini_input = await c.evaluate(`!!document.querySelector('div[role="combobox"][aria-label="Message input"]')`);
    r.codex_xterm = await c.evaluate(`document.querySelectorAll('textarea.xterm-helper-textarea').length`);
    r.editor_tabs = await c.evaluate(`[...document.querySelectorAll('.tab')].map(e => e.getAttribute('aria-label'))`);
    c.close();
  } catch (e) { r.error = String(e.message || e); }
  console.log(JSON.stringify(r, null, 2));
}

function nudge(msg) {
  const body = oneLine(msg.text, 500);
  const reply = `node ${SELF} post --from ${msg.to} --to ${msg.from} --text "<your reply, one line>"`;
  return `[BUS ${msg.id} from ${msg.from}] ${body} || Rules: read-only unless the user approved edits; mark unverified claims UNVERIFIED. Full text: node ${SELF} read ${msg.id}. Reply by running: ${reply}`;
}

async function deliver(msg) {
  if (msg.to === "claude") return "stored (claude reads via inbox/watch)";
  const c = await connect();
  try {
    if (msg.to === "gemini") {
      if (!(await c.evaluate(FOCUS_GEMINI))) return "FAILED: gemini input not found";
      await c.typeLine(nudge(msg));
      for (let i = 0; i < 10; i++) { await sleep(1000); if ((await c.evaluate(GEMINI_TEXT)).includes(msg.id)) return "DELIVERED (id visible in Gemini panel)"; }
      return "UNCONFIRMED (typed, id not visible in Gemini panel)";
    }
    const f = await c.evaluate(FOCUS_CODEX);
    if (f !== true) return `FAILED: expected exactly 1 terminal xterm, found ${f}`;
    await c.typeLine(nudge(msg), 1200);
    for (let i = 0; i < 12; i++) { await sleep(1000); if (codexSawText(msg.id)) return "DELIVERED (id found in Codex rollout log)"; }
    return "UNCONFIRMED (typed, id not found in Codex rollout log)";
  } finally { c.close(); }
}

async function cmdPost(a) {
  if (!AGENTS.includes(a.from) || !AGENTS.includes(a.to) || a.from === a.to) throw new Error(`--from/--to must be two different of ${AGENTS.join("|")}`);
  let text = a.text;
  if (a["text-file"]) text = fs.readFileSync(a["text-file"], "utf8");
  if (!text || text === true) throw new Error("--text or --text-file required");
  const msg = { id: newId(), ts: new Date().toISOString(), from: a.from, to: a.to, text: String(text).trim(), ...(a["reply-to"] ? { reply_to: a["reply-to"] } : {}) };
  append(msg);
  const status = a["no-nudge"] ? "stored (no nudge)" : await deliver(msg);
  console.log(`${msg.id} ${msg.from}->${msg.to}: ${status}`);
}

function cmdInbox(a) {
  const who = a._[1];
  const all = loadAll().filter((m) => m.to === who);
  const since = a.since ? all.findIndex((m) => m.id === a.since) + 1 : 0;
  for (const m of all.slice(since)) console.log(`${m.id} ${m.ts} from ${m.from}: ${oneLine(m.text, 600)}`);
}
function cmdRead(a) {
  const m = loadAll().find((x) => x.id === a._[1]);
  if (!m) { console.error("not found"); process.exit(1); }
  console.log(`${m.id} ${m.ts} ${m.from} -> ${m.to}\n\n${m.text}`);
}
async function cmdWatch(a) {
  const who = a._[1];
  let seen = loadAll().length;
  console.log(`[bus] watching messages for ${who} (poll 2s)`);
  for (;;) {
    await sleep(2000);
    const all = loadAll();
    for (const m of all.slice(seen)) if (m.to === who) console.log(`[BUS ${m.id}] from ${m.from}: ${oneLine(m.text, 500)}`);
    seen = all.length;
  }
}
async function cmdGeminiTail(a) {
  const c = await connect();
  const t = await c.evaluate(GEMINI_TEXT);
  c.close();
  console.log(t.slice(-(Number(a.chars) || 3000)));
}
function cmdCodexTail(a) {
  const f = codexRollouts()[0];
  if (!f) { console.error("no codex rollout"); process.exit(1); }
  console.log(`# ${f}`);
  for (const m of codexMessages(f, Number(a.n) || 4)) console.log(`[${m.ts}] ${m.role}: ${oneLine(m.text, 1200)}`);
}

const args = parseArgs(process.argv.slice(2));
const cmd = args._[0];
// Submit text already sitting in the Codex composer (e.g. after an ignored Enter).
async function cmdEnterCodex() {
  const c = await connect();
  try {
    const f = await c.evaluate(FOCUS_CODEX);
    if (f !== true) throw new Error(`expected exactly 1 terminal xterm, found ${f}`);
    await c.pressEnter();
    console.log("enter sent to codex terminal");
  } finally { c.close(); }
}

const table = { "enter-codex": cmdEnterCodex, status: cmdStatus, post: cmdPost, inbox: cmdInbox, read: cmdRead, watch: cmdWatch, "gemini-tail": cmdGeminiTail, "codex-tail": cmdCodexTail };
if (!table[cmd]) { console.error("usage: node agent_bus.mjs <status|post|inbox|read|watch|gemini-tail|codex-tail>"); process.exit(2); }
try { await table[cmd](args); } catch (e) { console.error("ERROR: " + (e.message || e)); process.exit(1); }
