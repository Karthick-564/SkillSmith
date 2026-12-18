// Address, loading, sending actions, keeping focus and typed text, and messages.
import { html, put, $, due } from "./ui.js";
import { rail, work, older, under } from "./steps.js";
import { uses, card, ui } from "./doc.js";
import { library, item, kinds, lib } from "./library.js";
import { form, start, ed, here, retire, firm, team } from "./manage.js";
import { home, approvals } from "./appr.js";

let sending = null, who = localStorage.getItem("work-who") || "ira", S = null, C = null, L = null, K = null, X = null, busy = "", hold = {}, last = "";
const main = $("#main"), pop = $("#card");

async function api(name, q = {}, body) {
  try {
    const r = await fetch(`/api/work/${name}${body ? "" : "?" + new URLSearchParams({ who, ...q })}`, body && { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ who, ...body }) });
    return { code: r.status, ...(await r.json()) };
  } catch { return { code: 0, error: "No connection. Nothing was saved. Please try again." }; }
}
let timer;
function say(text, bad) { put($("#say"), html`<p class="${bad ? "no" : ""}">${text}</p>`); clearTimeout(timer); timer = setTimeout(() => put($("#say"), ""), bad ? 9000 : 4000); }
const at = () => location.hash.slice(1).split("/").map(decodeURIComponent);

// ---------- drawing: typed text, focus and scroll position survive ----------
function keep() { for (const e of main.querySelectorAll("input[id],textarea[id],select[id]")) if (e.type !== "file" && e.value !== (e.tagName === "SELECT" ? ([...e.options].find(o => o.defaultSelected)?.value ?? e.options[0]?.value) : e.defaultValue)) hold[e.id] = e.value; }
function draw(h) {
  const f = document.activeElement?.id, sel = document.activeElement?.selectionStart, y = scrollY;
  keep(); put(main, h);
  for (const [id, v] of Object.entries(hold)) { const e = document.getElementById(id); if (e) e.value = v; }
  hold = {};
  const e = f && f !== "main" && document.getElementById(f);
  if (e) { e.focus({ preventScroll: true }); try { e.setSelectionRange(sel, sel); } catch { } }
  scrollTo(0, y);
}
function top() {
  const [p, id] = at(), on = p || "work", me = S.me, link = (k, t, n) => html`<a href="#${k}" ${on === k || (on === "case" && k === (C && !C.mine ? "approvals" : "work")) ? html`aria-current="page"` : ""}>${t}${n ? html` <span class="count">${n}</span>` : ""}</a>`;
  const teams = [...new Set(S.people.map(x => x.team))];
  put($("#top"), html`<a class="brand" href="#work">SkillSmith</a><nav aria-label="Main">${me.admin ? link("firm", "The firm") : link("work", "My work")}${me.decides ? link("approvals", "Approvals", S.asked.length) : ""}${me.lead ? link("team", "My team") : ""}${link("library", "Library", me.hints)}${link("kinds", "Kinds of work")}</nav>
   <div class="person"><label class="small" for="who">You are</label><select id="who">${teams.map(t => html`<optgroup label="${t}">${S.people.filter(x => x.team === t).map(x => html`<option value="${x.id}" ${x.id === who ? html`selected` : ""}>${x.name}, ${x.title}</option>`)}</optgroup>`)}</select><p class="limit">A demo without login. ${S.limit}</p></div>`);
}
function caseView() {
  const [, , old] = at(), c = C, past = old && c.steps.find(s => s.id === old && s.state !== "now"), plain = !c.used.some(d => d.given);
  draw(html`<div class="row between head"><div><h1>${c.title}</h1><p class="soft">${c.kind}</p></div><div style="text-align:right"><p>${c.open ? html`Waiting for <b>${c.waiting}</b>` : "Finished"}</p><p class="small">${c.left === null ? "" : c.left < 0 ? due(c) : html`Due ${due(c)}`}</p></div></div>
   <div class="folder ${plain ? "wide" : ""}">${rail(c)}<div class="paper"><div class="work">${past ? older(c, old) : html`${c.open ? html`<h2 id="step" class="sr">${c.step.name}</h2>` : ""}${work(c)}`}</div></div>${plain ? "" : html`<aside class="index" aria-label="What this step uses">${uses(c)}</aside>`}${under(c)}</div>`);
}
// #library, #library/missing, #library/new/<place>, #library/hint/<id>, #library/<id>, #library/<id>/edit/<version>, #library/<id>/retire
async function libraryPage([, id, sub, v]) {
  const views = ["missing", "suggestions", "retired"], got = x => x.error ? () => draw(html`<p class="note">${x.error} <a href="#library">Library</a></p>`) : null;
  L = await api("library");
  if (L.error || !id || views.includes(id)) return got(L) || (() => draw(library(L, S.me, id)));
  if (id === "new") {
    const p = L.form.places.find(x => x.id === sub), team = p?.team || (S.me.admin ? (L.form.teams.find(t => t.id !== "firm") || L.form.teams[0]).id : S.me.team_id);
    const x = { kind: p?.kind || "policy", team };
    start({ ...x, places: p ? [p.id] : here(L.form, x).map(q => q.id) });
    return () => draw(form(L, S.me));
  }
  if (id === "hint") {
    const h = L.hints.find(x => x.id === sub);
    if (!h?.decide) return () => draw(html`<p class="note">This suggestion is already decided. <a href="#library/suggestions">Suggestions</a></p>`);
    start(structuredClone(h.item), h); await look();
    return () => draw(form(L, S.me));
  }
  X = await api("item", { id });
  if (X.error) return got(X);
  if (sub === "edit") { const old = X.history.find(h => String(h.v) === v); start({ ...structuredClone(X.raw), ...(old && { text: old.words, title: old.title }) }); return () => draw(form(L, S.me)); }
  if (sub === "retire" || sub === "back") {
    start({ id, retired: sub === "retire" });
    const r = await api("act", {}, { action: "lib_effect", item: ed.item });
    if (r.error) return got(r);
    Object.assign(ed, { effect: r.effect, may: r.may }); return () => draw(retire(X, r.effect));
  }
  return () => draw(item(X, S.me, L.form));
}
async function look() { const r = await api("act", {}, { action: "lib_effect", item: ed.item }); if (r.error) { say(r.error, true); return false; } ed.effect = r.effect; ed.may = r.may; return true; }

