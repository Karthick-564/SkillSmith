// Workflows: the steps of a kind of work, laid out by who acts, with the running tasks standing on them.
let flowK = null, flowN = 0, flowNew = false, flowAdd = false, flowTeam = "";
const LANES = [["you", "You", "you"], ["ai", "AI", "ai"], ["app", "App", "app"], ["client", "Client", "client"], ["lead", "Team lead", "review"]];
const ACTS = {  // who acts, and what the others do
  notes: ["you", "The AI lists the facts, each with the line it came from."], ask: ["client", "The app works out which questions are still open."], draft: ["ai", "You check every paragraph and its sources."], check: ["app", "You tick the policies that only a person can check."],
  feedback: ["client", "The AI splits the message into single changes. You accept or refuse each."], review: ["lead", "The yes counts only for the text that was read."], send: ["you", "The app looks at the open points first. It sends nothing itself."], custom: ["you", "The app takes no part in it."]};
const laneOf = s => s.gate === "lead" && s.type === "custom" ? "lead" : ACTS[s.type][0];

VIEWS.flows = () => {
  const all = W().worktypes.filter(t => !flowTeam || t.team === flowTeam);
  const t = all.find(x => x.kind === flowK) || all[0];
  const head = `<div class="head"><div><h1>Workflows</h1><p>Who acts at each step, and where the running tasks stand now.</p></div>${boss() ? `<button class="btn go" data-do="flownew">${ic("plus", "s")}New workflow</button>` : ""}</div>${flowNew ? flowForm() : ""}`;
  if (!t) return head + first("This team has no workflow yet.");
  flowK = t.kind; flowN = Math.min(flowN, t.stage_defs.length - 1);
  const used = LANES.filter(([l]) => t.stage_defs.some(s => laneOf(s) === l)), s = t.stage_defs[flowN];
  // a task stands on the first step of the same kind and name, else of the same kind
  const here = t.stage_defs.map(() => []); t.now.forEach(n => { let i = t.stage_defs.findIndex(x => x.type === n.type && x.name === n.stage); if (i < 0) i = t.stage_defs.findIndex(x => x.type === n.type); if (i >= 0) here[i].push(n); });
  return `${head}${me().role === "admin" ? `<div class="bar"><label for="flow-team">Team</label><select id="flow-team"><option value="">All teams</option>${W().teams.map(x => `<option value="${x.id}" ${flowTeam === x.id ? "selected" : ""}>${esc(x.title)}</option>`).join("")}</select></div>` : ""}
  <div class="pick" role="group" aria-label="Kind of work">${all.map(x => `<button class="btn sm" data-do="flow" data-kind="${x.kind}" aria-pressed="${x === t}">${esc(x.title)}${x.now.length ? `, ${x.now.length} running` : ""}</button>`).join("")}</div>
  <div class="lanes" data-ties="flow" style="--n:${t.stage_defs.length};--rows:${used.length}">${used.map(([, name, icon], i) => `<div class="lane" style="grid-row:${i + 1}">${ic(icon, "s")}${name}</div>`).join("")}<svg class="ribbons" aria-hidden="true"></svg>
  ${t.stage_defs.map((x, i) => `<button class="node" id="node-${i}" data-do="node" data-i="${i}" aria-pressed="${i === flowN}" style="--c:${i + 2};--r:${used.findIndex(u => u[0] === laneOf(x)) + 1}"><b>${esc(x.name)}</b><span class="by">${LANES.find(l => l[0] === laneOf(x))[1]}</span>${here[i].slice(0, 2).map(n => `<span class="in"><span>${esc(n.title)}</span></span>`).join("")}${here[i].length > 2 ? `<span class="small soft">and ${here[i].length - 2} more</span>` : ""}</button>`).join("")}</div>
  <div class="two" style="margin-top:22px"><section class="panel stack"><div><h2>Step ${flowN + 1}: ${esc(s.name)}</h2><p class="soft">${esc(W().stage_types[s.type]?.hint || "")}</p></div><p>${ACTS[s.type][1]}</p>
   ${here[flowN].length ? `<div><h3 style="margin-bottom:8px">Standing here now</h3><ul class="tied">${here[flowN].map(n => n.id && W().tasks[n.id] ? slip(n.id) : `<li><div class="slip"><b>${esc(n.title)}</b></div></li>`).join("")}</ul></div>` : ""}
   ${t.may ? stepEdit(t, s) : `<p class="small soft">${esc(t.lead)} can change the steps. You can add a step to a single task at any time.</p>`}</section>
  <section class="panel stack"><h2>What this work follows</h2><div><h3>Skill</h3><button class="slip" style="margin-top:6px" data-do="torule" data-id="${t.skill.id}">${kindOf("skill")}<b>${esc(t.skill.title)}</b><span class="small soft">${esc(t.skill.description)}</span></button></div>
   <div><h3>${pl(t.policies.length, "policy", "policies")}</h3><ul class="stack" style="gap:6px;margin-top:6px">${t.policies.map(p => `<li class="row" style="flex-wrap:nowrap;align-items:flex-start"><span class="k-policy" style="color:var(--k)">${ic("policy", "s")}</span><span><b>${esc(p.title)}.</b> ${esc(p.text)} <span class="small soft">${p.by_code ? "The app checks it." : "A person ticks it."}</span></span></li>`).join("") || `<li class="soft">None is linked yet.</li>`}</ul></div>
   <div><h3>Must be known before the ${esc(low(t.doc))} is complete</h3><p class="soft">${t.needed.map(esc).join(", ")}.</p></div></section></div>`;
};
const stepEdit = (t, s) => `<div class="stack" style="border-top:1px solid var(--line);padding-top:14px"><h3>Change this step</h3><div class="row"><label class="sr" for="sn">Name of the step</label><input type="text" id="sn" style="max-width:260px" value="${esc(s.name)}"><button class="btn sm" data-do="stepname">Rename</button></div>
  <div class="row">${s.type === "custom" ? `<div class="seg" role="group" aria-label="Who does it"><button data-do="gate" data-gate="auto" aria-pressed="${s.gate !== "lead"}">You do it</button><button data-do="gate" data-gate="lead" aria-pressed="${s.gate === "lead"}">The lead does it</button></div>` : ""}<button class="btn sm" data-do="move" data-d="-1" ${flowN ? "" : "disabled"}>Earlier</button><button class="btn sm" data-do="move" data-d="1" ${flowN < t.stage_defs.length - 1 ? "" : "disabled"}>Later</button><button class="btn sm" data-do="stepoff" ${t.stage_defs.length > 2 ? "" : "disabled"}>Remove</button><button class="btn sm" data-do="flowadd" aria-expanded="${flowAdd}">${ic("plus", "s")}Add a step after it</button></div>
  ${flowAdd ? `<div class="row">${Object.entries(W().stage_types).filter(([x]) => x !== "custom").map(([x, d]) => `<button class="btn sm" data-do="stepadd" data-type="${x}">${ic(STEP[x], "s")}${esc(d.label)}</button>`).join("")}</div><div class="row"><label class="sr" for="own-step">Name of your own step</label><input type="text" id="own-step" data-keep style="max-width:260px" value="${val("own-step")}" placeholder="Or name your own step"><button class="btn sm" data-do="stepadd" data-type="custom">Add it</button></div>` : ""}
  <p class="small soft">New tasks start with the new steps. Running tasks keep theirs.</p></div>`;
