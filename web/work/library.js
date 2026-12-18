// What the firm knows: the library, one item, where something is missing, and the kinds of work as a map.
import { html, icon, many, tabs } from "./ui.js";

export const lib = { q: "", kind: "", team: "", look: false, by: "steps", at: {} };
export const NAMES = { policy: "Must follow", skill: "How we do it", clause: "Ready wording", precedent: "Past examples" };
export const ONE = { policy: "a rule", skill: "a way of working", clause: "ready wording", precedent: "a past example" };
const WORD = { ok: "in date", look: "needs a look", gap: "missing", unused: "not used here" };

const head = (L, me, now) => {
  const open = L.hints.filter(h => h.state === "open").length, gone = L.items.filter(x => x.retired).length;
  const a = (k, t, n) => html`<a href="#library${k ? "/" + k : ""}" ${now === k ? html`aria-current="page"` : ""}>${t}${n ? html` <span class="soft">${n}</span>` : ""}</a>`;
  return html`<div class="row between head"><div><h1>Library</h1><p class="soft">${me.admin ? "Every rule and every way of working in the firm. You can add, change and retire all of them." : me.manages.length ? "What your team follows and knows. You look after it." : "What your team follows and knows. You can suggest changes."}</p></div>
  ${L.form.teams.length ? html`<a class="btn pri" href="#library/new">${me.manages.length ? "Add to the library" : "Suggest something new"}</a>` : ""}</div>
  <nav class="views" aria-label="Library views">${a("", "Everything")}${a("missing", "What is missing")}${a("suggestions", "Suggestions", open)}${gone && me.manages.length ? a("retired", "Retired", gone) : ""}</nav>`;
};

// ---------- everything ----------
const row = (x, teams) => html`<a class="lib-row k-${x.kind}" href="#library/${x.id}"><span><b>${x.title}</b><span class="quote">${x.words}</span>
   ${x.look ? html`<span class="small wait">${icon("look")} ${x.look}</span>` : ""}</span>
  <span class="small soft">${x.mine ? html`${icon("mine")} Only for you<br>` : teams ? html`${x.team}<br>` : ""}${x.part ? html`${x.part}<br>` : ""}${x.checked ? html`${icon("done")} The app checks it` : ""}</span></a>`;
const pick = (k, t, n, cls) => html`<div class="tab1 ${cls}"><button data-do="kind" data-k="${k}" aria-pressed="${String(lib.kind === k)}">${k ? icon(k) : ""}<span>${t}</span><span class="of">${n}</span></button></div>`;

export function library(L, me, view = "") {
  if (view === "missing") return missing(L, me);
  if (view === "suggestions") return suggestions(L, me);
  const q = lib.q.toLowerCase(), teams = [...new Set(L.items.map(x => x.team))].sort(), gone = view === "retired";
  const pool = L.items.filter(x => x.retired === gone && (!lib.team || x.team === lib.team) && (!lib.look || x.look) && (!q || (x.title + " " + x.words + " " + x.part).toLowerCase().includes(q)));
  const items = pool.filter(x => !lib.kind || x.kind === lib.kind), n = k => pool.filter(x => x.kind === k).length;
  return html`${head(L, me, view)}<div class="folder"><section class="paper plain"><div class="row" role="search"><label class="sr" for="lq">Search</label><input id="lq" data-q value="${lib.q}" type="search" placeholder="Search names and texts" style="flex:1;min-width:180px;max-width:380px">
     ${teams.length > 1 ? html`<label class="sr" for="lt">Team</label><select id="lt" data-libteam><option value="">All teams</option>${teams.map(t => html`<option ${lib.team === t ? html`selected` : ""}>${t}</option>`)}</select>` : ""}
     <label class="plain small"><input type="checkbox" data-look ${lib.look ? html`checked` : ""}>Only what needs a look</label></div>
    <div style="margin-top:24px">${items.length ? Object.keys(NAMES).map(k => { const g = items.filter(x => x.kind === k); return g.length ? html`<section class="lib-group k-${k}"><h2><span class="kc">${icon(k)}</span> ${NAMES[k]}</h2>${g.map(x => row(x, teams.length > 1))}</section>` : ""; }) : html`<p>Nothing fits. ${lib.q || lib.team || lib.look || lib.kind ? html`<button class="link" data-do="libclear">Show everything</button>` : ""}</p>`}</div>
    ${L.others.length && !gone ? html`<p class="small soft" style="margin-top:28px">Other teams keep their own items, which you may not read: ${L.others.map(o => `${o.team} ${o.n}`).join(", ")}.</p>` : ""}</section>
   <aside class="index flat" aria-label="Kinds of knowledge">${pick("", "Everything", pool.length, "all")}${Object.entries(NAMES).map(([k, t]) => pick(k, t, n(k), `k-${k}`))}</aside></div>`;
}