async function load() {
  const here = location.hash, p = at()[0];
  S = await api("state");
  if (S.error) { if (S.code === 403 && who !== "ira") { who = "ira"; return load(); } return draw(html`<p class="note no">${S.error}</p>`); }
  if (S.me.admin && (!p || p === "work")) { location.replace("#firm"); return; }
  const page = async (name, f) => { const x = await api(name); return () => draw(x.error ? html`<p class="note">${x.error} <a href="#work">My work</a></p>` : f(x)); };
  let view;
  if (p === "case") { C = await api("case", { id: at()[1] }); view = C.error ? () => { draw(html`<p class="note">${C.error} <a href="#work">My work</a></p>`); C = null; } : caseView; }
  else if (p === "library") view = await libraryPage(at());
  else if (p === "kinds") view = await page("definitions", x => { K = x; return kinds(K); });
  else if (p === "firm") view = await page("firm", firm);
  else if (p === "team") view = await page("team", team);
  else if (p === "approvals") view = () => draw(approvals(S));
  else view = () => draw(home(S));
  if (here !== location.hash) return;
  top();
  try { view(); } catch (e) { console.error(e); draw(html`<p class="note no">This part could not be shown. Your work is saved. <a href="#work">My work</a></p>`); }
}
const redraw = () => { const [p, id] = at(); return p === "case" ? caseView() : p === "kinds" ? draw(kinds(K)) : p === "library" ? draw(["new", "hint"].includes(id) || at()[2] === "edit" ? form(L, S.me) : library(L, S.me, id)) : load(); };

// ---------- sending ----------
const WAIT = { find: "Reading your notes", draft: "Writing a first draft", ask: "Reading the message" };
async function act(action, data = {}, good = "Saved.") {
  if (busy) return false;
  busy = action;
  const b = document.activeElement;
  if (b?.classList.contains("btn")) b.disabled = true;
  if (WAIT[action]) put($("#say"), html`<p class="busy">${WAIT[action]}…</p>`);
  const before = C?.stage, r = await api("act", {}, { case: C?.id, rev: C?.rev, stage: C?.stage, action, ...data });
  busy = "";
  if (b) b.disabled = false;
  if (r.error) { say(r.error, true); if (r.code === 409) await load(); return false; }
  if (action === "new") { location.hash = "case/" + r.case.id; return true; }
  ui.edit = null;
  if (sending) clear(sending); // what was sent must not come back into the empty field
  if (r.case) { C = r.case; S = await api("state"); top(); caseView(); if (C.stage !== before || !C.open) { scrollTo(0, 0); main.focus({ preventScroll: true }); } } else location.hash = "approvals";
  say(r.case && C.stage !== before && C.open ? `Next: ${C.step.name}. Waiting for: ${C.waiting}.` : good);
  return true;
}
const clear = form => { for (const e of form.elements) if (e.id) { delete hold[e.id]; if (e.tagName !== "SELECT") e.value = e.defaultValue; else e.selectedIndex = Math.max(0, [...e.options].findIndex(o => o.defaultSelected)); } };