const flowForm = () => `<form class="panel stack" style="margin-bottom:22px" data-form="flow"><h2>New workflow</h2><div class="row"><span class="small soft">Start from</span>${W().templates.map(x => `<button type="button" class="btn sm" data-do="tpl" data-id="${x.id}" aria-pressed="${txt["wf-tpl"] === x.id}">${esc(x.title)}</button>`).join("")}</div><div class="fields">${field("wf-title", "Name", "", {ph: "Vendor onboarding"})}${field("wf-doc", "What it makes", "", {ph: "Approval memo"})}${teamPick("wf-team")}${field("wf-steps", "The skill it follows", "one step per line; you can change it later", {rows: 4, all: 1, cls: "doc"})}</div><div class="row"><button class="btn go">Create the workflow</button><button type="button" class="btn" data-do="flownew">Cancel</button></div></form>`;

function tieFlow(box) {
  const svg = box.querySelector(".ribbons"), o = box.getBoundingClientRect(), ns = [...box.querySelectorAll(".node")].map(n => n.getBoundingClientRect());
  const wide = getComputedStyle(box.querySelector(".lane")).display !== "none";
  // wide: from the side of one step to the side of the next; narrow: one straight tape down the left
  svg.innerHTML = wide ? ns.slice(1).map((b, i) => { const a = ns[i], x1 = a.right - o.left - 1, y1 = a.top + a.height / 2 - o.top, x2 = b.left - o.left + 1, y2 = b.top + b.height / 2 - o.top;
    const m = (x1 + x2) / 2, d = y2 - y1, r = Math.min(9, (x2 - x1) / 2, Math.abs(d) / 2), s = Math.sign(d);
    return `<path d="M${x1 - 6} ${y1}H${m - r}Q${m} ${y1} ${m} ${y1 + s * r}V${y2 - s * r}Q${m} ${y2} ${m + r} ${y2}H${x2 + 6}"/>`; }).join("")
    : `<path d="M22 ${ns[0].top + ns[0].height / 2 - o.top}V${ns.at(-1).top + ns.at(-1).height / 2 - o.top}"/>` + ns.map(n => { const y = n.top + n.height / 2 - o.top; return `<path d="M22 ${y}H44"/>`; }).join("");
}
async function steps(change, n = flowN, say = "Saved. New tasks start with these steps.") {
  const st = W().worktypes.find(t => t.kind === flowK).stage_defs.map(s => ({...s}));
  change(st);
  if (await post("worktype_stages", {kind: flowK, stages: st}, "Saving the steps")) { flowN = n; flash = ["good", say]; await load(); }
}
Object.assign(DO, {
  flow: e => { flowK = e.dataset.kind; flowN = 0; flowAdd = false; draw(); }, node: e => { flowN = +e.dataset.i; flowAdd = false; draw(); },
  flowadd: () => { flowAdd = !flowAdd; draw(); }, flownew: () => { flowNew = !flowNew; draw(); },
  stepname: () => { const name = $("#sn").value; steps(st => { st[flowN].name = name; }); }, gate: e => steps(st => { st[flowN].gate = e.dataset.gate; }),
  move: e => { const i = flowN, j = i + +e.dataset.d; steps(st => { [st[i], st[j]] = [st[j], st[i]]; }, j); },
  stepoff: () => { if (confirm("Remove this step from the workflow? Running tasks keep it.")) steps(st => st.splice(flowN, 1), Math.max(0, flowN - 1)); },
  stepadd: async e => { const type = e.dataset.type, name = type === "custom" ? $("#own-step").value.trim() : ""; if (type === "custom" && !name) return tell("err", "Give your step a name first."); flowAdd = false; drop("own-step"); await steps(st => st.splice(flowN + 1, 0, {type, name, gate: "auto"}), flowN + 1); },
  tpl: e => { const t = W().templates.find(x => x.id === e.dataset.id); txt["wf-tpl"] = t.id; txt["wf-title"] = t.title; txt["wf-doc"] = t.doc; draw(); },
  teamflows: e => { flowTeam = e.dataset.team; flowK = e.dataset.kind || null; flowN = 0; go("flows"); }, "on_flow-team": e => { flowTeam = e.value; flowK = null; flowN = 0; draw(); }});
FORMS.flow = async () => {
  const j = await post("worktype_new", {template: txt["wf-tpl"] || "", title: $("#wf-title").value, doc: $("#wf-doc").value, steps: $("#wf-steps").value, team: $("#wf-team")?.value}, "Creating the workflow");
  if (j) { flowNew = false; drop("wf-tpl", "wf-title", "wf-doc", "wf-steps"); flowK = j.kind; flowN = 0; flowTeam = ""; flash = ["good", "The workflow is ready. Link its policies under Rules."]; await load(); }
};