// ---------- what is missing ----------
const cell = x => html`<td><span class="cell ${{ ok: "good", look: "wait", gap: "gap", unused: "soft" }[x.state]}">${icon(x.state)}${x.state === "unused" ? "" : x.state === "gap" ? "missing" : x.n}<span class="sr"> ${WORD[x.state]}</span></span></td>`;
const cover = c => html`<section><h2>${c.title}</h2><div class="scroll"><table class="cov"><thead><tr><th>${lib.by === "steps" ? "Step" : "Part of the document"}</th>${(lib.by === "steps" ? c.columns : c.columns.slice(0, 3)).map(x => html`<th>${x}</th>`)}</tr></thead>
  <tbody>${c[lib.by].map(r => html`<tr><td>${r.name}${r.doc ? html`<br><span class="small soft">${r.doc}${r.risk ? ", read with care" : ""}</span>` : ""}${r.tries?.length ? html`<details class="small soft"><summary>${many(r.tries.length, "past case")} tried</summary>${r.tries.map(t => html`<p>${icon(t.ok ? "done" : "look")} ${t.title}${t.why ? ": " + t.why : ""}</p>`)}</details>` : ""}</td>${r.cells.map(cell)}</tr>`)}</tbody></table></div>
  ${lib.by === "steps" && c.quiet ? html`<p class="small soft" style="margin-top:8px">${many(c.quiet, "other step")} use nothing from the library.</p>` : ""}</section>`;
const missing = (L, me) => html`${head(L, me, "missing")}<div class="folder wide"><section class="paper plain stack-l"><div class="row between"><p class="wide-text">What each step may use, and how much of it is written down.</p><div class="seg" role="group" aria-label="Rows"><button data-do="libby" data-k="steps" aria-pressed="${String(lib.by === "steps")}">By step</button><button data-do="libby" data-k="parts" aria-pressed="${String(lib.by === "parts")}">By part of the document</button></div></div>
  ${L.coverage.map(cover)}${L.coverage.length ? "" : html`<p class="soft">Your team has no kind of work here.</p>`}
  <div class="key"><span class="good">${icon("ok")} in date</span><span class="wait">${icon("look")} something needs a look</span><span class="gap">${icon("gap")} missing: the step may use it, but nobody has written any</span><span>${icon("unused")} not used here</span></div></section></div>`;

// ---------- suggestions ----------
const STATE = { open: "waiting", published: "published", refused: "refused" };
const hint = h => html`<li class="lib-row k-${h.kind}"><span>${h.decide ? html`<a href="#library/hint/${h.id}"><b>${h.title}</b></a>` : html`<b>${h.title}</b>`}<span class="quote">${h.item.text}</span><span class="small">Why: ${h.why}</span>${h.answer ? html`<br><span class="small bad">Refused by ${h.who}: ${h.answer}</span>` : ""}</span>
  <span class="small soft">${h.new ? "New" : "Change"}, ${h.team}<br>${h.mine ? "from you" : "from " + h.by}, ${h.at}${h.decide ? "" : html`<br><b>${STATE[h.state]}</b>${h.state === "published" ? " by " + h.who : ""}`}</span></li>`;
const suggestions = (L, me) => {
  const boss = me.manages.length, wait = L.hints.filter(h => h.decide), rest = L.hints.filter(h => !h.decide);
  return html`${head(L, me, "suggestions")}<div class="folder wide"><section class="paper plain stack-l">${boss ? html`<div><h2>For you to decide</h2>${wait.length ? html`<ul>${wait.map(hint)}</ul>` : html`<p class="soft">No suggestion is waiting.</p>`}</div>` : ""}
   ${rest.length || !boss ? html`<div><h2>${boss ? "Decided" : "Your suggestions"}</h2>${rest.length ? html`<ul>${rest.map(hint)}</ul>` : html`<p class="soft">You have not suggested anything yet. Open an item and choose “Suggest a change”.</p>`}</div>` : ""}</section></div>`;
};