const DO = {
  done: () => act("done"), find: () => act("find", {}, "Please check what was found."), draft: () => act("draft", {}, "The draft is ready. Please check it."), ready: () => act("ready"), sent: () => act("sent"), again: () => act("again"), restore: () => act("restore", {}, "Back to the approved version."),
  yes: e => act("fact", { key: e.dataset.key, how: "yes" }, "Confirmed."), unknown: e => act("fact", { key: e.dataset.key, how: "unknown" }, "Kept on the list."), choose: e => act("choose", { item: e.dataset.item }),
  accept: e => act("decide", { item: e.dataset.item, how: "yes" }, "Accepted."), refuse: e => act("decide", { item: e.dataset.item, how: "no" }, "Refused."), undo: e => act("decide", { item: e.dataset.item, how: "undo" }, "Undone."),
  edit: e => { ui.edit = e.dataset.block; caseView(); const t = $("#edit"); t.focus(); t.setSelectionRange(t.value.length, t.value.length); }, noedit: () => { const k = ui.edit; ui.edit = null; $("#edit").value = $("#edit").defaultValue; caseView(); $(`[data-do=edit][data-block="${k}"]`)?.focus(); },
  clean: () => { ui.clean = true; caseView(); }, marks: () => { ui.clean = false; caseView(); },
  fix: e => { const f = C.facts.find(x => x.key === e.dataset.key), v = prompt(`${f.label}${f.options.length ? " (" + f.options.join(" or ") + ")" : ""}`, f.raw); if (v !== null && v.trim()) act("fact", { key: f.key, value: v }); },
  line: e => { const l = [...document.querySelectorAll("[data-line]")].find(x => x.tagName === "LI" && x.dataset.line === e.dataset.line); document.querySelectorAll(".lines .hit").forEach(x => x.classList.remove("hit")); l?.classList.add("hit"); l?.scrollIntoView({ block: "center" }); },
  sample: () => { $("#n-text").value = C.step.sample.notes; $("#n-from").value = C.step.sample.who || ""; }, samplemsg: () => { $("#o-why").value = C.step.sample.message; },
  copy: () => navigator.clipboard.writeText(C.needed.map(q => "- " + q.ask).join("\n")).then(() => say("Copied."), () => say("Copying is not allowed here.", true)),
  leave: e => { const why = e.dataset.why ? prompt(`${e.dataset.name}: why?`) : ""; if (why !== null) act("leave", { name: e.dataset.name, reason: why }); },
  download: () => { const d = C.doc, a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([`${C.limit}\n\n${d.title}, version ${d.version}\n\n` + d.blocks.map((b, i) => `${i + 1} ${b.title}\n${b.text}`).join("\n\n")], { type: "text/plain" })); a.download = `${d.title}, version ${d.version}.txt`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); },
  original: async () => { const r = await api("act", {}, { action: "lib_original" }); say(r.error || "The library is as it was delivered.", !!r.error); load(); },
  fresh: async e => { const r = await api("act", {}, { action: "lib_fresh", id: e.dataset.id }); say(r.error || "Noted: still right.", !!r.error); load(); },
  kind: e => { lib.kind = e.dataset.k; redraw(); }, libclear: () => { Object.assign(lib, { q: "", kind: "", team: "", look: false }); const q = $("#lq"); if (q) q.value = q.defaultValue; redraw(); }, teamlib: e => { Object.assign(lib, { q: "", kind: "", look: false, team: e.dataset.team }); location.hash = "library"; },
  kindat: e => { lib.at = { kind: e.dataset.k }; redraw(); }, stepat: e => { lib.at = { ...lib.at, step: +e.dataset.i }; redraw(); $(".tabs .now button")?.focus({ preventScroll: true }); },
  reset: async () => { const r = await api("act", {}, { action: "reset" }); say(r.error || "The demo cases are back at the start.", !!r.error); load(); },
  libby: e => { lib.by = e.dataset.k; redraw(); },
};
const FORM = {
  fact: f => act("fact", { key: f.dataset.key, value: f.elements[f.dataset.key].value }), edit: f => act("edit", { block: f.dataset.block, text: f.elements.text.value }, "Saved. Kept for this case only."),
  ask: f => act("ask", { by: f.dataset.by, text: f.elements.text.value }, "Done. Please look at the marked changes."), note: f => act("note", { text: f.elements.text.value, from: f.elements.from.value }),
  names: f => act("names", { names: Object.fromEntries([...f.querySelectorAll("input:checked")].map(i => [i.dataset.name, i.value === "yes"])) }), new: f => act("new", { workflow: f.elements.workflow.value, title: f.elements.title.value }),
  effect: async () => { if (await look()) { redraw(); $("#effect").scrollIntoView({ block: "nearest" }); } },
  publish: async (f, b) => {
    const boss = ed.may, why = f.elements.why.value, no = b?.value === "no", base = { item: ed.item, mark: ed.effect.mark, why };
    const r = await api("act", {}, ed.hint ? { action: "lib_answer", hint: ed.hint.id, yes: !no, ...base } : { action: boss ? "lib_publish" : "lib_suggest", ...base });
    if (r.error) { say(r.code === 409 ? "The library changed in the meantime. Here is the effect as it is now." : r.error, true); if (r.code === 409 && await look()) redraw(); return; }
    say(no ? "Refused. " + ed.hint.by + " sees your reason." : r.id ? { added: "Published.", changed: "Published as a new version.", retired: "Retired.", "put back": "It counts again." }[r.what] : "Sent. You find the answer under Suggestions.");
    location.hash = r.id ? "library/" + r.id : "library/suggestions";
  },
  outcome: (f, b) => act("outcome", { name: b.value, reason: f.elements.reason?.value, mark: C.step.mark, sets: Object.fromEntries(C.step.sets.map(q => [q.key, f.elements[q.key].value])) }),
};

