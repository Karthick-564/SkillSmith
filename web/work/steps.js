// The step list, and one view for each of the ten kinds of step. Nothing here knows a workflow: names, questions and buttons come from the server.
import { html, icon, field, many, marked, tabs } from "./ui.js";
import { paper, checks } from "./doc.js";

const STATE = { done: "done", now: "you are here", later: "later", maybe: "only sometimes", skipped: "left out", expired: "approval no longer valid" };
const MARK = { done: "done", expired: "expired", maybe: "maybe" };
export const rail = c => tabs(c.steps.map(s => ({ name: s.name, state: s.state, note: s.note, say: STATE[s.state], icon: MARK[s.state] || (s.approval ? "stamp" : ""), href: ["done", "now", "expired"].includes(s.state) ? `#case/${c.id}${s.state === "now" ? "" : "/" + s.id}` : "" })),
  c.open ? `Step ${c.steps.findIndex(s => s.state === "now") + 1} of ${c.steps.length}: ${c.step.name}` : "All steps");
// what lies under the folder: ways out, and where the case goes back to
export const under = c => !c.open ? "" : html`<div class="under">${c.exits.map(x => html`<button class="btn sm" data-do="leave" data-name="${x.name}" data-why="${x.why ? 1 : ""}">${x.name}</button>`)}${c.returns ? html`<span class="small soft">When somebody asks for changes, the case goes back to “${c.returns}”.</span>` : ""}</div>`;

// ---------- parts that several steps share ----------
const must = c => c.needed.some(q => q.must);
export const needed = (c, title = "Needed from you") => !c.needed.length || !c.step.own ? "" : html`<section class="panel" aria-labelledby="need-h"><h2 id="need-h">${title} <span class="count">${c.needed.length}</span></h2>
  ${c.needed.map(q => html`<form class="q" data-form="fact" data-key="${q.key}"><label for="q-${q.key}">${q.ask}</label>
    <p class="small soft">${q.why} ${q.who ? `Ask: ${q.who}.` : ""} ${!q.must && ["draft", "revise"].includes(c.step.does) ? "You can go on without it. The document then says: to be confirmed." : ""} ${q.step && q.step !== c.step.name ? `For the step: ${q.step}.` : ""}</p>
    ${q.state === "disputed" ? html`<p class="small wait"><b>No longer clear:</b> ${q.note || "two sources say different things"}. Until now: ${q.was}</p>` : q.state === "not_known" ? html`<p class="small wait">You marked this as not known yet.</p>` : ""}
    <div class="in">${field(q, "q-" + q.key)}<button class="btn">Save</button></div>
    ${q.state === "new" ? html`<button type="button" class="link small" data-do="unknown" data-key="${q.key}">Not known yet. Keep it on the list</button>` : ""}</form>`)}</section>`;

const strangers = c => !c.step.strangers.length ? "" : html`<form class="note q" data-form="names"><b>Are these private names?</b><p class="small">The AI never sees private names. The app did not know these words:</p>
  ${c.step.strangers.map((n, i) => html`<div class="row plain" style="margin-top:8px"><span style="min-width:150px">${n}</span><label class="small"><input type="radio" name="n${i}" value="yes" data-name="${n}" checked> Yes, hide it</label><label class="small"><input type="radio" name="n${i}" value="no" data-name="${n}"> No</label></div>`)}
  <button class="btn sm" style="margin-top:10px">Save</button></form>`;

const filesBox = (c, add = true) => html`<section class="panel" id="files"><h2>Notes and files</h2>
  ${c.files.length ? c.files.map(f => html`<h3 style="margin-top:8px">${f.name} <span class="soft">${f.from ? "from " + f.from + ", " : ""}${f.at}</span></h3><ol class="lines">${f.lines.map((l, i) => html`<li data-line="${f.name}:${i + 1}"><span>${l}</span></li>`)}</ol>`) : html`<p class="soft">Nothing here yet.</p>`}
  ${add && c.step.own ? addNotes(c) : ""}</section>`;

const addNotes = c => html`<details ${c.files.length ? "" : html`open`} style="margin-top:12px"><summary class="btn sm">Add notes or a file</summary><form class="stack" data-form="note" style="margin-top:8px">
  <div><label for="n-text">What did you learn?</label><textarea id="n-text" name="text" maxlength="20000"></textarea></div>
  <div class="row"><label for="n-from">From whom?</label><input id="n-from" name="from" maxlength="80"><label class="btn sm" style="font-weight:400">Add a file (.txt .md .docx)<input type="file" data-file accept=".txt,.md,.docx" class="sr"></label></div>
  <div class="row"><button class="btn pri">Save the notes</button>${c.step.sample.notes && !c.files.length ? html`<button type="button" class="btn" data-do="sample">Fill in the demo notes</button>` : ""}</div></form></details>`;

