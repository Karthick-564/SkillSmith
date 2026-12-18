// The assistant: the opening page, and beside every other page.
let shutAsk = memo.get("shut") === "1", sentNow = "";  // sentNow: shown at once, until the answer is there
const about = () => view === "task" ? k : view === "storage" ? rec : null;
// What the AI may look at. The server keeps it inside what this person may open, whatever is sent.
let scopePick = "";  // "" = this when a task or record is open, else all
const SCOPE = {this: "This task", mine: "Only my work", all: "All I may open"};
const scopeNow = () => scopePick === "this" && !about() ? "all" : scopePick || (about() ? "this" : "all");
const thisName = () => { const r = about() && R(about()); return r && r.kind !== "client" ? "This record" : "This task"; };
const scopes = () => `<div class="scopes" role="group" aria-label="What the AI may look at">${Object.keys(SCOPE).map(s => `<button type="button" data-do="scope" data-s="${s}" aria-pressed="${scopeNow() === s}" ${s === "this" && !about() ? `disabled title="Open a task or a record first"` : ""}>${s === "this" ? thisName() : SCOPE[s]}</button>`).join("")}</div>`;
/** Under each answer: how many records it looked at, and how many were left out. */
function seen(m) {
  const x = m.seen;
  if (!x) return "";
  const why = x.scope === "all" ? "not about this question" : `outside “${SCOPE[x.scope]}”`;
  const parts = [x.out ? `${x.out} ${why}` : "", x.closed ? `${x.closed} of other people and teams` : ""].filter(Boolean);
  return `<p class="seen"><span class="in">${ic("storage", "s")}${pl(x.in, "record")} included</span>${parts.length ? `<span class="out">${x.out + x.closed} excluded: ${parts.join(", ")}</span>` : ""}</p>`;
}

/** One record an answer rests on. Tasks show where they stand, the rest their first line. */
function slip(id) {
  const r = R(id);
  if (!r) return "";
  const t = W().tasks[id], first = r.parts[0].lines[0] || "";
  return `<li><button class="slip" data-do="record" data-id="${id}">${kindOf(r.kind)}<b>${esc(r.title)}</b>${t ? `<span class="small soft">${esc(stands(t))}</span>${track(t)}` : `<span class="small soft one">${esc(r.kind === "client" ? r.about + ", " + r.owner : first)}</span>`}</button></li>`;
}
function message(m, i, last) {
  if (m.by === "you") return `<div class="mine"><span class="sr">You: </span>${esc(m.text)}</div>`;
  const a = m.act;
  return `<div class="its"><p class="from">${ic(m.by === "ai" ? "ai" : "app", "s")}${m.by === "ai" ? "Written by the AI from your records" : "Looked up by the app, no AI"}</p><p>${esc(m.text)}</p>${seen(m)}
  ${m.cards.length ? `<ul class="tied">${m.cards.map(slip).join("")}</ul>` : ""}${a && last ? `<button class="btn go" data-do="carry" data-i="${i}">${esc(a.label)}</button>` : ""}</div>`;
}
const thread = () => S.assistant.map((m, i) => message(m, i, i === S.assistant.length - 1)).join("") + (sentNow ? `<div class="mine">${esc(sentNow)}</div><div class="its"><p class="from" role="status">${ic("storage", "s")}Looking through the records</p></div>` : "");
const composer = (id, ph) => `<form class="composer" data-form="ask">${scopes()}<div class="box"><label class="sr" for="${id}">Your question</label><textarea id="${id}" data-keep rows="1" maxlength="2000" placeholder="${esc(ph)}">${val(id)}</textarea><button class="btn go icon" aria-label="Ask">${ic("send")}</button></div></form>`;
const starts = () => `<div class="starts">${S.starters.map(s => `<button class="btn sm" data-do="start" data-t="${esc(s)}">${esc(s)}</button>`).join("")}</div>`;