main.addEventListener("click", e => {
  const b = e.target.closest("[data-do]"), s = e.target.closest("[data-src]");
  if (b) { e.preventDefault(); DO[b.dataset.do](b); } else if (s) same(s.dataset.src, s);
});
main.addEventListener("submit", async e => { e.preventDefault(); const f = e.target; sending = f; await FORM[f.dataset.form](f, e.submitter); sending = null; });
main.addEventListener("toggle", e => { if (e.target.dataset?.drawer) ui.open[e.target.dataset.drawer] = e.target.open; }, true);
// Any change in the form makes the effect old, so it has to be looked at again.
const touch = () => { if (ed.effect) { ed.effect = null; redraw(); } };
main.addEventListener("input", e => {
  const d = e.target.dataset;
  if ("q" in d) { lib.q = e.target.value; redraw(); } else if (["title", "text", "review_by"].includes(d.ed)) { ed.item[d.ed] = e.target.value; touch(); } else if (["n", "words"].includes(d.ck)) { ed.item.check[d.ck] = e.target.value; touch(); }
});
function edit(e) {
  const d = e.dataset, x = ed.item, set = () => { ed.effect = null; hold = {}; for (const q of main.querySelectorAll("[data-ed],[data-ck]")) if (q.id) q.value = q.defaultValue ?? q.value; redraw(); };
  if ("fact" in d) { const t = $("#e-text"), v = `[${e.value}]`; if (!e.value) return; t.setRangeText(v, t.selectionStart, t.selectionEnd, "end"); x.text = t.value; e.selectedIndex = 0; touch(); $("#e-text").focus(); return; }
  if (d.place) { x.places = e.checked ? [...x.places, d.place] : x.places.filter(p => p !== d.place); return touch(); }
  if (d.ck === "fact") { x.check.fact = e.value; return touch(); }
  if (d.ed === "check") x.check = e.value ? { type: e.value } : null;
  else if (d.ed === "mine") x.mine = e.checked;
  else if (["kind", "team", "part", "when"].includes(d.ed)) x[d.ed] = e.value; else return;
  if (["kind", "team", "mine"].includes(d.ed)) { if (d.ed === "team" || x.kind !== "skill") x.mine = false; if (x.team === "firm" && !["policy", "skill"].includes(x.kind)) x.kind = "policy"; if (d.ed === "team") Object.assign(x, { part: "", when: "", check: null }); x.places = here(L.form, x).map(p => p.id); }
  set();
}
main.addEventListener("change", async e => {
  const d = e.target.dataset;
  if ("ed" in d || "place" in d || "fact" in d || "ck" in d) edit(e.target);
  else if ("libteam" in d) { lib.team = e.target.value; redraw(); } else if ("hand" in d) {
    if (!e.target.value) return;
    const r = await api("act", {}, { action: "hand", case: d.hand, rev: +d.rev, to: e.target.value }); say(r.error || `${e.target.selectedOptions[0].text} has the case now.`, !!r.error); hold = {}; main.replaceChildren(); load();
  } else if ("look" in d) { lib.look = e.target.checked; redraw(); } else if ("file" in d && e.target.files[0]) {
    const f = e.target.files[0], docx = f.name.toLowerCase().endsWith(".docx");
    if (f.size > 3e6) return say("Please add files under 3 MB.", true);
    act("note", { name: f.name, from: $("#n-from").value, ...(docx ? { b64: btoa(new Uint8Array(await f.arrayBuffer()).reduce((s, x) => s + String.fromCharCode(x), "")) } : { text: await f.text() }) });
  }
});
$("#top").addEventListener("change", e => { who = e.target.value; localStorage.setItem("work-who", who); hold = {}; ui.edit = null; C = null; if (["case", "firm", "team"].includes(at()[0]) || at()[0] === "library" && at()[1]) location.hash = "work"; else load(); });

