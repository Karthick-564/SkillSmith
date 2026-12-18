// Tasks: the list, one task with its steps, the lead's review and the team.
let hl = 0, hlP = [], openSrc = null, editP = null, editing = {}, adding = false, newOpen = false, editNotes = false, askSkill = false, fbBy = "client";
const FROM = {client: "the client", colleague: "a colleague", lead: "the team lead", you: "you"};
const Big = s => s[0].toUpperCase() + s.slice(1);

function openTask(id) {
  k = id; hl = 0; hlP = []; openSrc = null; editP = null; editing = {}; editNotes = adding = askSkill = false;
  const keep = {q: txt.q, q2: txt.q2}; txt = keep;
  go("task", {sel: cur(T()).id});
}

// ---------- the list ----------
VIEWS.tasks = () => {
  const ts = Object.entries(W().tasks), away = t => t.status !== "sent" && t.review && t.review.status === "waiting";
  const groups = [["Your move", ts.filter(([, t]) => t.status !== "sent" && !away(t))], ["With the lead", ts.filter(([, t]) => away(t))], ["Finished", ts.filter(([, t]) => t.status === "sent")]];
  const row = ([id, t]) => `<li><button class="task" data-do="open" data-k="${id}"><span><b>${esc(short(t.title))}</b><br><span class="small soft">${esc(t.work)}${t.contact && t.contact !== short(t.title) ? ", contact " + esc(t.contact) : ""}</span></span><span>${track(t)}<span class="small soft">${t.status === "sent" ? pl(t.sent.length, "version") + " sent" : `Step ${t.stages.indexOf(cur(t)) + 1} of ${t.stages.length}, ${esc(low(cur(t).name))}`}</span></span><span class="small"><b>${esc(stands(t))}</b></span></button></li>`;
  
  return `<div class="head"><div><h1>Tasks</h1><p>The pink tape shows how far each task is.${W().others ? ` Your colleagues have ${pl(W().others, "more task")}; you see only your own.` : ""}</p></div>${W().worktypes.length ? `<button class="btn go" data-do="newopen">${ic("plus", "s")}New task</button>` : ""}</div>
  <div class="stack wide">${newOpen ? newForm() : ""}${groups.filter(g => g[1].length).map(([n, xs]) => `<section class="group"><h2>${n}</h2><ul class="stack">${xs.map(row).join("")}</ul></section>`).join("") || `<div class="empty">${me().role === "lead" ? "You have no tasks of your own. Drafts to read are under Review, and your team's tasks under Team." : "No tasks yet."}<button class="btn" data-do="newopen">Start a task</button></div>`}
  ${worth()}</div>`;
};
function worth() {
  const cards = [...W().stage_cards.map(stageCard), ...W().asking.map(askCard)].join("");
  return cards ? `<section class="group"><h2>Worth telling the team</h2><p class="soft measure">The app counted what keeps coming back in the team's tasks. ${boss() ? "Send it to the review, then decide." : `If you suggest it, ${esc(lead())} decides.`}</p><div class="two even">${cards}</div></section>` : "";
}
function newForm() {
  return `<form class="panel stack" data-form="newtask"><h2>New task</h2><div class="fields"><label>Kind of work<select id="nt-type" data-keep>${W().worktypes.map(t => `<option value="${t.kind}" ${txt["nt-type"] === t.kind ? "selected" : ""}>${esc(t.title)}</option>`).join("")}</select></label>
  ${field("nt-client", "Client", "", {ph: "Company or person"})}${field("nt-contact", "Contact person", "optional", {})}${field("nt-private", "Other private names", "optional, with ; between them", {ph: "The landlord; the address", all: 1})}${field("nt-brief", "What is the task?", "optional", {rows: 2, all: 1})}</div>
  <p class="small soft">${ic("lock", "s")} These names are replaced by labels such as [CLIENT] before anything goes to the AI.</p><div class="row"><button class="btn go">Create the task</button><button type="button" class="btn" data-do="newclose">Cancel</button></div></form>`;
}
const stageCard = c => `<div class="panel stack"><p><b>${c.count} tasks added the step “${esc(c.name)}”</b> after ${esc(low(c.after_name))}, in ${esc(low(c.work))}.</p><p class="small soft">New tasks would start with it. Running tasks keep their own steps.</p><button class="btn sm" style="width:max-content" data-do="sugstage" data-kind="${c.kind}" data-name="${esc(c.name)}">Suggest the step</button></div>`;
const askCard = a => `<div class="panel stack"><p><b>${pl(a.count, "client")} asked to change the ${esc(a.topic)}</b>, and their lawyer accepted it.</p><p class="small soft">${a.who.map(esc).join(", ")}</p><label for="sug-${a.key}">How should step ${a.step} of the skill read?</label><textarea class="doc" id="sug-${a.key}" data-keep rows="2">${val("sug-" + a.key, a.text)}</textarea><button class="btn sm" style="width:max-content" data-do="suggest" data-key="${a.key}">Suggest the new step</button></div>`;