const figures = s => !s.figures.length ? "" : html`<section class="panel"><h2>What the figures say <span class="small soft">worked out by the app</span></h2><div class="scroll"><table><thead><tr><th>Figure</th><th class="num">Value</th><th class="num">Limit</th><th></th></tr></thead><tbody>
  ${s.figures.map(f => html`<tr><td>${f.label}<details class="small soft"><summary>How?</summary>${f.words}<br>${f.formula}</details></td><td class="num"><b>${f.value}</b></td><td class="num">${f.limit}</td><td>${f.limit ? f.bad ? html`<b class="bad">${icon("look")} Not met</b>` : html`<span class="good">${icon("done")} Met</span>` : ""}</td></tr>`)}</tbody></table></div></section>`;
const shows = s => !s.shows.length ? "" : html`<section class="panel"><h2>What we know</h2><dl class="facts" style="margin-top:8px">${s.shows.map(x => html`<dt>${x.label}</dt><dd>${x.value}</dd>`)}</dl></section>`;
const next = c => !c.step.next ? "" : html`<p class="small soft">Next approval: <b>${c.step.next.step}</b>${c.step.next.recorded ? "" : ", by " + (c.step.next.names || c.step.next.role)}${c.step.next.because ? ", because " + c.step.next.because : ""}.</p>`;
const done = (label = "Go on") => html`<button class="btn pri" data-do="done">${label}</button>`;
const found = c => {
  const f = c.facts.filter(x => x.state === "proposed");
  return !f.length ? "" : html`<section class="panel"><h2>Found in your notes <span class="count">${f.length}</span></h2><p class="small soft">The AI found these, and the app checked that the line says it. Nothing counts before you say yes.</p>
   <table style="margin-top:8px">${f.map(x => html`<tr><td>${x.label}<br>${x.src ? html`<button class="link small" data-do="line" data-line="${x.src.doc}:${x.src.line}">${x.src.doc}, line ${x.src.line}</button>` : ""}</td><td><b>${x.value}</b></td><td><div class="row"><button class="btn sm" data-do="yes" data-key="${x.key}">Yes</button><button class="btn sm" data-do="fix" data-key="${x.key}">Fix</button></div></td></tr>`)}</table></section>`;
};
export const sheet = c => html`<section class="panel" id="sheet"><h2>What we know</h2>${c.facts.some(f => f.state === "confirmed") ? html`<dl class="facts" style="margin-top:8px">${c.facts.filter(f => f.state === "confirmed").map(f => html`<dt>${f.label}</dt><dd>${f.value}${f.before ? html` <span class="small soft">(before: ${f.before})</span>` : ""} ${c.step.own && !f.fixed ? html`<button class="link small" data-do="fix" data-key="${f.key}" aria-label="Change ${f.label}">Change</button>` : ""}</dd>`)}</dl>` : html`<p class="soft">Nothing confirmed yet.</p>`}</section>`;

// A decision or an approval: buttons from the file, a reason where one is needed
const decision = (c, body = "") => {
  const s = c.step, reason = s.outcomes.some(o => o.why) || s.does === "approve";
  return html`<form class="panel stack" data-form="outcome"><h2>${s.does === "approve" ? "Your answer" : "Your decision"}</h2>${body}
   ${s.sets.map(q => html`<div><label for="s-${q.key}">${q.ask}</label><p class="small soft">${q.why}</p>${field(q, "s-" + q.key, q.value)}</div>`)}
   ${s.note ? html`<p class="small soft">${s.note}</p>` : ""}
   ${reason ? html`<div><label for="o-why">Note</label> <span class="small soft">needed for: ${s.outcomes.filter(o => o.why).map(o => o.name).join(", ") || "nothing, if you like"}</span><textarea id="o-why" name="reason" maxlength="5000"></textarea>
     ${s.sample.message && s.why_you?.recorded ? html`<button type="button" class="link small" data-do="samplemsg">Fill in the demo message</button>` : ""}</div>` : ""}
   <div class="row">${s.outcomes.map((o, i) => html`<button class="btn ${i ? "" : "pri"}" name="name" value="${o.name}">${o.name}${s.does === "approve" && i === 0 && c.doc && !s.why_you.recorded ? html` version ${c.doc.version}` : ""}</button>`)}</div></form>`;
};

