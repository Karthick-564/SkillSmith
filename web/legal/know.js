// Rules: which policy counts for which work, the skills step by step, and changing both.
let edit_ = null, ruleTeam = "", adds = null;  // edit_: the skill or policy being changed; adds: "policy" or "skill" while the form is open
Object.defineProperty(window, "edit", {get: () => edit_, set: v => { edit_ = v; }});
const inTeam = x => !ruleTeam || x.team === ruleTeam;

VIEWS.rules = () => {
  const ps = W().all_policies.filter(p => inTeam(p) || p.scope === "organisation").sort((a, b) => (b.used_by.length > 0) - (a.used_by.length > 0)), ts = W().worktypes.filter(inTeam), sk = W().skills_all.filter(x => inTeam(x) || x.scope === "organisation").sort((a, b) => b.used_by.length - a.used_by.length);
  const only = p => W().skills_all.filter(x => !x.used_by.length && R(x.id)?.links.includes(p.id)).map(x => x.title);
  return `<div class="head"><div><h1>Rules</h1><p>Policies must be followed. Skills say how the team does a piece of work. Every draft is written from both.</p></div>${boss() ? `<div class="row"><button class="btn go" data-do="newrule" data-what="policy">${ic("plus", "s")}Add a policy</button><button class="btn go" data-do="newrule" data-what="skill">${ic("plus", "s")}Add a skill</button></div>` : ""}</div>
  ${me().role === "admin" ? `<div class="bar"><label for="rule-team">Team</label><select id="rule-team"><option value="">All teams</option>${W().teams.map(x => `<option value="${x.id}" ${ruleTeam === x.id ? "selected" : ""}>${esc(x.title)}</option>`).join("")}</select></div>` : ""}
  ${adds ? ruleForm() : ""}${edit_ && !edit_.task ? skillEditor() : ""}
  <div class="stack wide"><section class="group"><div><h2>Policies, and the work they are tied to</h2><p class="soft">${boss() ? "Press a knot to tie a policy to a kind of work, or to untie it. The next drafts follow it." : `${esc(lead())} decides which policy counts where.`}</p></div>
  <div class="grid" tabindex="0" role="region" aria-label="Policies and workflows"><table><thead><tr><th scope="col">Policy</th>${ts.map(t => `<th scope="col" style="text-align:center">${esc(t.title)}</th>`).join("")}</tr></thead><tbody>${ps.map(p => `<tr><th scope="row"><b>${esc(p.title)}</b><br>${esc(p.text)}<br><span class="small soft">${p.scope === "organisation" ? "Whole firm" : esc(S.teams[p.team])}, version ${p.v}. ${p.by_code ? "The app checks it." : "A person checks it."}${only(p).length ? ` Also followed by the skill ${esc(only(p).join(", "))}.` : ""}</span>${p.may ? ` <button class="text small" style="min-height:0;padding:0" data-do="change" data-id="${p.id}">Change<span class="sr"> ${esc(p.title)}</span></button>` : ""}</th>
   ${ts.map(t => { const on = t.policies.some(x => x.id === p.id), can = t.may && (p.scope === "organisation" || p.team === t.team), say = `${p.title}, ${t.title}: ${on ? "tied" : "not tied"}`; return `<td>${can ? `<button class="tie ${on ? "on" : ""}" id="tie-${p.id}-${t.kind}" data-do="tie" data-kind="${t.kind}" data-p="${p.id}" aria-pressed="${on}" aria-label="${esc(say)}" title="${esc(say)}">${ic("tie", "s")}</button>` : on ? `<span class="tie on" role="img" aria-label="${esc(say)}">${ic("tie", "s")}</span>` : `<span class="tie" role="img" aria-label="${esc(say)}"></span>`}</td>`; }).join("")}</tr>`).join("") || `<tr><td>No policy yet.</td></tr>`}</tbody></table></div></section>
  <section><h2 style="margin-bottom:12px">Skills</h2>${sk.map((x, i) => skillRow(x, i === 0)).join("")}</section></div>`;
};
function skillRow(x, open) {
  const used = W().worktypes.filter(t => x.used_by.includes(t.kind)), could = W().worktypes.filter(t => t.may && t.skill.id !== x.id && (x.scope === "organisation" || t.team === x.team));
  return `<details class="skillrow k-skill" id="sk-${x.id}" ${open ? "open" : ""}><summary>${ic("open", "s")}<span><b>${esc(x.title)}</b><br><span class="small soft">${esc(x.description)}</span></span><span class="small soft push nowrap">${x.scope === "organisation" ? "Whole firm" : esc(S.teams[x.team].replace(" team", ""))}, version ${x.v}</span></summary><div class="two"><div class="stack">
   ${x.outdated.length ? `<p class="warn" style="background:var(--clientbg);color:var(--client)">${ic("alert", "s")}<span>Older than a policy it follows: ${x.outdated.map(esc).join(", ")}. Read it again.${x.may ? ` <button class="text small" style="min-height:0;padding:0" data-do="stillok" data-id="${x.id}">It is still right</button>` : ""}</span></p>` : ""}
   <ol class="howto doc measure">${x.steps.map(s => `<li><span>${esc(s)}</span></li>`).join("")}</ol><div class="row"><button class="btn sm" data-do="change" data-id="${x.id}">${x.may ? "Change the steps" : "Suggest or keep a change"}</button></div></div>
   <div class="stack small"><p>${used.length ? `<b>Used by</b> ${used.map(t => esc(low(t.title))).join(", ")}` : "<b>No workflow uses it yet.</b>"}</p>${could.length ? `<div class="row"><label class="sr" for="use-${x.id}">Workflow</label><select id="use-${x.id}">${could.map(t => `<option value="${t.kind}">${esc(t.title)}</option>`).join("")}</select><button class="btn sm" data-do="useskill" data-id="${x.id}">Use it there</button></div>` : ""}
   ${x.mine ? `<div class="panel stack" style="padding:14px"><b>Your own version, only you use it</b><p class="doc" style="white-space:pre-line">${esc(x.mine.text)}</p><button class="btn sm" style="width:max-content" data-do="undomine" data-id="${x.mine.id}">Undo my last change</button></div>` : ""}
   <details id="hist-${x.id}"><summary>History</summary><ul>${x.history.map(h => `<li>Version ${h.v}: ${esc(low(h.what))} by ${esc(h.who)}, ${esc(h.at)}</li>`).join("")}</ul></details></div></div></details>`;
}
function ruleForm() {
  const skill = adds === "skill", team = me().role === "admin" ? txt["ru-team"] || W().teams[0].id : me().dept, ts = W().worktypes.filter(t => team === "firm" || t.team === team);
  const pick = me().role === "admin" ? `<label>${skill ? "Team" : "Who must follow it?"}<select id="ru-team" data-keep data-change="ruteam">${skill ? "" : `<option value="firm" ${team === "firm" ? "selected" : ""}>The whole firm</option>`}${W().teams.map(t => `<option value="${t.id}" ${team === t.id ? "selected" : ""}>${esc(t.title)}</option>`).join("")}</select></label>` : "";
  return `<form class="panel stack" style="margin-bottom:26px" data-form="rule"><h2>${skill ? "Add a skill" : "Add a policy"}</h2><div class="fields">${field("ru-title", "Name", "", {ph: skill ? "Lease renewal letter" : "Notice in writing"})}${pick}
  ${skill ? field("ru-desc", "When to use it", "", {all: 1, ph: "Write to a client whose lease ends within a year."}) : ""}${field("ru-text", skill ? "The steps" : "What must be followed", skill ? "one per line, no client names" : "one plain sentence", {rows: skill ? 6 : 2, all: 1, cls: "doc"})}
  ${skill ? `<label>Workflow that uses it<select id="ru-kind" data-keep><option value="">None yet</option>${ts.map(t => `<option value="${t.kind}" ${txt["ru-kind"] === t.kind ? "selected" : ""}>${esc(t.title)}</option>`).join("")}</select></label>` : ""}</div>
  ${skill || !ts.length ? "" : `<fieldset class="row" style="border:0;padding:0;margin:0"><legend style="font-weight:600;font-size:.875rem;padding:0 0 6px">Tie it to</legend>${ts.map(t => `<label class="btn sm"><input type="checkbox" name="ru-kinds" value="${t.kind}">${esc(t.title)}</label>`).join("")}</fieldset>`}
  <div class="row"><button class="btn go">${skill ? "Add the skill" : "Add the policy"}</button><button type="button" class="btn" data-do="noadd">Cancel</button></div></form>`;
}
/** Change a skill or policy: first the words, then what the change does, then the choice. */
function skillEditor() {
  const e = edit_, st = e.staged && S.staged.find(x => x.id === e.staged && x.status === "staged"), name = {mine: "Keep it for me", team: e.may ? "Publish it for the team" : `Suggest it to ${esc(lead())}`, policy: "Publish the policy"};
  return `<section class="panel stack" id="editor" style="margin-bottom:26px;border-color:var(--baize)"><div class="row between"><h2>Change “${esc(e.title)}”</h2><button class="btn sm icon" data-do="noedit_" aria-label="Close">${ic("x", "s")}</button></div>
  ${st ? `<p class="doc measure" style="white-space:pre-line">${diff(st.diff)}</p>${st.checks.filter(c => c.ok === false).map(c => `<p class="warn">${ic("alert", "s")}${esc(c.text)}</p>`).join("")}${st.why_not ? `<p class="warn">${ic("alert", "s")}${esc(st.why_not)}</p>` : ""}
   <div class="two even">${st.allowed.map(h => `<div class="stack" style="gap:8px"><button class="btn ${h === "mine" ? "" : "go"}" style="width:max-content" data-do="publish" data-how="${h}">${name[h]}</button><ul class="small soft stack" style="gap:3px">${(h === "team" && e.may ? [`It counts at once for everyone who uses it. The earlier version stays in the history.`] : st.effect[h] || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>`).join("")}</div><div class="row"><button class="text" data-do="backedit">Edit the words again</button></div>`
  : `<label for="ed-text">${e.policy ? "The policy" : "The steps, one per line"}</label><textarea class="doc" id="ed-text" rows="${e.policy ? 3 : Math.min(14, e.text.split("\n").length + 3)}">${esc(e.text)}</textarea><div class="row"><button class="btn go" data-do="seeedit">See what it changes</button><span class="small soft">Nothing is saved yet.</span></div>`}</section>`;
}
const showEditor = () => { draw(); $("#editor")?.scrollIntoView({block: "nearest"}); $("#ed-text")?.focus({preventScroll: true}); };
Object.assign(DO, {
  "on_rule-team": e => { ruleTeam = e.value; draw(); }, on_ruteam: e => { txt["ru-team"] = e.value; draw(); }, teamrules: e => { ruleTeam = e.dataset.team; go("rules"); },
  newrule: e => { adds = e.dataset.what; edit_ = null; if (view !== "rules") go("rules"); draw(); $("#ru-title").focus(); }, noadd: () => { adds = null; draw(); },
  tie: async e => { const on = e.getAttribute("aria-pressed") === "true"; if (await post("policy_toggle", {kind: e.dataset.kind, policy: e.dataset.p}, on ? "Untying" : "Tying")) { flash = ["good", on ? "Untied. The next drafts no longer follow it." : "Tied. The next drafts follow it."]; await load(); } },
  change: e => { const id = e.dataset.id, p = W().all_policies.find(x => x.id === id), x = W().skills_all.find(s => s.id === id); if (p && !p.may) return; adds = null; edit_ = p ? {id, title: p.title, text: p.text, policy: true, may: true} : {id, title: x.title, text: x.mine && !x.may ? x.mine.text : x.steps.join("\n"), may: x.may}; showEditor(); },
  skilled: () => { const t = T(), x = W().skills_all.find(s => s.id === t.skill.id); edit_ = {id: t.skill.id, title: t.skill.title, text: t.skill.steps.join("\n"), may: !!(x && x.may), task: k}; askSkill = false; showEditor(); },
  noedit_: () => { edit_ = null; draw(); }, backedit: () => { edit_.staged = null; showEditor(); },
  seeedit: async () => { edit_.text = $("#ed-text").value; const j = await post("preview", {id: edit_.id, text: edit_.text}, "Working out what changes"); if (j) { edit_.staged = j.id; await load(); } },
  publish: async e => {
    const how = e.dataset.how, may = edit_.may, id = edit_.staged;
    if (!await post("confirm", {id, as: how})) return;
    if (how === "team" && may) { await load(); const st = S.staged.find(x => x.id === id); if (st && !await post("review_decide", {id: st.result, yes: true}, "Publishing")) return; }
    flash = ["good", how === "mine" ? "Kept. Only your own drafts use it." : how === "team" && !may ? `${lead()} has your suggestion. Nothing changes until it is approved.` : "Published. The next drafts use it."];
    edit_ = null; await load();
  },
  stillok: async e => { if (await post("still_correct", {id: e.dataset.id})) { flash = ["good", "Noted as still right."]; await load(); } },
  undomine: async e => { if (await post("undo_mine", {id: e.dataset.id}, "Undoing")) { flash = ["good", "Your last change is undone."]; await load(); } },
  useskill: async e => { const kind = $("#use-" + e.dataset.id).value; if (await post("worktype_skill", {kind, skill: e.dataset.id})) { flash = ["good", "The next drafts of this work follow this skill."]; await load(); } }});
document.addEventListener("input", e => { if (e.target.id === "ed-text" && edit_) edit_.text = e.target.value; });
FORMS.rule = async f => {
  const skill = adds === "skill", v = i => $("#ru-" + i)?.value || "";
  const j = await post(skill ? "skill_new" : "policy_new", {title: v("title"), text: v("text"), description: v("desc"), team: v("team"), kind: v("kind"), kinds: [...f.querySelectorAll("[name=ru-kinds]:checked")].map(c => c.value)}, skill ? "Adding the skill" : "Adding the policy");
  if (j) { adds = null; drop("ru-title", "ru-text", "ru-desc", "ru-kind"); flash = ["good", skill ? "The skill is added." : "The policy is added. The next drafts of the tied work follow it."]; await load(); }
};