// ---------- one task ----------
VIEWS.task = () => {
  const t = T(), s = t.stages.find(x => x.id === sel) || cur(t), edit = t.status !== "sent", i = t.stages.indexOf(s), next = t.stages.slice(i + 1).find(x => x.state === "todo");
  const state = x => t.status === "sent" || x.state === "done" ? "done" : x.state === "skipped" ? "skipped" : x.id === cur(t).id ? "now" : "";
  const say = {done: "done", skipped: "not needed", now: "now", "": "to do"};
  return `<div class="head"><div><button class="text" data-do="go" data-v="tasks">All tasks</button><h1>${esc(short(t.title))}</h1><p>${esc(t.work)}${t.contact ? ". Contact: " + esc(t.contact) : ""}. ${esc(stands(t))}.</p></div><div class="row"><button class="btn sm" data-do="instore">${ic("storage", "s")}See it in storage</button>${edit ? `<button class="btn sm" data-do="addstep" aria-expanded="${adding}">${ic("plus", "s")}Add a step</button>` : ""}</div></div>
  <ol class="steps" aria-label="Steps">${t.stages.map(x => `<li><button class="step ${state(x)} ${x.added ? "added" : ""}" data-do="sel" data-s="${x.id}" ${x.id === s.id ? 'aria-current="step"' : ""}><span class="knot">${ic(state(x) === "done" ? "check" : state(x) === "skipped" ? "skip" : STEP[x.type], "s")}</span><span class="nm">${esc(x.name)}</span><span class="sr">${say[state(x)]}${x.added ? ", added to this task" : ""}</span></button></li>`).join("")}</ol>
  ${adding ? addForm(s) : ""}
  <div class="head" style="margin-bottom:16px"><div><h2>${esc(s.name)}</h2><p>${esc(s.hint)}</p></div>${edit ? `<div class="row">${s.state === "todo" ? `<button class="btn sm" data-do="setst" data-st="done">Mark as done</button><button class="btn sm" data-do="setst" data-st="skipped">Not needed</button>` : `<button class="btn sm" data-do="setst" data-st="todo">Open it again</button>`}${s.added ? `<button class="btn sm" data-do="setst" data-st="remove">Remove the step</button>` : ""}</div>` : ""}</div>
  ${edit_ && edit_.task === k ? skillEditor() : ""}${STAGE[s.type](t)}${next ? `<div class="row" style="justify-content:flex-end;margin-top:22px"><button class="btn" data-do="sel" data-s="${next.id}">Next: ${esc(low(next.name))}</button></div>` : ""}`;
};
const addForm = s => `<div class="panel stack" style="margin-bottom:22px"><h3>Add a step after “${esc(s.name)}”, in this task only</h3><div class="row">${Object.entries(W().stage_types).filter(([x]) => x !== "custom").map(([x, d]) => `<button class="btn sm" data-do="addstage" data-type="${x}" title="${esc(d.hint)}">${ic(STEP[x], "s")}${esc(d.label)}</button>`).join("")}</div><div class="row"><label class="sr" for="cs-name">Name of your own step</label><input type="text" id="cs-name" data-keep style="max-width:280px" placeholder="Or name your own step" value="${val("cs-name")}"><button class="btn sm" data-do="addstage" data-type="custom">Add it</button><button class="text" data-do="addstep">Cancel</button></div></div>`;
const first = text => `<div class="empty">${text}</div>`;