// ---------- one view for each kind of step ----------
export const VIEWS = {
  capture: c => html`<p class="note"><b>The app takes no part in this step.</b> It prepares your questions before, and keeps your notes after.</p>
    <section class="panel"><div class="row between"><h2>Before: questions still open <span class="count">${c.needed.length}</span></h2><button class="btn sm" data-do="copy">Copy the list</button></div>
    <ul class="stack" id="qs" style="margin-top:8px">${c.needed.map(q => html`<li>${q.ask}<br><span class="small soft">${q.why}</span></li>`)}</ul></section>
    ${strangers(c)}${filesBox(c)}<div class="row">${done(c.files.length ? "Go on" : "Go on without notes")}</div>`,
  extract: c => html`${strangers(c)}${c.files.length && !c.facts.some(f => f.state === "proposed" || f.src) && !c.runs.some(r => r.stage === c.step.id) ? html`<div class="note row between"><span>The AI can look for the answers in your notes. Private names are hidden from it.</span><button class="btn pri" data-do="find">Find the facts</button></div>` : ""}
    ${found(c)}${needed(c)}${sheet(c)}${filesBox(c)}<div class="row">${done()}${c.needed.length ? html`<span class="small soft">You can go on, but the next steps will ask for these again.</span>` : ""}</div>`,
  choose: c => html`${needed(c)}${c.needed.length ? "" : html`<ul class="stack">${c.step.options.map(o => html`<li class="panel"><div class="row between"><h2 class="k-${o.example ? "precedent" : "clause"}"><span class="kc">${icon(o.example ? "precedent" : "clause")}</span> ${o.title}</h2><button class="btn" data-do="choose" data-item="${o.id}">Start from this</button></div>
    <p class="quote" style="margin:4px 0 6px">${o.words}</p><p class="small">${o.fits.map(f => html`<span class="${f.ok ? "good" : "bad"}" style="margin-right:16px">${icon(f.ok ? "done" : "expired")} ${f.label}: ${f.value}${f.ok ? "" : " (does not fit)"}</span>`)}<span class="soft">${o.dated ? "from " + o.dated : ""}</span></p>${o.look ? html`<p class="small wait">${icon("look")} ${o.look}</p>` : ""}</li>`)}</ul>`}`,
  compute: c => html`${needed(c)}${figures(c.step)}<div class="row">${done("Work it out")}</div>`,
  draft: c => html`${needed(c)}${c.doc ? paper(c) : must(c) ? "" : html`<section class="panel stack"><h2>There is no text yet</h2><p>The AI writes a first draft from the confirmed facts and your team's rules and wording. You check and change it.</p>
    <div class="row"><button class="btn pri" data-do="draft">Write a first draft</button>${c.step.can_ready ? html`<button class="btn" data-do="ready">Use only our ready wording (no AI)</button>` : ""}</div></section>`}${c.doc ? html`${next(c)}<div class="row">${done("Draft is ready, go on")}</div>` : ""}`,
  revise: c => {
    const m = c.step.inbox.filter(x => !x.read).at(-1);
    return html`${m ? html`<form class="note q" data-form="ask" data-by="${m.by}"><b>${icon("asked")} ${m.name} wrote:</b><p class="quote">${m.text}</p><input type="hidden" name="text" value="${m.text}"><button class="btn pri" style="margin-top:8px">Mark what should change</button></form>${strangers(c)}` : ""}
     ${needed(c)}${paper(c)}${next(c)}<div class="row">${done("Changes are done, go on")}</div>`;
  },
  decide: c => html`${needed(c)}${c.step.clock ? html`<p class="note w">${c.step.clock}</p>` : ""}${figures(c.step)}${shows(c.step)}
    ${c.step.asks.length ? html`<section class="note w"><b>Worth asking</b>${c.step.asks.map(q => html`<p>${q.ask} <span class="small soft">${q.why}</span></p>`)}</section>` : ""}
    ${c.step.act && !must(c) ? decision(c) : ""}${next(c)}`,
  approve: c => {
    const s = c.step;
    return html`${needed(c)}${s.why_you && s.act ? html`<p class="note">${s.why_you.recorded ? html`Write down the answer of: <b>${s.why_you.role}</b>. It counts for this version only.` : html`<b>Why you:</b> ${s.why_you.role}${s.why_you.because ? ", because " + s.why_you.because : ""}. You did not do this work yourself.`}</p>` : ""}
     ${figures(s)}${shows(s)}
     ${s.act && s.changed.length ? html`<section class="panel"><h2>Changed since version ${s.last_seen}, which you read</h2>${s.changed.map(x => html`<div class="part"><h3>${x.title}${x.by ? html` <span class="soft">asked by ${x.by === "owner" ? c.owner : x.by}</span>` : ""}</h3><p class="text">${marked(x.diff)}</p></div>`)}</section>` : ""}
     ${c.doc ? html`${!s.why_you?.recorded ? checks(c.doc, true) : ""}<details ${s.last_seen && s.changed.length ? "" : html`open`}><summary class="btn sm">The whole document, version ${c.doc.version}</summary><div style="margin-top:12px">${paper(c, true)}</div></details>` : ""}
     ${s.act && s.why_you ? decision(c) : ""}`;
  },
  deliver: c => {
    const s = c.step;
    if (!s.refused.length && s.broken.length) return html`${needed(c)}<section class="note no stack"><h2>You cannot send this yet</h2><p>The approval still counts, but a rule of the library is not met. It may have changed since.</p><ul>${s.broken.map(w => html`<li><b>${w}</b></li>`)}</ul><p>Edit the part that breaks the rule. Then ask for the approval again.</p></section>${c.doc ? paper(c) : ""}`;
    return html`${needed(c)}${s.refused.length ? html`<section class="note no stack"><h2>You cannot send this yet</h2>
      ${s.refused.map(r => html`<p>${r.n ? html`<b>${r.step}:</b> ${r.by} approved version ${r.n}. This is version ${c.doc.version}.` : html`<b>${r.step}:</b> not approved.`}</p>`)}
      ${s.broken.map(w => html`<p class="bad"><b>${w}</b></p>`)}${s.changed_since.map(x => html`<div><h3>${x.title}</h3><p class="quote">${marked(x.diff)}</p></div>`)}
      <div class="row"><button class="btn pri" data-do="again">Ask ${s.ask_again} to approve version ${c.doc.version}</button>${s.back_to ? html`<button class="btn" data-do="restore">Go back to version ${s.back_to}</button>` : ""}</div></section>`
      : html`<section class="panel stack"><h2>Ready</h2><p>Version ${c.doc?.version} is approved. The app does not send, sign or pay anything. Do it yourself, then say so here.</p><div class="row"><button class="btn pri" data-do="sent" ${must(c) ? html`disabled` : ""}>I have done it</button><button class="btn" data-do="download">Save the text as a file</button></div></section>`}
      ${c.doc ? paper(c) : ""}`;
  },
};
// A kind of step that this page does not know still works: its name, questions, facts and buttons.
const plain = c => html`${needed(c)}${figures(c.step)}${shows(c.step)}${c.step.outcomes.length ? decision(c) : html`<div class="row">${done()}</div>`}`;

