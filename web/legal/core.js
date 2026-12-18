// Shared by every part of the legal desk: the state, talking to the server, drawing, and small pieces of markup.
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const pl = (n, one, more) => `${n} ${n === 1 ? one : more || one + "s"}`;
const low = s => s ? s[0].toLowerCase() + s.slice(1) : "";
const H = new URLSearchParams(location.hash.slice(1));
const memo = {get: k => { try { return localStorage.getItem("desk." + k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem("desk." + k, v); } catch { /* private window */ } }};

let S = null, who = H.get("who") || memo.get("who") || "ira", view = H.get("view") || "ask", k = H.get("task"), sel = H.get("stage"), rec = H.get("rec");
let flash = null, busy = false, txt = {};  // txt keeps what was typed while the page is drawn again
const W = () => S.work, T = () => W().tasks[k], me = () => S.people[who], boss = () => me().role !== "lawyer" && me().role !== "analyst";
const R = id => S.storage.records.find(r => r.id === id);
const short = t => t.split(" – ")[0];
const val = (id, d = "") => esc(txt[id] ?? d);
const lead = () => W().lead || "the lead";

// ---------- icons: one set, one stroke ----------
const PATHS = {
  ask: "M4 5h16v11H10l-5 4v-4H4z M8 9h8 M8 12h5", tasks: "M5 4h14v16H5z M9 9h6 M9 13h6 M9 17h3", storage: "M4 4h16v7H4z M4 13h16v7H4z M10 7.5h4 M10 16.5h4", flows: "M4 6h5v5H4z M15 13h5v5h-5z M9 8.5h4a2 2 0 0 1 2 2v5",
  rules: "M12 4v16 M7 20h10 M5 7h14 M5 7l-2.5 6h5z M19 7l-2.5 6h5z", review: "M4 12l5 5L20 6", team: "M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z M3 20c0-3.5 2.5-6 6-6s6 2.5 6 6 M16 5a3 3 0 0 1 0 6 M18 14.5c2 .8 3 2.8 3 5.5",
  client: "M3 6h6l2 2h10v11H3z", skill: "M5 4h11l3 3v13H5z M8 10l1.5 1.5L12 9 M14 11h2 M8 15.500l1.500 1.500L12 14.500 M14 16.500h2", policy: "M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z", document: "M6 3h8l4 4v14H6z M14 3v4h4 M9 12h6 M9 16h6",
  you: "M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M5 21c0-4 3-7 7-7s7 3 7 7", ai: "M12 3l2 6.500L20.500 12 14 14.500 12 21l-2-6.500L3.500 12 10 9.500z", app: "M4 5h16v11H4z M9 20h6 M12 16v4 M8.500 10.500l2.200 2.200 4.300-4.400", send: "M4 12l16-8-5 16-3.500-6z M11.500 14L20 4",
  check: "M5 12.500l4.500 4.500L19 7", alert: "M12 4l9 16H3z M12 10v4 M12 17v.2", lock: "M6 11h12v9H6z M8.500 11V8a3.500 3.500 0 0 1 7 0v3", plus: "M12 5v14 M5 12h14", x: "M6 6l12 12 M18 6L6 18", open: "M9 5l7 7-7 7", pen: "M4 20l1-4L16 5l3 3L8 19z", tie: "M7 12h10 M9 8.500L5.500 12 9 15.500 M15 8.500l3.500 3.500-3.500 3.500", skip: "M6 12h12", file: "M6 3h8l4 4v14H6z M14 3v4h4", clear: "M5 7h14 M10 7V4h4v3 M7 7l1 13h8l1-13"};
const ic = (n, c = "") => `<svg class="ic ${c}" viewBox="0 0 24 24" aria-hidden="true">${(PATHS[n] || PATHS.file).split(" M").map((p, i) => `<path d="${i ? "M" : ""}${p}"/>`).join("")}</svg>`;
const KIND = {client: ["Client folder", "client"], skill: ["Skill", "skill"], policy: ["Policy", "policy"], document: ["Document", "document"], note: ["Note", "document"], override: ["Your own version", "skill"], feedback: ["Feedback", "ask"], file: ["Client file", "client"]};
const kindOf = x => `<span class="kind k-${x}">${ic(KIND[x][1], "s")}${KIND[x][0]}</span>`;
const STEP = {notes: "file", ask: "ask", draft: "pen", check: "policy", feedback: "document", review: "review", send: "send", custom: "you"};

// ---------- server ----------
let loading = 0;  // > 0 while the page is being brought up to date
async function load() { loading++; try { await fresh(); } finally { loading--; } }
async function fresh() {
  let r;
  try { r = await fetch("/api/legal/state?who=" + encodeURIComponent(who)); } catch { $("#main").innerHTML = `<div class="page"><p class="say err">The app does not answer. Start it with <b>python run.py</b>, then load this page again.</p></div>`; return; }
  if (r.status === 403 && who !== "ira") { who = "ira"; return load(); }
  S = await r.json();
  if (!S.storage) { $("#main").innerHTML = `<div class="page"><p class="say err">The app is running older code than this page. Stop it with Ctrl+C and start it again with python run.py. Your saved work is kept.</p></div>`; return; }
  if (k && !W().tasks[k]) { k = null; if (view === "task") view = "tasks"; }
  if (view === "task" && !k) view = "tasks";
  if (view === "task" && !T().stages.some(s => s.id === sel)) sel = cur(T()).id;
  if (rec && !R(rec)) rec = null;
  draw();
}
async function post(name, body = {}, msg = "Saving") {
  if (busy) return null;
  busy = true; flash = null;
  $("#busy span").textContent = msg; $("#busy").classList.add("on");
  let j;
  try { j = await (await fetch("/api/legal/" + name, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({...body, who})})).json(); } catch { j = {error: "The app does not answer. Is it still running?"}; }
  busy = false; $("#busy").classList.remove("on");
  if (j.error) { tell("err", j.error); return null; }
  return j;
}
/** One action on the open task, then everything is loaded again. */
async function act(name, body, msg, ok) {
  const j = await post(name, {id: k, ...body}, msg);
  if (j) { if (ok) flash = ["good", typeof ok === "function" ? ok(j) : ok]; await load(); }
  return j;
}
function tell(kind, text) { flash = [kind, text]; draw(); $(".say")?.scrollIntoView({block: "nearest"}); }
const cur = t => t.stages.find(s => s.state === "todo") || t.stages[t.stages.length - 1];
const stageOf = (t, type) => t.stages.find(s => s.type === type);