// ---------- one item ----------
const CHECK = { least: (c, t) => `${t} is at least ${c.n.toLocaleString("en")}`, most: (c, t) => `${t} is at most ${c.n.toLocaleString("en")}`, never: c => `this part never says: ${c.words.join(", ")}`, must: c => `this part says: ${c.words.join(" or ")}`, fixed: c => c.say };
const DID = { added: "added it", changed: "changed it", retired: "retired it", "put back": "put it back", "read again": "read it again: still right" };
export const item = (x, me, F) => html`<p class="small"><a href="#library">Library</a></p><div class="folder wide k-${x.kind}" style="margin-top:8px"><article class="paper plain stack-l" style="border-top:8px solid var(--kb)">
  <div class="row between" style="align-items:start"><div><p class="kc">${icon(x.kind)} ${NAMES[x.kind]}</p><h1>${x.title}</h1></div><div class="row">${x.may ? html`${x.retired ? "" : html`<a class="btn pri" href="#library/${x.id}/edit">Change it</a>`}<a class="btn" href="#library/${x.id}/${x.retired ? "back" : "retire"}">${x.retired ? "Put it back" : "Retire it"}</a>` : html`<a class="btn" href="#library/${x.id}/edit">Suggest a change</a>`}</div></div>
  ${x.retired ? html`<p class="note w">Retired. No step uses it any more. Documents that used it still show it.</p>` : ""}
  <p class="big">${x.words}</p>
  ${x.look && !x.retired ? html`<div class="note w row between"><span>${icon("look")} ${x.look}</span>${x.may ? html`<button class="btn sm" data-do="fresh" data-id="${x.id}">I read it again, it is still right</button>` : ""}</div>` : ""}
  ${x.mine ? html`<p class="note">${icon("mine")} Only for you. Nobody else sees the text, not even the admin.</p>` : ""}
  <dl class="facts"><dt>Counts for</dt><dd>${x.mine ? "you" : x.team_id === "firm" ? "every team" : `the ${x.team} team`}</dd><dt>Looked after by</dt><dd>${x.owner}</dd>
   <dt>Used in</dt><dd>${x.places.length ? x.places.map(p => html`<div>${p.work}: ${p.steps.join(", ")}</div>`) : "no step uses it yet"}</dd>${x.part ? html`<dt>Part of the document</dt><dd>${x.part}</dd>` : ""}${x.only ? html`<dt>Only when</dt><dd>${x.only}</dd>` : ""}
   ${x.kind === "policy" ? html`<dt>The app checks</dt><dd>${x.check ? CHECK[x.check.type](x.check, F.numbers.find(f => f.key === x.check.fact)?.label) : html`<span class="wait">nothing. A person must look.</span>`}</dd>` : ""}${x.from.length ? html`<dt>Came from</dt><dd>corrections and suggestions by ${x.from.join(", ")}</dd>` : ""}
   ${x.follows.length ? html`<dt>Follows</dt><dd>${x.follows.map(f => html`<div><a href="#library/${f.id}">${f.title}</a></div>`)}</dd>` : ""}
   ${x.followed.length ? html`<dt>Followed by</dt><dd>${x.followed.map(f => html`<div><a href="#library/${f.id}">${f.title}</a>${f.look ? html` <span class="wait">(older than this)</span>` : ""}</div>`)}</dd>` : ""}
   <dt>In documents of</dt><dd>${x.cases.map((c, i) => html`${i ? ", " : ""}<a href="#case/${c.id}">${c.title}</a>`)}${x.others ? html`${x.cases.length ? " and " : ""}${many(x.others, "case")} you may not open` : x.cases.length ? "" : "no case yet"}</dd><dt>Look again by</dt><dd>${x.review}</dd></dl>
  ${x.log.length || x.history.length ? html`<section><h2>This is version ${x.v}</h2>${x.log.map(g => html`<p class="small" style="margin-top:6px">${g.at}: ${g.by} ${DID[g.what]}${g.why ? html`. “${g.why}”` : ""}</p>`)}
    ${x.history.map(h => html`<div style="margin-top:16px"><h3>Version ${h.v}${h.title !== x.title ? ": " + h.title : ""}</h3><p class="quote">${h.words}</p>${x.may && !x.retired ? html`<a class="small" href="#library/${x.id}/edit/${h.v}">Go back to this text</a>` : ""}</div>`)}</section>` : ""}</article></div>`;