function needed(t, full) {
  const edit = t.status !== "sent";
  if (!t.facts.length) return "";
  if (!t.needed.length) return `<div class="panel row">${ic("check")}<p>Everything the ${esc(low(t.doc))} needs is known.</p></div>`;
  return `<section class="panel pad"><h3>Still needed: ${pl(t.needed.length, "answer")}</h3><p class="small soft" style="margin:3px 0 10px">You can draft without them. Those parts will say “to be confirmed”.</p>
  ${t.needed.map(a => `<form class="need" data-form="answer" data-l="${esc(a.label)}"><label for="ans-${esc(a.label)}">${esc(a.question)}</label>${full ? `<p class="small soft">${esc(a.why)}</p>` : ""}${edit ? `<div class="row"><input type="text" id="ans-${esc(a.label)}" data-keep value="${val("ans-" + a.label)}" placeholder="The answer"><button class="btn sm">Save</button></div>` : ""}</form>`).join("")}
  ${full ? `<button class="btn sm" data-do="copyasks">Copy the questions as an e-mail</button>` : ""}</section>`;
}
const STAGE = {
  notes: t => {
    const edit = t.status !== "sent" && !t.sent.length, list = t.facts.length && !editNotes;
    let last = "";
    const lines = t.lines.map((l, i) => { const h = l.file !== last ? `<li class="small soft" style="padding-top:12px;display:block"><b>${esc(l.file)}</b></li>` : ""; last = l.file; return `${h}<li class="${hl === i + 1 ? "hl" : ""}" id="line-${i + 1}"><span>${i + 1}</span><span>${esc(l.text)}</span></li>`; }).join("");
    return `<div class="two even"><section class="panel stack"><h3>Client file</h3>
    ${list ? `<ol class="lines">${lines}</ol>` : `<label class="sr" for="notes">Meeting notes</label><textarea id="notes" data-keep rows="11" ${edit ? "" : "disabled"} placeholder="Paste your notes or a transcript of the meeting.">${val("notes", t.notes)}</textarea>`}
    ${t.files.length ? `<ul class="stack" style="gap:4px">${t.files.map((f, i) => `<li class="row between small"><span>${esc(f.name)}, ${pl(f.lines, "line")}</span>${edit ? `<button class="text small" data-do="unfile" data-n="${i}">Remove<span class="sr"> ${esc(f.name)}</span></button>` : ""}</li>`).join("")}</ul>` : ""}
    ${edit ? `<div class="row"><button class="btn ${list ? "" : "go"}" data-do="facts">${t.facts.length ? "Find the facts again" : "Find the facts"}</button>${list ? `<button class="btn" data-do="editnotes">Edit the notes</button>` : t.facts.length ? `<button class="btn" data-do="noeditnotes">Cancel</button>` : ""}<label class="btn" for="upload">${ic("plus", "s")}Add files</label><input type="file" id="upload" multiple accept=".txt,.md,.docx,.pdf" class="sr"></div><p class="small soft">Text, Markdown or Word files. For a PDF, paste its text into the notes.</p>` : ""}</section>
    <div class="stack">${t.brief ? `<section class="panel"><h3>The task</h3><p style="margin-top:4px">${esc(t.brief)}</p></section>` : ""}<section class="panel"><h3 style="margin-bottom:8px">${t.facts.length ? `${pl(t.facts.length, "fact")} found` : "Facts"}</h3>
    ${t.facts.map(f => `<button class="fact ${f.line && hl === f.line ? "hl" : ""}" data-do="hl" data-n="${f.line}"><span class="small soft">${esc(f.label)}</span><span>${esc(f.value)}${f.answers ? "" : ` <span class="small" style="color:var(--client);display:block">This does not answer the question</span>`}</span><span class="small soft">${f.line ? "line " + f.line : "you typed it"}</span></button>`).join("") || `<p class="soft">Press “Find the facts”. Each fact comes with the line it was read from, so you can check it.</p>`}
    ${t.dropped.length ? `<details id="dropped" class="small" style="margin-top:12px"><summary>${pl(t.dropped.length, "fact")} left out</summary><p class="soft">The AI named a line that does not say this.</p><ul>${t.dropped.map(d => `<li>${esc(d.label)}: ${esc(d.value)}</li>`).join("")}</ul></details>` : ""}</section>${needed(t, false)}</div></div>`;
  },
  ask: t => t.facts.length ? `<div style="max-width:760px">${needed(t, true)}</div>` : first("Find the facts in the client file first. The questions come from what is still missing."),
  draft: t => {
    const edit = t.status !== "sent";
    if (!t.paras.length) return `<div class="panel stack"><p class="measure">No draft yet. The AI writes it from these three things, and marks under each paragraph which one it used.</p><ul class="row"><li class="src k-client">${ic("client", "s")}${pl(t.facts.length, "fact")} from the client file</li><li class="src k-skill">${ic("skill", "s")}${esc(t.skill.title)}${t.skill.own ? ", your own version" : ""}</li>${t.policies.map(p => `<li class="src k-policy">${ic("policy", "s")}${esc(p.title)}</li>`).join("")}</ul>${t.facts.length ? `<button class="btn go" style="width:max-content" data-do="write">Write the draft</button>` : `<button class="btn" style="width:max-content" data-do="sel" data-s="${stageOf(t, "notes")?.id || t.stages[0].id}">Find the facts first</button>`}</div>`;
    const mine = t.requests.filter(r => r.by === "you" && r.decision === null);
    return `${askSkill && edit ? `<div class="panel pad row between" style="margin-bottom:16px"><p><b>Saved.</b> Should the skill change too, so that you get this every time?</p><div class="row"><button class="btn sm" data-do="skilled">Change the skill</button><button class="btn sm" data-do="noskill">Only this time</button></div></div>` : ""}
    ${mine.length ? `<div class="stack" style="margin-bottom:18px"><h3>The change you asked for</h3>${mine.map(r => request(t, r)).join("")}</div>` : ""}
    <section class="panel"><div class="row between"><h3>${esc(t.doc)}, version ${t.version}</h3>${edit ? `<div class="row"><button class="btn sm" data-do="skilled">Change the skill</button>${t.sent.length || t.messages.length || t.requests.length ? "" : `<button class="btn sm" data-do="write">Write it again</button>`}</div>` : ""}</div>
    <p class="small soft" style="margin:4px 0 14px">Filled label: the app found the words in the paragraph. Dashed label: only the AI says it used this.</p>${t.paras.map(p => para(t, p, edit)).join("")}</section>
    ${edit ? `<form class="panel stack" style="margin-top:16px" data-form="change"><label for="change">Ask the AI for a change</label><div class="row" style="flex-wrap:nowrap"><input type="text" id="change" data-keep value="${val("change")}" placeholder="For example: make the repairs part shorter"><button class="btn">Suggest it</button></div><p class="small soft">The change comes back marked. Nothing changes until you accept it.</p></form>` : ""}`;
  },
  check: t => {
    if (!t.paras.length) return first("Write the draft first. The policies are checked on its text.");
    const app = t.checks.find(c => c.text === "Policies the app can check"), edit = t.status !== "sent";
    return `<section class="panel">${t.policies.map(p => `<div class="check ${p.by_code && !app.ok ? "no" : ""}">${p.by_code ? ic(app.ok ? "check" : "alert") : `<input type="checkbox" id="tk-${p.id}" data-do="tick" data-p="${p.id}" ${p.ticked ? "checked" : ""} ${edit ? "" : "disabled"}>`}<div><label for="tk-${p.id}">${esc(p.title)}</label><p>${esc(p.text)}</p><p class="small soft">${p.by_code ? "The app checks this after every change. " + (app.ok ? "No problem found." : esc(app.sub)) : p.ticked ? "You checked this yourself." : "The app cannot check this. Read the draft, then tick it."}</p></div></div>`).join("") || `<p class="soft">No policy is linked to this kind of work.</p>`}</section>`;
  },
  feedback: t => {
    if (!t.paras.length) return first("Write the draft first. Feedback on it comes here.");
    const edit = t.status !== "sent", reqs = t.requests.filter(r => r.by !== "you"), open = t.requests.some(r => r.decision === null), msgs = t.messages.filter(m => m.by !== "you");
    return `<div class="two"><div class="stack">${reqs.length ? `<p><b>${reqs.filter(r => r.decision !== null).length} of ${reqs.length} decided.</b> <span class="soft">The draft changes only when you accept.</span></p>${reqs.map(r => request(t, r)).join("")}` : first(msgs.length ? "No changes were asked for." : "No feedback yet. Put the message in, and the AI splits it into single changes.")}
    ${t.edits.length ? `<section class="panel"><h3>Your own edits</h3>${t.edits.map(e => `<div class="need" style="border-color:var(--line)"><p class="small soft">Paragraph ${e.para}, ${esc(e.title)}, ${esc(e.at)}</p><p class="doc">${diff(e.diff)}</p>${edit ? `<button class="btn sm" data-do="choose" data-r="${e.id}" data-how="undo">Undo</button>` : ""}</div>`).join("")}</section>` : ""}</div>
    <section class="panel stack">${!edit ? "" : open ? `<p class="soft">Decide the open changes first. Then you can add another message.</p>` : `<label>Message from<select id="fb-by">${["client", "colleague", "lead"].map(x => `<option value="${x}" ${fbBy === x ? "selected" : ""}>${Big(FROM[x])}</option>`).join("")}</select></label><label class="sr" for="reply">The message</label><textarea id="reply" data-keep rows="7" placeholder="Paste the e-mail here.">${val("reply")}</textarea><div class="row"><button class="btn go" data-do="reply">Find the changes</button>${t.sample_reply && !msgs.length && fbBy === "client" ? `<button class="btn" data-do="sample">Use the demo message</button>` : ""}<button class="btn" data-do="nochange">No changes asked</button></div>`}
    ${msgs.slice().reverse().map(m => `<div class="need" style="border-color:var(--line)"><p class="small soft">From ${esc(FROM[m.by])}, ${esc(m.at)}</p><p style="white-space:pre-line">${esc(m.text)}</p><p class="small soft">${m.approved ? "No changes asked." : `The AI found ${pl(m.found, "change")}. Check that none is missing.`}</p></div>`).join("")}</section></div>`;
  },
  review: t => {
    const r = t.review, edit = t.status !== "sent", again = edit ? `<button class="btn" style="width:max-content" data-do="askreview">Ask again</button>` : "";
    if (!t.paras.length) return first("Write the draft first.");
    return `<section class="panel stack">${!r ? `<p>${esc(lead())} reads the draft and says it is fine, or what to change. A yes counts only for the text that was read.</p>${edit ? `<button class="btn go" style="width:max-content" data-do="askreview">Ask ${esc(lead())} to read it</button>` : ""}`
      : r.status === "waiting" ? `<p><b>${esc(lead())} is reading it.</b> Asked ${esc(r.at)}.</p>` : r.status === "fine" ? `<p class="row">${ic("check")}<b>${esc(r.by)} says it is fine.</b>${r.note ? ` “${esc(r.note)}”` : ""}</p>`
      : r.status === "old" ? `<p><b>${esc(r.by)} approved an earlier text.</b> You changed the draft since then.</p>${again}` : `<p><b>${esc(r.by)} asks for changes:</b> “${esc(r.note)}”</p>${again}`}</section>`;
  },
  send: t => {
    if (!t.paras.length) return first("There is no draft to send yet.");
    const last = t.sent[t.sent.length - 1], edit = t.status !== "sent";
    return `<section class="panel"><h3>${edit ? `Before version ${t.version} goes out` : `Version ${last.v} was sent on ${esc(last.at)}`}</h3>${t.checks.map(c => `<div class="check ${c.ok ? "" : "no"}">${ic(c.ok ? "check" : "alert")}<div><b>${esc(c.text)}</b><p class="small soft">${esc(c.sub)}</p></div></div>`).join("")}
    <div class="row" style="margin-top:14px">${edit ? `<button class="btn go" data-do="final">Send the final version</button><button class="btn" data-do="sendv">Send it for comments</button>` : ""}<button class="btn" data-do="download">Download for Word</button></div><p class="small soft" style="margin-top:10px">The app only notes that it was sent; you send it yourself. ${t.sent.length ? "Sent so far: " + t.sent.map(s => "version " + s.v + (s.final ? " (final)" : "")).join(", ") + "." : ""}</p></section>`;
  },
  custom: () => `<section class="panel"><p>The app takes no part in this step. Do it, then mark it as done.</p></section>`};