// ---------- drawing ----------
const VIEWS = {};  // each file adds its pages here
function go(v, more = {}) {
  view = v; flash = null;
  if ("k" in more) k = more.k;
  if ("sel" in more) sel = more.sel;
  if ("rec" in more) rec = more.rec;
  $("#app").classList.remove("asking");
  draw(); $("#main").scrollTop = 0; $("#main").focus({preventScroll: true});
}
function places() {
  const r = me().role, n = W().approvals.filter(a => a.status === "waiting" && a.may_decide).length + W().reviews.length;
  return [["ask", "Ask", "ask"], ...(r === "admin" ? [] : [["tasks", "Tasks", "tasks"]]), ["storage", "Storage", "storage"], ["flows", "Workflows", "flows"], ["rules", "Rules", "rules"], ["review", "Review", "review", n], ...(boss() ? [["team", r === "admin" ? "Firm" : "Team", "team"]] : [])];
}
function draw() {
  const a = document.activeElement, id = a && a.id, at = a && "selectionStart" in a && a.type !== "checkbox" ? [a.selectionStart, a.selectionEnd] : null;
  const open = new Set([...document.querySelectorAll("details[id][open]")].map(d => d.id)), shut = new Set([...document.querySelectorAll("details[id]:not([open])")].map(d => d.id));
  if (!VIEWS[view] || (view === "tasks" && me().role === "admin") || (view === "team" && !boss())) view = "ask";
  $("#places").innerHTML = places().map(([v, name, icon, n]) => `<button class="place" data-do="go" data-v="${v}" ${view === v || (v === "tasks" && view === "task") ? 'aria-current="page"' : ""}>${ic(icon)}<span>${name}</span>${n ? `<span class="count">${n}<span class="sr"> waiting</span></span>` : ""}</button>`).join("");
  $("#who").innerHTML = Object.entries(S.teams).map(([d, t]) => `<optgroup label="${esc(t)}">${Object.entries(S.people).filter(([, p]) => p.dept === d).map(([i, p]) => `<option value="${i}" ${i === who ? "selected" : ""}>${esc(p.name)}, ${p.role === "lead" ? "team lead" : p.role === "admin" ? "firm admin" : p.role}</option>`).join("")}</optgroup>`).join("");
  $("#app").classList.toggle("noask", view === "ask" || shutAsk);
  const say = flash ? `<div class="say ${flash[0]}" role="${flash[0] === "err" ? "alert" : "status"}">${ic(flash[0] === "err" ? "alert" : "check")}<span>${esc(flash[1])}</span><button class="text" data-do="hush">Close</button></div>` : "";
  $("#main").innerHTML = view === "ask" ? VIEWS.ask(say) : `<div class="page">${say}${VIEWS[view]()}</div>`;
  $("#ask").innerHTML = view === "ask" ? "" : askPanel();
  document.querySelectorAll("details[id]").forEach(d => { if (open.has(d.id)) d.open = true; else if (shut.has(d.id)) d.open = false; });
  if (id && id !== "main") { const e = document.getElementById(id); if (e && e !== a) { e.focus({preventScroll: true}); if (at && e.setSelectionRange) try { e.setSelectionRange(...at); } catch { /* not a text field */ } } }
  const h = new URLSearchParams({who, view}); if (view === "task") { h.set("task", k); h.set("stage", sel); } if (view === "storage" && rec) h.set("rec", rec);
  history.replaceState(null, "", "#" + h);
  memo.set("who", who);
  document.title = (view === "task" ? short(T().title) : places().find(p => p[0] === view)?.[1] || "Ask") + " – Legal desk";
  document.querySelectorAll(".thread").forEach(t => t.scrollTop = t.scrollHeight);
  ties();
}
/** The tape between things that belong together. Drawn from where they really are, so it follows every size. */
function ties() { document.querySelectorAll("[data-ties]").forEach(box => { const f = {store: tieStore, flow: tieFlow}[box.dataset.ties]; f && f(box); }); }
new ResizeObserver(() => S && ties()).observe(document.documentElement);