// ---------- the kinds of work: the same folder, with the knowledge of one step in its index ----------
const BY = { person: "done by a person", "person + AI": "a person works, the AI helps", "AI draft": "the AI writes a draft, a person checks it", app: "worked out by the app" };
const to = n => n.button || n.say ? html`<b>${n.button || "If " + n.say}</b>${n.button && n.say ? `, if ${n.say}` : ""}: ${n.to}` : n.to;
export function kinds(K) {
  const k = K.kinds.find(x => x.id === lib.at.kind) || K.kinds[0], bad = K.bad.map(b => html`<div class="note no" style="margin-bottom:16px"><b>${b.file} is not used:</b><ul>${b.problems.map(p => html`<li>${p}</li>`)}</ul>The last good version stays in use.</div>`);
  if (!k) return html`<h1>Kinds of work</h1>${bad}<p>Your team has no kind of work here.</p>`;
  const i = Math.min(lib.at.step ?? Math.max(0, k.steps.findIndex(s => s.does === "draft")), k.steps.length - 1), s = k.steps[i];
  return html`<div class="head"><h1>Kinds of work</h1><p class="soft">Choose a step to see what it needs, who decides, and which rules and wording it uses.</p></div>${bad}
  <nav class="views" aria-label="Kinds of work">${K.kinds.map(x => html`<a href="#kinds" data-do="kindat" data-k="${x.id}" ${x === k ? html`aria-current="true"` : ""}>${x.title}</a>`)}</nav>
  <div class="folder">${tabs(k.steps.map((x, j) => ({ name: x.name, state: j === i ? "now" : "done", icon: x.by.length ? "stamp" : x.knows.length ? "book" : "", i: j })), `Step ${i + 1} of ${k.steps.length}: ${s.name}`)}
   <section class="paper stack-l"><div><h2>${s.name}</h2><p class="soft">Step ${i + 1} of ${k.steps.length}: ${BY[s.mode]}</p></div>
    <dl class="facts">${s.by.length ? html`<dt>Who decides</dt><dd>${s.by.map((b, j) => html`<div>${j ? "Otherwise: " : ""}${b.role}${b.say && !(j && s.by.length === j + 1) ? `, if ${b.say}` : ""}</div>`)}${s.not ? html`<div class="small soft">${s.not}</div>` : ""}</dd>` : ""}
     ${s.needs.length ? html`<dt>Must be known</dt><dd>${s.needs.join(", ")}</dd>` : ""}${s.checks.length ? html`<dt>The app checks</dt><dd>${s.checks.map(c => html`<div>${c}</div>`)}</dd>` : ""}${s.clock ? html`<dt>Time limit</dt><dd>${s.clock}</dd>` : ""}
     <dt>What comes next</dt><dd>${s.next.map(n => html`<div>${to(n)}</div>`)}</dd></dl>
    <p class="small soft">${k.title}: version ${k.v}, starts ${k.starts}, ${many(k.open, "open case")}.${k.exits.length ? ` At any time: ${k.exits.join(", ")}.` : ""} The steps themselves are set in a workflow file, not on this page.</p></section>
   <aside class="index" aria-label="What this step may use">${s.knows.length ? s.knows.map(d => html`<details class="k-${d.kind} ${d.items.length ? "" : "none"}" open><summary>${icon(d.kind)}<span>${d.title}</span><span class="of">${d.items.length || "missing"}</span></summary><div class="in">
      ${d.items.map(x => html`<a class="mini k-${d.kind}" href="#library/${x.id}"><b>${x.title}</b>${x.firm ? html`<span>for the whole firm</span>` : ""}${x.checked ? html`<span>${icon("done")} the app checks it</span>` : ""}${x.look ? html`<span class="wait">${icon("look")} ${x.look}</span>` : ""}</a>`)}
      ${d.place ? html`<p style="margin-top:10px"><a class="btn sm" href="#library/new/${encodeURIComponent(d.place)}">${k.may ? "Add" : "Suggest"} ${ONE[d.kind]}</a></p>` : ""}</div></details>`) : html`<div class="foot"><p>This step uses nothing from the library.</p></div>`}</aside></div>`;
}