export const work = c => {
  if (!c.open) return html`<section class="note"><b>This case is finished.</b> ${c.step.name !== c.waiting ? c.waiting : ""}</section>${c.doc ? paper(c, true) : ""}${sheet(c)}${history(c)}`;
  if (!c.step.act && !(c.step.own && c.step.does === "approve")) return html`<section class="note">Waiting for: <b>${c.waiting}</b></section>${c.doc ? paper(c, true) : ""}`;
  if (!c.step.act) return html`<section class="note">Waiting for: <b>${c.waiting}</b>${c.step.why_you?.because ? ", because " + c.step.why_you.because : ""}.</section>${figures(c.step)}${c.doc ? paper(c, true) : ""}${sheet(c)}`;
  return (VIEWS[c.step.does] || plain)(c);
};

export const history = c => html`<section class="panel"><h2>What happened</h2><ol class="stack" style="margin-top:8px">${c.runs.filter(r => r.who !== "the record").map(r => html`<li>${r.step}${r.outcome ? html`: <b>${r.outcome}</b>` : ""} <span class="small soft">${r.who}, ${r.at}</span>${r.reason ? html`<br><span class="quote">“${r.reason}”</span>` : ""}</li>`)}</ol></section>`;

// An earlier step, to read only
export const older = (c, id) => {
  const s = c.steps.find(x => x.id === id), runs = c.runs.filter(r => r.stage === id);
  return html`<p class="note">You are looking at an earlier step. <a href="#case/${c.id}">Back to: ${c.step.name}</a></p><section class="panel"><h2>${s?.name}</h2>${runs.map(r => html`<p>${r.outcome || "Done"} <span class="small soft">${r.who}, ${r.at}</span></p>${r.reason ? html`<p class="quote">“${r.reason}”</p>` : ""}`)}</section>${sheet(c)}${c.files.length ? filesBox(c, false) : ""}`;
};
