// The document: parts with sources, direct editing, marked changes, checks, and the chat line. And the panel that shows what it uses.
import { html, icon, tag, marked, many, FOUND } from "./ui.js";

export const ui = { clean: false, edit: null, open: {} }; // what is only on this screen

const change = (c, b, read) => { const x = b.change; return html`<div class="change"><p class="small k-asked"><span class="kc">${icon("asked")}</span> <b>Asked by ${x.by}:</b> ${x.asks}</p><p class="text">${marked(x.diff)}</p>
  ${x.also.length ? html`<p class="small wait">${icon("look")} This also changes: ${x.also.join(", ")}</p>` : ""}${x.lost.length ? html`<p class="small wait">${icon("look")} The new text leaves out: ${x.lost.join(", ")}</p>` : ""}
  ${x.breaks.length ? html`<p class="small bad">${icon("expired")} <b>Breaks a rule:</b> ${x.breaks.join(" ")}</p>` : ""}
  ${read ? "" : html`<div class="row">${x.breaks.length ? "" : html`<button class="btn sm pri" data-do="accept" data-item="${x.id}">Accept</button>`}<button class="btn sm" data-do="refuse" data-item="${x.id}">Refuse</button></div>`}</div>`; };

const flags = b => b.table || !b.text ? "" : html`<div class="flags" aria-label="Where this part comes from">${b.sources.length ? html`${b.origin && b.origin.asks !== "Edited by hand" ? html`<span class="flag k-asked" style="cursor:default">${icon("asked")}<span>Asked by ${b.origin.by}</span></span>` : ""}${b.sources.map(tag)}` : html`<p class="small wait">${icon("look")} Nothing in the library or the file supports this. Please check it.</p>`}</div>`;
const part = (c, b, n, read) => html`<section class="part" data-block="${b.id}" aria-labelledby="b-${b.id}"><div class="body ${b.table ? "all" : ""}"><h3 id="b-${b.id}">${n} ${b.title}${b.risk ? html` <span class="soft">read this part with care</span>` : ""}${read || b.table || b.change ? "" : html`<button class="btn sm edit" data-do="edit" data-block="${b.id}" aria-label="Edit ${b.title}">Edit</button>`}</h3>
  ${b.table ? html`<div class="scroll"><table><thead><tr>${b.columns.map((h, i) => html`<th class="${i ? "num" : ""}">${h}</th>`)}</tr></thead><tbody>${b.table.map(r => html`<tr>${r.map((v, i) => html`<td class="${i ? "num" : ""}">${v}</td>`)}</tr>`)}</tbody></table></div><p class="small soft">Worked out by the app. The AI cannot write here.</p>`
    : ui.edit === b.id && !read ? html`<form data-form="edit" data-block="${b.id}" class="stack"><label class="sr" for="edit">Text of ${b.title}</label><textarea id="edit" name="text" class="text" rows="4">${b.text}</textarea><div class="row"><button class="btn pri sm">Save</button><button type="button" class="btn sm" data-do="noedit">Cancel</button></div></form>`
      : b.change && !ui.clean ? change(c, b, read) : html`<p class="text">${b.text || html`<span class="soft">Nothing written yet.</span>`}</p>`}
  ${b.origin?.asks === "Edited by hand" ? html`<p class="small soft" style="margin-top:4px">Edited by ${b.origin.by}. Kept for this case only.</p>` : ""}</div>${flags(b)}</section>`;

export const checks = (d, full) => { const bad = d.checks.filter(k => !k.ok); return html`<section class="panel"><div class="row" style="align-items:start;gap:32px"><div class="grow" style="min-width:240px"><h3>Checked by the app</h3><ul>${d.checks.map(k => html`<li class="small ${k.ok ? "" : k.level === "block" ? "bad" : "wait"}">${icon(k.ok ? "done" : "look")} ${k.ok ? k.message : k.why}</li>`)}</ul></div>
  ${full && d.review.length ? html`<div class="grow" style="min-width:240px"><h3>Not checked by anyone yet</h3><ul>${d.review.map(r => html`<li class="small">${icon("later")} ${r}</li>`)}</ul></div>` : ""}</div></section>`; };

// the one mark that says: exactly this text was approved
const stamp = c => { const s = c.doc.saved && ["deliver", "file"].includes(c.step.does) && !c.step.refused.length && c.steps.filter(x => x.approval && x.state === "done" && x.note).at(-1); return s ? html`<p class="stamp">Approved<span>version ${c.doc.version}, ${s.note.split(": ").at(-1)}</span></p>` : ""; };