function sources(p) {
  const all = Object.entries(p.rows).flatMap(([row, xs]) => xs.map((x, j) => ({...x, row, key: `${p.n}-${row}-${j}`}))), on = all.find(x => x.key === openSrc), cls = {file: "client"};
  if (!all.length) return `<p class="warn">${ic("alert", "s")}Nothing the app gave the AI supports this. Check it.</p>`;
  return all.map(x => `<button class="src k-${cls[x.row] || x.row} ${x.solid ? "" : "ai"}" data-do="src" data-key="${x.key}" aria-expanded="${x === on}" title="${esc(x.basis)}">${ic(KIND[x.row][1], "s")}${esc(x.name)}</button>`).join("") + (on ? `<p class="quote"><span class="small soft">${esc(on.basis)}</span><br>“${esc(on.quote)}”</p>` : "");
}
function para(t, p, edit) {
  return `<div class="part ${hlP.includes(p.n) ? "hl" : ""}" id="para-${p.n}"><div>${editP && editP.n === p.n ? `<label class="sr" for="ep">Paragraph ${p.n}</label><h3>${p.n}. ${esc(p.title)}</h3><textarea id="ep" rows="5" class="doc">${esc(editP.text)}</textarea><div class="row" style="margin-top:8px"><button class="btn sm go" data-do="savep">Save</button><button class="btn sm" data-do="cancelp">Cancel</button></div>`
    : `<div class="row between"><h3>${p.n}. ${esc(p.title)}</h3>${edit ? `<button class="text small" data-do="editp" data-n="${p.n}">Edit<span class="sr"> paragraph ${p.n}</span></button>` : ""}</div><p class="doc measure">${esc(p.text)}</p>`}${p.warn.map(x => `<p class="warn" style="margin-top:8px">${ic("alert", "s")}${esc(x)}</p>`).join("")}</div><div class="srcs">${sources(p)}</div></div>`;
}
function request(t, r) {
  const d = r.decision, ed = editing[r.id] !== undefined, bad = d === null && r.conflicts.length;
  return `<article class="panel stack" style="gap:8px"><div class="row between"><h3>${esc(r.ask)}</h3><span class="small"><b>${d === null ? (bad ? "Breaks a policy" : "Your decision") : d === "yes" ? "Accepted" : "Kept as it was"}</b></span></div>
  <p class="small soft">${r.by === "you" ? "You asked for it" : "From " + FROM[r.by]}; ${r.para ? `paragraph ${r.para}, ${esc(r.para_title)}` : `a new paragraph, ${esc(r.para_title)}`}</p>
  ${ed && d === null ? `<label class="sr" for="ed-${r.id}">New text</label><textarea class="doc" id="ed-${r.id}" data-edit="${r.id}" rows="4">${esc(editing[r.id])}</textarea>` : `<p class="doc measure">${d === null ? diff(r.diff) : esc(d === "yes" ? r.final : r.before || "No new paragraph.")}</p>`}
  ${bad ? `<p class="warn">${ic("alert", "s")}<span>${r.conflicts.map(esc).join(" ")}</span></p>` : ""}
  ${t.status === "sent" ? "" : `<div class="row">${d !== null ? `<button class="btn sm" data-do="choose" data-r="${r.id}" data-how="undo">Undo</button>` : `${ed ? `<button class="btn sm go" data-do="choose" data-r="${r.id}" data-how="yes" data-ed="1">Accept my text</button><button class="btn sm" data-do="noedit" data-r="${r.id}">Cancel</button>` : `${bad ? "" : `<button class="btn sm go" data-do="choose" data-r="${r.id}" data-how="yes">Accept</button>`}<button class="btn sm" data-do="edit" data-r="${r.id}">Change the text</button>`}<button class="btn sm" data-do="choose" data-r="${r.id}" data-how="no">Keep as it was</button>`}</div>`}</article>`;
}

