// Storage: every record the person may open, what it is tied to, who can open it, and what the AI gets instead of the real words.
let storeBy = "kind", storeQ = "", asAI = false;
const ACCESS = {personal: "Only you and the lead", department: "The team", organisation: "The whole firm"};
const SHELVES = {
  kind: [["document", "Documents and notes", r => r.kind === "document" || r.kind === "note"], ["client", "Client folders", r => r.kind === "client"], ["skill", "Skills", r => r.kind === "skill" || r.kind === "override"], ["policy", "Policies", r => r.kind === "policy"]],
  access: [["a1", "Only a few people", r => r.access === "personal"], ["a2", "The team", r => r.access === "department"], ["a3", "The whole firm", r => r.access === "organisation"]]};
/** The records tied to this one, in both directions. */
const tied = id => S.storage.records.filter(r => r.id === id || r.links.includes(id) || R(id).links.includes(r.id)).map(r => r.id);
/** Labels such as [CLIENT] shown as blacked-out words. */
const black = s => esc(s).replace(/\[([A-Z][A-Z0-9 ]*)\]/g, '<span class="black">$1</span>');
const size = n => n > 1048576 ? (n / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";

const recBox = (r, on) => `<button class="rec k-${r.kind} ${on && on.has(r.id) ? "on" : ""}" id="rec-${r.id}" data-do="pick" data-id="${r.id}" aria-pressed="${rec === r.id}" style="--pile:${Math.min(16, 2 + Math.round(r.size / 110))}px"><b>${asAI ? black(r.masked_title) : esc(r.title)}</b><small>${r.hidden ? ic("lock", "s") : ""}${r.kind === "client" ? (r.mine ? (r.done ? "Finished" : "Yours") : esc(r.owner)) : r.kind === "override" ? "Your own version" : `Version ${r.v}`}${r.kind === "note" ? ", note" : ""}</small></button>`;
const shelf = (id, name, rs, on) => `<section class="shelf ${SHELVES.kind.some(s => s[0] === id) ? "k-" + id : ""}" id="shelf-${id}"><h2>${KIND[id] ? ic(KIND[id][1], "s") : ic("lock", "s")}${name} <span>${rs.length}</span></h2>${rs.map(r => recBox(r, on)).join("")}</section>`;
/** The open work of this person and what it rests on, for the opening page. */
function hangs() {
  const cs = S.storage.records.filter(r => r.kind === "client" && !r.done), top = (cs.length ? cs : S.storage.records.filter(r => r.kind === "skill")).slice(0, 6), next = [...new Set(top.flatMap(r => r.links))].map(R).filter(Boolean);
  const sk = cs.length ? next.filter(r => r.kind === "skill") : top, po = [...new Set([...next, ...sk.flatMap(r => r.links).map(R)])].filter(r => r && r.kind === "policy");
  const cols = [...(cs.length ? [["client", "Open client folders", top]] : []), ["skill", "Skills they follow", sk], ["policy", "Policies that count", po]];
  return `<section class="hangs"><h2>${cs.length ? "What your open work rests on" : "Which skill follows which policy"}</h2><div class="shelves" data-ties="store" style="--n:${cols.length}"><svg class="ribbons" aria-hidden="true"></svg>${cols.map(([i, n, rs]) => shelf(i, cs.length ? n : n.split(" ")[0], rs, null)).join("")}</div></section>`;
}

VIEWS.storage = () => {
  const q = storeQ.trim().toLowerCase(), all = S.storage.records, hit = all.filter(r => !q || [r.title, r.about, ...r.parts.flatMap(p => p.lines)].join(" ").toLowerCase().includes(q));
  const shelves = SHELVES[storeBy].map(([id, name, f]) => [id, name, hit.filter(f)]).filter(s => s[2].length), on = rec && hit.some(r => r.id === rec) ? new Set(tied(rec)) : null;
  return `<div class="head"><div><h1>Storage</h1><p>${pl(all.length, "record")} you may open. The tape shows what belongs together; a thicker pile holds more. Choose a record to look inside.</p></div></div>
  <div class="bar"><label class="sr" for="store-q">Search in storage</label><input type="search" id="store-q" data-live value="${esc(storeQ)}" placeholder="Search in all records">
   <div class="seg" role="group" aria-label="Sort the records"><button data-do="storeby" data-by="kind" aria-pressed="${storeBy === "kind"}">By kind</button><button data-do="storeby" data-by="access" aria-pressed="${storeBy === "access"}">By who can open it</button></div>
   <div class="seg push" role="group" aria-label="Whose view"><button data-do="asai" data-on="" aria-pressed="${!asAI}">What you see</button><button data-do="asai" data-on="1" aria-pressed="${asAI}">What the AI sees</button></div></div>
  <div class="vault"><div class="shelves ${on ? "picked" : ""}" data-ties="store" style="--n:${shelves.length || 1}"><svg class="ribbons ${on ? "picked" : ""}" aria-hidden="true"></svg>${shelves.map(x => shelf(...x, on)).join("") || `<div class="empty">No record contains “${esc(storeQ)}”.</div>`}</div>
  ${rec && R(rec) ? `<section class="panel inside" id="inside" aria-label="Inside the record">${inside(R(rec))}</section>` : ""}</div>
  <div class="where"><p><b>Where it is kept</b>${S.storage.file ? `One file on this computer: ${esc(S.storage.file)}${S.storage.bytes ? ", " + size(S.storage.bytes) : ", written with the first change"}.` : "In memory, for this run only."}</p><p><b>What you do not see</b>${S.storage.closed ? `${pl(S.storage.closed, "more record belongs", "more records belong")} to other people or teams.` : "Nothing. You may open every record."}</p><p><b>What leaves the computer</b>Only the text the AI needs, with the private names replaced, and only when you press a button or ask a question.</p></div>`;
};
function inside(r) {
  const lines = p => (asAI ? p.masked : p.lines), full = r.parts.filter(p => p.lines.length), empty = r.parts.filter(p => !p.lines.length), near = tied(r.id).filter(i => i !== r.id);
  const canEdit = ["skill", "policy", "override"].includes(r.kind);
  return `<div class="stack" style="gap:16px"><div>${kindOf(r.kind)}<h2 style="margin-top:4px">${asAI ? black(r.masked_title) : esc(r.title)}</h2><p class="small soft">${esc(r.about || ACCESS[r.access])}</p></div>
  <div class="row">${W().tasks[r.id] ? `<button class="btn sm go" data-do="open" data-k="${r.id}">Open the task</button>` : ""}${canEdit ? `<button class="btn sm" data-do="torule" data-id="${r.id}">${boss() ? "Change it" : "See it under Rules"}</button>` : ""}</div>
  <div><h3 style="margin-bottom:7px">Who can open it</h3><div class="faces">${r.open_to.map(n => `<span class="face"><i>${esc(n[0])}</i>${esc(n)}</span>`).join("")}</div></div>
  ${asAI && r.hidden ? `<p class="small soft">${pl(r.hidden, "private name is", "private names are")} hidden. The AI gets only the label in the black bar.</p>` : ""}
  <div>${full.map((p, i) => `<details class="hold" id="hold-${r.id}-${i}" ${i === 0 ? "open" : ""}><summary>${esc(p.name)} <span>${pl(p.lines.length, p.name === "Text" || p.name.includes("otes") ? "line" : "entry", p.name === "Text" || p.name.includes("otes") ? "lines" : "entries")}</span></summary><ul>${lines(p).map(x => `<li>${asAI ? black(x) : esc(x)}</li>`).join("")}</ul></details>`).join("")}${empty.length ? `<p class="small soft hold">Still empty: ${empty.map(p => esc(low(p.name))).join(", ")}.</p>` : ""}</div>
  ${near.length ? `<div><h3 style="margin-bottom:9px">Tied to</h3><ul class="tied">${near.map(i => `<li><button class="slip" data-do="pick" data-id="${i}">${kindOf(R(i).kind)}<b>${asAI ? black(R(i).masked_title) : esc(R(i).title)}</b></button></li>`).join("")}</ul></div>` : ""}</div>`;
}
function tieStore(box) {
  const svg = box.querySelector(".ribbons"), o = box.getBoundingClientRect(), at = id => document.getElementById("rec-" + id)?.getBoundingClientRect();
  if (getComputedStyle(svg).display === "none") return;
  let out = "";
  for (const r of S.storage.records) for (const l of r.links) {
    let a = at(r.id), b = at(l); if (!a || !b) continue;
    if (a.left > b.left) [a, b] = [b, a];
    const y1 = a.top + a.height / 2 - o.top, y2 = b.top + b.height / 2 - o.top, same = Math.abs(a.left - b.left) < 5, x1 = (same ? a.left : a.right) - o.left, x2 = b.left - o.left, m = same ? -16 : Math.max(18, (x2 - x1) / 2);
    out += `<path class="${rec && (r.id === rec || l === rec) ? "on" : ""}" d="M${x1} ${y1}C${x1 + m} ${y1} ${x2 + (same ? m : -m)} ${y2} ${x2} ${y2}"/>`;
  }
  svg.innerHTML = out;
}
/** On a narrow page the open record is below the shelves. */
function showInside() { const e = $("#inside"); if (e && e.getBoundingClientRect().top > $("#main").getBoundingClientRect().bottom - 140) e.scrollIntoView({block: "start", behavior: "smooth"}); }
Object.assign(DO, {
  pick: e => { if (view !== "storage") { go("storage", {rec: e.dataset.id}); return showInside(); } rec = rec === e.dataset.id && e.classList.contains("rec") ? null : e.dataset.id; draw(); if (rec) showInside(); },
  storeby: e => { storeBy = e.dataset.by; draw(); }, asai: e => { asAI = !!e.dataset.on; draw(); },
  torule: e => { const r = R(e.dataset.id), id = r.kind === "override" ? r.links[0] : r.id; go("rules"); DO.change({dataset: {id}}); }});
document.addEventListener("input", e => { if (e.target.id === "store-q") { storeQ = e.target.value; draw(); } });
