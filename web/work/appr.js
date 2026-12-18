// Lists of cases: My work and Approvals.
import { html, many, track, due } from "./ui.js";

const table = (rows, last) => html`<table class="cases"><thead><tr><th style="width:32%">Case</th><th>Where it stands</th><th style="width:170px">${last}</th><th style="width:120px">Due</th></tr></thead><tbody>
  ${rows.map(c => html`<tr><td><a href="#case/${c.id}"><b>${c.title}</b></a><br><span class="small soft">${c.kind}</span></td><td>${track(c.track)}${c.step}</td><td>${last === "Waiting for" ? c.waiting : last === "From" ? c.owner : c.needed ? html`<span class="wait">${many(c.needed, "fact")}</span>` : html`<span class="soft">nothing missing</span>`}</td><td>${due(c)}</td></tr>`)}</tbody></table>`;

export function home(S) {
  const mine = S.cases.filter(c => c.open && c.waiting === "you"), wait = S.cases.filter(c => c.open && c.waiting !== "you"), end = S.cases.filter(c => !c.open);
  return html`<div class="row between head"><h1>My work</h1>${S.start.length ? html`<details><summary class="btn pri">Start something new</summary><form class="stack" data-form="new" style="margin-top:12px"><div><label for="w">Kind of work</label><br><select id="w" name="workflow">${S.start.map(k => html`<option value="${k.id}">${k.title}</option>`)}</select></div><div><label for="t">Name of the case</label><br><input id="t" name="title" maxlength="80"></div><button class="btn pri">Start</button></form></details>` : ""}</div>
  <div class="folder wide"><div class="paper plain stack-l">${S.asked.length ? html`<p class="note">${many(S.asked.length, "case")} from others ${S.asked.length === 1 ? "waits" : "wait"} for your answer. <a href="#approvals">Open Approvals</a></p>` : ""}
   <section><h2>Waiting for you <span class="count">${mine.length}</span></h2>${mine.length ? table(mine, "Needed") : html`<p class="soft">Nothing is waiting for you here.</p>`}</section>
   ${wait.length ? html`<section><h2>Waiting for someone else</h2>${table(wait, "Waiting for")}</section>` : ""}
   ${end.length ? html`<details><summary><b>Finished (${end.length})</b></summary>${table(end, "Waiting for")}</details>` : ""}
   ${S.me.lead ? html`<p class="small soft">Demo: <button class="link small" data-do="reset">put the demo cases back to the start</button></p>` : ""}</div></div>`;
}

export const approvals = S => html`<div class="head"><h1>Approvals</h1><p class="soft">Work of others that needs your decision. You see one exact version.</p></div><div class="folder wide"><div class="paper plain stack-l">
  <section><h2>Waiting for you <span class="count">${S.asked.length}</span></h2>${S.asked.length ? table(S.asked, "From") : html`<p class="soft">Nothing to approve.</p>`}</section>
  ${S.decided.length ? html`<section><h2>Decided</h2><ul class="stack" style="margin-top:8px">${S.decided.map(d => html`<li><a href="#case/${d.case}">${d.title}</a>, ${d.step}: <b>${d.outcome}</b>${d.n ? `, version ${d.n}` : ""} <span class="small soft">${d.at}</span></li>`)}</ul></section>` : ""}</div></div>`;