// ---------- the card on a tag: opens on hover, focus and tap; Escape closes it; the mouse can move onto it ----------
const find = (k, el) => { const [kind, id] = [k.slice(0, k.indexOf(":")), k.slice(k.indexOf(":") + 1)], b = el.closest("[data-block]")?.dataset.block; return (b && C.doc.blocks.find(x => x.id === b).sources.find(s => s.kind === kind && s.id === id)) || C.used.find(d => d.kind === kind)?.cards.find(x => x.id === id); };
let shut;
function open(el) {
  const s = C && find(el.dataset.src, el);
  if (!s) return;
  clearTimeout(shut); pop.className = "pop k-" + el.dataset.src.split(":")[0]; put(pop, card({ ...s, kind: el.dataset.src.split(":")[0] }, !!el.closest("[data-block]"))); pop.hidden = false;
  const r = el.getBoundingClientRect(), below = r.bottom + pop.offsetHeight + 8 < innerHeight;
  pop.style.left = Math.max(8, Math.min(r.left, innerWidth - pop.offsetWidth - 8)) + scrollX + "px"; pop.style.top = (below ? r.bottom + 4 : Math.max(4, r.top - pop.offsetHeight - 4)) + scrollY + "px";
}
const close = () => { shut = setTimeout(() => { pop.hidden = true; }, 180); };
for (const [on, off] of [["mouseover", "mouseout"], ["focusin", "focusout"]]) {
  main.addEventListener(on, e => { const t = e.target.closest?.("[data-src]"); if (t) open(t); });
  main.addEventListener(off, e => { if (e.target.closest?.("[data-src]")) close(); });
}
pop.addEventListener("mouseenter", () => clearTimeout(shut)); pop.addEventListener("mouseleave", close); pop.addEventListener("focusin", () => clearTimeout(shut)); pop.addEventListener("focusout", close);
pop.addEventListener("click", e => { if (e.target.closest("a")) pop.hidden = true; });
// choosing a tag marks every place that uses the same thing
function same(k, el) { const on = last !== k; last = on ? k : ""; main.querySelectorAll(".hit").forEach(x => x.classList.remove("hit")); if (on) for (const x of main.querySelectorAll("[data-src]")) if (x.dataset.src === k) (x.closest("[data-block]") || x).classList.add("hit"); open(el); }

addEventListener("keydown", e => {
  if (e.key === "Escape") pop.hidden = true;
  if (e.ctrlKey && e.key.toLowerCase() === "k") { e.preventDefault(); if (location.hash !== "#library") location.hash = "library"; setTimeout(() => $("#lq")?.focus(), 300); }
});
addEventListener("hashchange", () => { pop.hidden = true; ui.edit = null; hold = {}; put(main, ""); load().then(() => { scrollTo(0, 0); main.focus({ preventScroll: true }); }); });
load();