// ---------- review and team ----------
VIEWS.review = () => {
  const r = W().reviews, a = W().approvals, wait = a.filter(x => x.status === "waiting"), old = a.filter(x => x.status !== "waiting");
  const change = x => `<article class="panel stack"><div class="row between"><h3>${esc(x.title)}</h3><span class="small soft">${esc(x.by)}, ${esc(x.at)}</span></div><p>${esc(x.why)}</p>${x.kind === "skill" ? `<p class="doc measure" style="white-space:pre-line">${diff(x.diff)}</p>` : `<p class="small soft">Steps now: ${x.stages.map(esc).join(", ")}. New tasks would also get “${esc(x.add)}”.</p>`}
   ${x.status !== "waiting" ? `<p><b>${x.status === "approved" ? "Approved" : "Not now"}</b></p>` : x.may_decide ? `<div class="row"><button class="btn sm go" data-do="decide" data-id="${x.id}" data-yes="1">Approve for the team</button><button class="btn sm" data-do="decide" data-id="${x.id}">Not now</button></div>` : `<p class="small soft">${esc(lead())} decides.</p>`}</article>`;
  return `<div class="head"><div><h1>Review</h1><p>${boss() ? "Drafts to read, and changes your people suggest." : `What you suggested, until ${esc(lead())} decides.`}</p></div></div><div class="stack wide">
  ${me().role === "lead" ? `<section class="group"><h2>Drafts to read</h2>${r.map(x => `<article class="panel stack"><div class="row between"><h3>${esc(x.title)}</h3><span class="small soft">${esc(x.by)}, ${esc(x.at)}</span></div><div class="doc measure stack" style="gap:8px">${x.paras.map(p => `<p><b>${p.n}. ${esc(p.title)}.</b> ${esc(p.text)}</p>`).join("")}</div>${field("rv-" + x.id, "Note for " + esc(x.by), "needed if something should change", {rows: 2})}<div class="row"><button class="btn go" data-do="rv" data-id="${x.id}" data-ok="1">Fine as it is</button><button class="btn" data-do="rv" data-id="${x.id}">Send it back with the note</button></div></article>`).join("") || first("No draft is waiting for you.")}</section>` : ""}
  <section class="group"><h2>Suggested changes</h2>${wait.map(change).join("") || first(boss() ? "No suggestion is waiting." : "Nothing is waiting. You can suggest a change to a skill under Rules, or from a draft.")}</section>${worth()}${old.length ? `<section class="group"><h2>Decided</h2>${old.map(change).join("")}</section>` : ""}</div>`;
};
VIEWS.team = () => {
  if (me().role === "admin") return firm();
  const ts = W().team_tasks, ps = W().team_members, open = ts.filter(t => t.status !== "sent");
  return `<div class="head"><div><h1>${esc(S.teams[me().dept])}</h1><p>${pl(open.length, "open task")}, ${open.filter(t => t.col === "lead").length} with you, ${open.filter(t => t.col === "pushback").length} held up. A task is finished only when its final version is sent.</p></div></div>
  ${ps.map(p => { const own = open.filter(t => t.owner === p.id); return `<section class="person"><div><span class="face"><i>${esc(p.name[0])}</i>${esc(p.name)}</span><p class="small soft" style="margin-top:8px">${pl(own.length, "open task")}${p.overrides ? `, ${pl(p.overrides, "skill")} in an own version` : ""}</p></div><ul class="held">${own.map(t => `<li><b>${esc(short(t.title))}</b><span class="small soft">${esc(t.work)}. Now: ${esc(low(t.stage))}</span>${t.blocker ? `<span class="small" style="color:var(--client);font-weight:600">${esc(t.blocker)}</span>` : ""}<label class="small">Done by<select data-change="hand" data-id="${t.id}" id="hand-${t.id}">${ps.map(m => `<option value="${m.id}" ${m.id === t.owner ? "selected" : ""}>${esc(m.name)}</option>`).join("")}</select></label></li>`).join("") || `<li class="soft" style="border-style:dashed">No open task. Hand one over with “Done by”.</li>`}</ul></section>`; }).join("")}
  <p style="margin-top:26px"><button class="text" data-do="reset">Put the demo back to its start</button></p>`;
};
const holds = (t, all = x => x.team === t.id && x.scope !== "organisation") => {
  const col = (kind, icon, name, xs) => xs.length ? `<section class="${kind}"><h3>${ic(icon, "s")}${name}</h3><ul>${xs.join("")}</ul></section>` : "";
  const rows = xs => xs.map(x => `<li><button class="held1" data-do="record" data-id="${x.id}">${esc(x.title)}</button></li>`);
  return `<div class="holds">${col("", "flows", "Workflows", W().worktypes.filter(w => w.team === t.id).map(w => `<li><button class="held1" data-do="teamflows" data-team="${t.id}" data-kind="${w.kind}">${esc(w.title)}</button></li>`))}
   ${col("k-skill", KIND.skill[1], "Skills", rows(W().skills_all.filter(all)))}${col("k-policy", KIND.policy[1], "Policies", rows(W().all_policies.filter(all)))}</div>${t.own ? `<p class="small soft">${pl(t.own, "skill")} in somebody's own version.</p>` : ""}`;
};
const firm = () => `<div class="head"><div><h1>The firm</h1><p>You look after the skills, policies and workflows of every team. Client folders stay with the people who work on them and their lead.</p></div><button class="btn go" data-do="newrule" data-what="policy">${ic("plus", "s")}Add a policy</button></div>
  <section class="person"><div><h2>The whole firm</h2><p class="small soft">Every team follows these.</p></div>${holds({id: ""}, x => x.scope === "organisation")}</section>
  ${W().teams.map(t => `<section class="person"><div><h2>${esc(t.title)}</h2><p class="small soft">Led by ${esc(t.lead)}. ${pl(t.open, "open task")}.</p></div><div class="stack"><div class="faces">${t.people.map(p => `<span class="face"><i>${esc(p[0])}</i>${esc(p)}</span>`).join("")}</div>${holds(t)}<div class="row"><button class="btn sm" data-do="teamrules" data-team="${t.id}">Skills and policies</button><button class="btn sm" data-do="teamflows" data-team="${t.id}">Workflows</button></div></div></section>`).join("")}
  <p style="margin-top:26px"><button class="text" data-do="reset">Put the demo back to its start</button></p>`;