export function paper(c, read = !["draft", "revise", "deliver"].includes(c.step.does) || !c.step.own) {
  const d = c.doc, open = d.blocks.filter(b => b.change).length;
  return html`<article class="doc"><div class="row between"><div><h2>${d.title}</h2><p class="small soft">Version ${d.version}${d.saved ? "" : ", draft. A person must check it"}. For: ${d.reader}</p></div>${stamp(c)}
   <div class="row">${open ? html`<div class="seg" role="group" aria-label="How to show changes"><button data-do="marks" aria-pressed="${String(!ui.clean)}">Show changes</button><button data-do="clean" aria-pressed="${String(ui.clean)}">Clean</button></div>` : ""}</div></div>
   ${open ? html`<p class="k-asked" style="margin-top:8px"><b>${many(open, "change")} to decide.</b> Nothing changes until you accept.</p>` : ""}
   ${d.blocks.map((b, i) => part(c, b, i + 1, read))}</article>
   ${read ? "" : checks(d)}
   ${d.decided.length || d.history.length ? html`<details class="panel"><summary><b>Earlier changes and versions</b></summary><ul class="stack" style="margin-top:8px">${d.decided.map(x => html`<li class="small row between"><span>${x.by}: ${x.asks} ${x.part ? html`<span class="soft">(${x.part})</span>` : ""} <b>${{ yes: "accepted", no: "refused", question: "became a question" }[x.decision]}</b></span>${x.undo && !read ? html`<button class="btn sm" data-do="undo" data-item="${x.id}">Undo</button>` : ""}</li>`)}</ul>
     ${d.history.map(v => html`<details class="small" style="margin-top:8px"><summary>Version ${v.n}, compared with now: ${v.changes.length ? many(v.changes.length, "part") + " different" : "the same"}</summary>${v.changes.map(x => html`<h3>${x.title}</h3><p class="quote">${marked(x.diff)}</p>`)}</details>`)}</details>` : ""}
   ${read || c.step.does === "deliver" ? "" : html`<div class="chat"><form data-form="ask" data-by="owner"><label class="sr" for="ask">Ask for a change to this document</label><input id="ask" name="text" maxlength="5000" autocomplete="off" placeholder="Ask for a change, for example: make the second part shorter"><button class="btn">Suggest it</button></form><p class="small soft">The change will be marked in the document. Nothing changes until you accept it.</p></div>`}`;
}

// ---------- what it uses ----------
const mini = (d, x) => html`<button type="button" class="mini k-${d.kind} ${x.used ? "" : "unused"} ${x.used && x.by === "ai" ? "ai" : ""}" data-src="${d.kind}:${x.id}" data-item-link="${x.owner ? x.id : ""}"><b>${x.title}</b><span>${x.used ? x.where.length ? "in " + x.where.join(", ") : "used" : "given, not used"}${x.used && x.by === "ai" ? " (only the AI says so)" : ""}</span>${x.mine ? html`<span>${icon("mine")} Just for me</span>` : ""}${x.follows?.length ? html`<span>follows: ${x.follows.join(", ")}</span>` : ""}${x.look ? html`<span class="wait">${icon("look")} ${x.look}</span>` : ""}</button>`;

export function uses(c) {
  const idle = c.used.filter(d => !d.given), away = c.used.reduce((n, d) => n + d.away, 0), open = d => ui.open[d.kind] ?? ["policy", "skill"].includes(d.kind);
  return html`<h2 class="sr">${c.doc ? "Used for this document" : "Used for this step"}</h2>
   ${c.used.filter(d => d.given).map(d => html`<details class="k-${d.kind}" data-drawer="${d.kind}" ${open(d) ? html`open` : ""}><summary>${icon(d.kind)}<span>${d.title}</span><span class="of" aria-label="${d.used} of ${d.given} used">${d.used} of ${d.given}</span></summary><div class="in">${d.cards.map(x => ["fact", "figure"].includes(d.kind) ? html`<button type="button" class="mini k-${d.kind} ${x.used ? "" : "unused"}" data-src="${d.kind}:${x.id}"><b>${x.title}</b><span>${x.words}</span></button>` : mini(d, x))}</div></details>`)}
   <div class="foot"><p><span class="swatch"></span>${FOUND.app}</p><p><span class="swatch ai"></span>${FOUND.ai}</p>${idle.length ? html`<p>Not used here: ${idle.map(d => d.title.toLowerCase()).join(", ")}.</p>` : ""}${away ? html`<p>${many(away, "more item")} of your team ${away === 1 ? "was" : "were"} not given to this step.</p>` : ""}</div>`;
}

// ---------- the card that opens on a tag ----------
export const card = (s, inDoc) => html`<p class="kc small"><b>${icon(s.kind)} ${{ policy: "Must follow", skill: "How we do it", clause: "Ready wording", precedent: "Past example", figure: "Live figure", fact: "This case's file" }[s.kind]}</b>${s.v ? html` <span class="soft">version ${s.v}</span>` : ""}</p>
  <p><b>${s.title}</b></p><p class="quote">${s.words}</p>${s.owner ? html`<p class="small soft">Looked after by ${s.owner}${s.mine ? ". Just for you" : ""}</p>` : ""}${s.look || s.newer ? html`<p class="small wait">${icon("look")} ${s.newer ? "There is a newer version of this." : s.look}</p>` : ""}${inDoc ? html`<p class="small" style="margin-top:6px">${FOUND[s.by]}</p>` : ""}
  ${s.owner ? html`<p class="small"><a href="#library/${s.id}">Open in the Library</a></p>` : ""}`;