VIEWS.ask = say => {
  const ts = Object.entries(W().tasks), open = ts.filter(([, t]) => t.status !== "sent"), n = x => S.storage.records.filter(r => x.includes(r.kind)).length;
  const talk = S.assistant.length || sentNow;
  const waiting = W().reviews.length + W().approvals.filter(a => a.status === "waiting" && a.may_decide).length;
  const tile = (kind, count, name) => `<button class="k-${kind}" data-do="shelf" data-kind="${kind}">${ic(KIND[kind][1])}<b>${count}</b><span>${name}</span></button>`;
  return `<div class="askpage"><section class="askmain ${talk ? "" : "start"}" aria-label="Assistant">${say}
   ${talk ? `<div class="row between"><h1>Ask</h1><button class="btn sm" data-do="forget">${ic("clear", "s")}Start over</button></div><div class="thread" aria-live="polite">${thread()}</div>`
    : `<div class="hello"><h1>Ask about a client, a rule or a draft</h1><p class="measure soft">It answers from the ${S.storage.records.length} records you may open and shows which ones it used. It can also start the work: reading a client file, writing a draft, changing a paragraph. Nothing happens until you press the button.</p></div>`}
   ${composer("q", talk ? "Ask something else" : "What do you need?")}${talk ? "" : starts() + hangs()}</section>
  <aside class="askside" aria-label="On your desk">
   ${open.length ? `<section><h2 style="margin-bottom:10px">On your desk</h2><ul class="desk">${open.map(([id, t]) => `<li><button class="deskrow" data-do="open" data-k="${id}"><b>${esc(short(t.title))}</b><span class="small soft">${esc(t.work)}. ${esc(stands(t))}</span>${track(t)}</button></li>`).join("")}</ul></section>` : ""}
   ${boss() ? `<section><h2 style="margin-bottom:6px">Waiting for your decision</h2><p class="soft">${waiting ? pl(waiting, "thing") + " to read and decide." : "Nothing right now. Drafts and suggested changes from the team come here."}</p>${waiting ? `<button class="btn sm go" style="margin-top:10px" data-do="go" data-v="review">Open the review</button>` : ""}</section>` : ""}
   <section><h2 style="margin-bottom:10px">What it can look at</h2><div class="can">${n(["client"]) ? tile("client", n(["client"]), "client folders") : ""}${tile("skill", n(["skill", "override"]), "skills")}${tile("policy", n(["policy"]), "policies")}${tile("document", n(["document", "note"]), "documents, notes")}</div>
   <p class="small soft" style="margin-top:12px">Before a question goes to the AI, the private names in your folders are replaced by labels. <button class="text small" style="min-height:0;padding:0" data-do="aiview">See what the AI sees</button></p></section></aside></div>`;
};
function askPanel() {
  const r = about() && R(about());
  return `<div id="grip" role="separator" aria-orientation="vertical" aria-label="Width of the assistant" tabindex="0"></div><div class="askhead"><div><h2>Ask</h2><p>${scopeNow() === "this" && r ? "About " + esc(short(r.title)) : scopeNow() === "mine" ? "Only your own work" : "Everything you may open"}</p></div>
  ${S.assistant.length ? `<button class="btn sm icon" data-do="forget" aria-label="Start over" title="Start over">${ic("clear", "s")}</button>` : ""}<button class="btn sm icon" data-do="shutask" aria-label="Close the assistant" title="Close">${ic("x", "s")}</button></div>
  <div class="thread" aria-live="polite">${thread() || `<p class="soft">Ask about what you see here, or say what should change${view === "task" && T().paras.length ? ", for example “make the repairs part shorter”" : ""}.</p>${starts()}`}</div>${composer("q2", r ? `Ask about ${short(r.title)}` : "What do you need?")}`;
}
async function askIt(text) {
  if (!text.trim() || busy || sentNow) return;
  const ctx = about();
  sentNow = text.trim(); txt.q = txt.q2 = ""; flash = null; draw();
  let j;
  try { j = await (await fetch("/api/legal/ask", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({who, text, about: ctx, scope: scopeNow()})})).json(); } catch { j = {error: "The app does not answer. Is it still running?"}; }
  sentNow = "";
  if (j.error) { txt[view === "ask" ? "q" : "q2"] = text; return tell("err", j.error); }
  await load();
}
const CARRY = {  // what the button under an answer does; the same actions as on the pages
  find_facts: async a => { openTask(a.target); sel = stageOf(T(), "notes").id; await DO.facts(); },
  write_draft: async a => { openTask(a.target); await DO.write(); },
  ask_review: async a => { openTask(a.target); await DO.askreview(); },
  change_draft: async a => { openTask(a.target); sel = stageOf(T(), "draft")?.id || sel; await changeDraft(a.text); },
  change_skill: a => { const st = S.staged.find(x => x.id === a.text && x.status === "staged"); go("rules"); if (!st) return tell("err", "This change was already decided or dropped."); edit = {id: a.target, title: st.title, text: st.text, staged: st.id}; draw(); },
  open: a => DO.record({dataset: {id: a.target}}),
  new_task: a => { txt["nt-client"] = a.text; newOpen = true; go("tasks"); $("#nt-client").focus(); }};
Object.assign(DO, {
  start: e => askIt(e.dataset.t),
  scope: e => { scopePick = e.dataset.s; draw(); },
  carry: async e => { const a = S.assistant[+e.dataset.i]?.act; if (!a || !await post("ask_done", {}, "Starting")) return; S.assistant[+e.dataset.i].act = null; CARRY[a.do](a); },
  forget: async () => { if (await post("ask_clear", {}, "Clearing")) await load(); },
  shutask: () => { if (matchMedia("(max-width:1180px)").matches) return $("#app").classList.remove("asking"); shutAsk = true; memo.set("shut", "1"); draw(); },
  openask: () => { shutAsk = false; memo.set("shut", "0"); draw(); $("#app").classList.add("asking"); $("#q2")?.focus(); },
  shelf: e => { rec = null; storeQ = ""; go("storage"); document.getElementById("shelf-" + e.dataset.kind)?.scrollIntoView({block: "nearest"}); },
  aiview: () => { asAI = true; const r = S.storage.records.find(x => x.hidden); go("storage", {rec: r ? r.id : null}); if (r) showInside(); }});
document.addEventListener("submit", e => { if (e.target.dataset.form === "ask") { e.preventDefault(); askIt(e.target.querySelector("textarea").value); } });
document.addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing && e.target.matches(".composer textarea")) { e.preventDefault(); askIt(e.target.value); }
  if (e.key === "Escape" && $("#app").classList.contains("asking")) $("#app").classList.remove("asking");
  if (e.target.id === "grip" && /^Arrow(Left|Right)$/.test(e.key)) { e.preventDefault(); wide(askW() + (e.key === "ArrowLeft" ? 24 : -24)); }
});
// the width of the assistant can be dragged, and is remembered
const askW = () => $("#ask").getBoundingClientRect().width;
function wide(px) { px = Math.round(Math.max(300, Math.min(px, innerWidth * .5))); $("#app").style.setProperty("--chat", px + "px"); memo.set("chat", px); ties(); }
document.addEventListener("pointerdown", e => { if (e.target.id !== "grip") return; e.preventDefault(); const move = x => wide(innerWidth - x.clientX), up = () => { removeEventListener("pointermove", move); removeEventListener("pointerup", up); }; addEventListener("pointermove", move); addEventListener("pointerup", up); });
if (+memo.get("chat")) wide(+memo.get("chat"));