// ---------- actions ----------
function download() {
  const t = T(), title = `${t.doc} for ${short(t.title)}`, html = `<html><head><meta charset="utf-8"><title>${esc(title)}</title></head><body style="font-family:Georgia,serif"><h1>${esc(title)}</h1>${t.paras.map(p => `<p><b>${p.n}. ${esc(p.title)}.</b> ${esc(p.text)}</p>`).join("")}<p><i>Draft for a lawyer to check. Fictional client.</i></p></body></html>`;
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([html], {type: "application/msword"})); a.download = title.replace(/[^\w ]+/g, "") + ".doc"; a.click();
}
async function upload(files) {
  let n = 0;
  for (const f of files) {
    const body = {name: f.name};
    if (/\.docx$/i.test(f.name)) { let s = ""; for (const b of new Uint8Array(await f.arrayBuffer())) s += String.fromCharCode(b); body.b64 = btoa(s); } else body.text = await f.text();
    if (!await post("task_file", {id: k, ...body}, "Adding " + f.name)) { const m = flash; await load(); flash = m; draw(); return; }
    n++;
  }
  flash = ["good", pl(n, "file") + " added. Press “Find the facts” to read " + (n === 1 ? "it." : "them.")]; await load();
}
async function changeDraft(text) {
  if (await act("task_feedback", {text, by: "you"}, "Preparing the change", j => j.found ? "The change is marked below. Nothing is changed yet." : "No change was found in what you wrote.")) { delete txt.change; draw(); }
}
Object.assign(DO, {
  open: e => openTask(e.dataset.k), instore: () => { go("storage", {rec: k}); showInside(); },
  sel: e => { sel = e.dataset.s; flash = null; editP = null; adding = false; draw(); },
  addstep: () => { adding = !adding; draw(); },
  addstage: async e => { const type = e.dataset.type, at = T().stages.findIndex(s => s.id === sel) + 1; if (await act("task_stage_add", {at, type, name: type === "custom" ? $("#cs-name").value : ""}, "Adding the step", "The step is added to this task only.")) { adding = false; drop("cs-name"); sel = T().stages[at].id; draw(); } },
  setst: async e => { const st = e.dataset.st, s = sel; if (st === "remove" && !confirm("Remove this step from the task?")) return; if (await act("task_stage_set", {stage: s, state: st}, "Saving") && st !== "todo") { sel = cur(T()).id; draw(); } },
  newopen: () => { newOpen = true; draw(); $("#nt-client").focus(); }, newclose: () => { newOpen = false; draw(); },
  hl: e => { hl = +e.dataset.n; draw(); if (hl) $("#line-" + hl)?.scrollIntoView({block: "center", behavior: "smooth"}); },
  src: e => { openSrc = openSrc === e.dataset.key ? null : e.dataset.key; draw(); },
  editnotes: () => { editNotes = true; draw(); }, noeditnotes: () => { editNotes = false; drop("notes"); draw(); },
  facts: async () => { const n = $("#notes"); if (n && T().status !== "sent") { txt.notes = n.value; if (!await post("task_notes", {id: k, text: n.value}, "Saving the notes")) return; } if (await act("task_facts", {}, "Reading the client file", "Facts found. Click one to see the line it came from.")) { drop("notes"); editNotes = false; draw(); } },
  unfile: e => { if (confirm("Remove this file from the client file?")) act("task_unfile", {n: +e.dataset.n}, "Removing", "The file is removed. Press “Find the facts again”."); },
  copyasks: async () => { const t = T(), m = `Dear ${t.contact.split(" ")[0]},\n\nThank you for meeting us. To finish the ${low(t.doc)} we need to know:\n${t.needed.map(a => "- " + a.question).join("\n")}\n\nKind regards`; try { await navigator.clipboard.writeText(m); tell("good", "Copied. Paste it into your e-mail."); } catch { tell("err", "The browser did not allow copying."); } },
  write: async () => { if (await act("task_write", {}, "Writing the draft", "The draft is written. Check every paragraph and its sources.")) { sel = stageOf(T(), "draft")?.id || sel; draw(); } },
  editp: e => { const n = +e.dataset.n; editP = {n, text: T().paras[n - 1].text}; draw(); $("#ep").focus(); }, cancelp: () => { editP = null; draw(); },
  savep: async () => { editP.text = $("#ep").value; if (await act("task_edit", {n: editP.n, text: editP.text}, "Saving the edit")) { editP = null; askSkill = true; draw(); } },
  noskill: () => { askSkill = false; draw(); },
  sample: () => { txt.reply = T().sample_reply; draw(); },
  reply: async () => { if (await act("task_feedback", {text: $("#reply").value, by: fbBy}, "Reading the message", j => pl(j.found, "change") + " found. Decide each one.")) { drop("reply"); draw(); } },
  nochange: () => act("task_nochange", {by: fbBy}, "Saving", `Noted: ${FROM[fbBy]} asked for no changes.`),
  edit: e => { const r = T().requests.find(x => x.id === e.dataset.r); editing[r.id] = r.after; draw(); $("#ed-" + r.id).focus(); }, noedit: e => { delete editing[e.dataset.r]; draw(); },
  choose: async e => { const id = e.dataset.r, b = {req: id, how: e.dataset.how}; if (e.dataset.ed) b.text = editing[id] = $("#ed-" + id).value; if (await act("task_choose", b, "Saving")) { delete editing[id]; draw(); } },
  tick: e => act("task_tick", {policy: e.dataset.p, done: e.checked}, "Saving"),
  askreview: () => act("task_review", {}, "Asking", `${lead()} has the draft now.`),
  sendv: () => act("task_send", {final: false}, "Saving", `Version ${T().version} is noted as sent for comments.`), final: () => act("task_send", {final: true}, "Saving", "The final version is noted as sent. The task is finished."), download,
  suggest: e => { const key = e.dataset.key; act("task_suggest", {key, text: $("#sug-" + CSS.escape(key)).value}, "Sending", `${lead()} has your suggestion.`); },
  sugstage: e => act("task_suggest_stage", {kind: e.dataset.kind, name: e.dataset.name}, "Sending", `${lead()} has your suggestion.`),
  decide: async e => { const yes = !!e.dataset.yes; if (await post("review_decide", {id: e.dataset.id, yes, reason: ""})) { flash = ["good", yes ? "Approved. It counts for the team from now on." : "Marked as not now."]; await load(); } },
  rv: async e => { const id = e.dataset.id, ok = !!e.dataset.ok; if (await post("task_review_decide", {id, ok, note: $("#rv-" + id).value})) { drop("rv-" + id); flash = ["good", ok ? "Marked as fine." : "Sent back with your note."]; await load(); } },
  on_hand: async e => { if (await post("task_reassign", {id: e.dataset.id, owner: e.value}, "Handing over")) { flash = ["good", `${S.people[e.value].name} has the task now.`]; await load(); } else draw(); },
  on_upload: e => upload([...e.files]), "on_fb-by": e => { fbBy = e.value; draw(); }});
document.addEventListener("input", e => { if (e.target.id === "ep" && editP) editP.text = e.target.value; if (e.target.dataset.edit) editing[e.target.dataset.edit] = e.target.value; });
const FORMS = {
  newtask: async () => { const v = i => $("#nt-" + i).value, j = await post("task_new", {type: v("type"), client: v("client"), contact: v("contact"), private: v("private"), brief: v("brief")}, "Creating the task"); if (j) { newOpen = false; drop("nt-client", "nt-contact", "nt-private", "nt-brief"); await load(); openTask(j.id); tell("good", "The task is there. Paste the meeting notes or add files."); } },
  answer: async f => { const l = f.dataset.l; if (await act("task_answer", {label: l, value: f.querySelector("input").value}, "Saving the answer")) { drop("ans-" + l); draw(); } },
  change: () => changeDraft($("#change").value)};
document.addEventListener("submit", e => { const f = FORMS[e.target.dataset.form]; if (f) { e.preventDefault(); f(e.target); } });