// ---------- pieces ----------
const track = t => `<span class="track" aria-hidden="true">${t.stages.map(s => `<i class="${t.status === "sent" || s.state === "done" ? "done" : s.state === "skipped" ? "skipped" : s.id === cur(t).id ? "now" : ""}"></i>`).join("")}</span>`;
function stands(t) {
  if (t.status === "sent") return "Sent and finished";
  const s = cur(t), open = t.requests.filter(r => r.decision === null).length, r = t.review;
  if (open) return pl(open, "change") + " to decide";
  if (r && r.status === "waiting") return `${lead()} is reading it`;
  if (r && r.status === "old") return "Changed after the review";
  if (r && r.status === "changes") return `${r.by} asked for changes`;
  if (s.type === "notes") return t.facts.length ? "Facts found" : "Client file not read yet";
  if (s.type === "ask") return t.needed.length ? pl(t.needed.length, "question") + " for the client" : "Nothing left to ask";
  if (s.type === "draft") return t.paras.length ? "Draft ready to check" : "Ready to draft";
  return "Next: " + low(s.name);
}
const diff = d => d.map(([op, t]) => op === "same" ? esc(t) + " " : op === "del" ? `<del>${esc(t)}</del> ` : `<ins>${esc(t)}</ins> `).join("");
const field = (id, label, hint = "", at = {}) => `<label class="${at.all ? "all" : ""}">${label}${hint ? ` <span class="soft">${hint}</span>` : ""}${at.rows ? `<textarea id="${id}" data-keep rows="${at.rows}" class="${at.cls || ""}" placeholder="${esc(at.ph || "")}">${val(id, at.v)}</textarea>` : `<input type="text" id="${id}" data-keep value="${val(id, at.v)}" placeholder="${esc(at.ph || "")}">`}</label>`;
const teamPick = id => me().role === "admin" ? `<label>Team<select id="${id}" data-keep>${W().teams.map(t => `<option value="${t.id}" ${txt[id] === t.id ? "selected" : ""}>${esc(t.title)}</option>`).join("")}</select></label>` : "";
const drop = (...ids) => ids.forEach(i => delete txt[i]);

// ---------- events: every button names what it does ----------
const DO = {
  go: e => go(e.dataset.v),
  hush: () => { flash = null; draw(); },
  record: e => { const r = R(e.dataset.id); if (W().tasks[e.dataset.id]) openTask(e.dataset.id); else if (r) { rec = r.id; go("storage", {rec: r.id}); showInside(); } },
  reset: async () => { if (confirm("Put the desk back to its start? Everything added in the demo is deleted.") && await post("reset", {}, "Resetting")) { k = rec = null; txt = {}; view = "ask"; flash = ["good", "The demo is back at its start."]; await load(); } }};
document.addEventListener("click", e => { const b = e.target.closest("[data-do]"); if (b && DO[b.dataset.do] && !b.disabled) { if (b.type !== "checkbox") e.preventDefault(); DO[b.dataset.do](b); } });
document.addEventListener("input", e => { if (e.target.hasAttribute("data-keep")) txt[e.target.id] = e.target.value; if (e.target.hasAttribute("data-live")) draw(); });
document.addEventListener("change", e => { const f = DO["on_" + (e.target.dataset.change || e.target.id)]; if (f) f(e.target); });
DO.on_who = e => { who = e.value; k = rec = null; txt = {}; flash = null; view = view === "task" ? "tasks" : view; load(); };
