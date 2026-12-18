// Open /work/test.html. Every step of two different kinds of work must be drawn by the same page code.
// fixtures.json comes from the engine:  python tests/test_work.py --fixtures
import { html, put, $ } from "./ui.js";
import { rail, work, VIEWS } from "./steps.js";
import { uses } from "./doc.js";
const out = [], ok = (name, yes) => out.push([name, !!yes]);
const F = await (await fetch("/work/fixtures.json")).json(), el = document.createElement("div"), draw = c => { put(el, html`${rail(c)}${work(c)}${uses(c)}`); return el; };
const seen = new Set(), kinds = new Set();
for (const c of F) {
  draw(c); seen.add(c.step.does); kinds.add(c.kind);
  const t = el.textContent, at = `${c.kind}: ${c.step.name} (${c.step.does}, ${c.waiting})`;
  ok(at + " shows every step", c.steps.every(s => t.includes(s.name)));
  if (c.step.act && c.step.own) ok(at + " asks every question", c.needed.every(q => t.includes(q.ask)));
  if (c.step.act && !c.needed.some(q => q.must)) ok(at + " has every button", c.step.outcomes.every(o => t.includes(o.name)) && el.querySelector("button"));
  if (!c.step.act) ok(at + " offers no decision", !el.querySelector("[data-form=outcome],[data-do=done],[data-do=edit],[data-do=sent]"));
  if (c.doc) ok(at + " shows every part", c.doc.blocks.every(b => t.includes(b.title)));
}
ok("two kinds of work or more", kinds.size > 1);
for (const v of Object.keys(VIEWS)) ok("view used: " + v, seen.has(v) || v === "compute"); // compute runs by itself; it is drawn only when a fact is missing
const odd = structuredClone(F[0]);
Object.assign(odd, { kind: "Zebra care", steps: [{ id: "z", name: "Count the stripes", state: "now", note: "", mode: "person" }], needed: [{ key: "n", label: "n", ask: "How many stripes?", why: "To know.", type: "number", options: [], step: "", state: "new", must: true, who: "", note: "", was: "" }] });
odd.step = { ...odd.step, name: "Count the stripes", does: "something_new", act: true, own: true, outcomes: [{ name: "Counted", ok: true, why: false }], sets: [] };
draw(odd); ok("an unknown kind of step still works", el.textContent.includes("How many stripes?") && el.querySelector("button[value=Counted]"));
const evil = JSON.parse(JSON.stringify(F.find(c => c.doc)).replaceAll(F.find(c => c.doc).doc.title, "<img src=x onerror=alert(1)>"));
draw(evil); ok("text from a case never becomes page code", !el.querySelector("img") && el.textContent.includes("<img src=x"));
put($("#out"), out.map(([n, y]) => html`<li class="${y ? "good" : "bad"}">${y ? "pass" : "FAIL"}: ${n}</li>`));
document.title = out.every(x => x[1]) ? `PASS ${out.length}` : `FAIL ${out.filter(x => !x[1]).length}`;
