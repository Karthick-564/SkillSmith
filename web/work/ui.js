// Small helpers. html`…` escapes every value, so text from a client file can never become page code.
class Safe { constructor(s) { this.s = s; } toString() { return this.s; } }
const MAP = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const one = v => v instanceof Safe ? v.s : Array.isArray(v) ? v.map(one).join("") : v === null || v === undefined || v === false || v === true ? "" : String(v).replace(/[&<>"']/g, c => MAP[c]);
export const html = (parts, ...vals) => new Safe(parts.reduce((out, p, i) => out + one(vals[i - 1]) + p));
export const put = (el, h) => { el.innerHTML = one(h); };
export const $ = (q, el = document) => el.querySelector(q);
export const many = (n, one, more = one + "s") => `${n} ${n === 1 ? one : more}`;

// one shape for each kind of thing, the same everywhere
const SHAPES = {
  policy: "M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z", skill: "M4 20l1-4L16 5l3 3L8 19zM14 20l2 2 4-5", clause: "M5 11h5v6H4v-5c0-3 1-5 4-6M15 11h5v6h-6v-5c0-3 1-5 4-6",
  precedent: "M3 6h6l2 2h10v11H3zM12 11v3l2 1", figure: "M5 20v-7M12 20V5M19 20v-11M3 20h18", fact: "M6 3h9l4 4v14H6zM14 3v5h5M9 13h7M9 17h5", asked: "M4 5h16v11h-9l-4 4v-4H4z", cases: "M4 6l2 2 3-3M4 13l2 2 3-3M4 20l2 2 3-3M12 7h8M12 14h8M12 21h8",
  mine: "M12 4a4 4 0 110 8 4 4 0 010-8M5 21c0-5 3-7 7-7s7 2 7 7", look: "M5 21V4h12l-2 4 2 4H5", done: "M5 12l5 5L20 7", now: "M5 12h13M12 6l6 6-6 6", later: "M12 5a7 7 0 110 14 7 7 0 010-14", maybe: "M9 9a3 3 0 116 1c0 2-3 2-3 4M12 18v.5",
  stamp: "M9 4h6l-1 8h4v4H6v-4h4zM6 20h12", book: "M5 4h11l3 3v13H5zM9 9h6M9 13h6",
  skipped: "M6 12h12", expired: "M6 6l12 12M18 6L6 18", gap: "M6 6l12 12M18 6L6 18", ok: "M5 12l5 5L20 7", unused: "M8 12h8" };
export const icon = k => html`<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${SHAPES[k] || SHAPES.fact}"/></svg>`;

// [["same"|"del"|"add", text]] from the server
export const marked = d => d.map(([k, t]) => k === "same" ? html`${t} ` : k === "add" ? html`<ins><span class="sr">added: </span>${t}</ins> ` : html`<del><span class="sr">removed: </span>${t}</del> `);
// The outline says how sure the app is that this source was used.
export const FOUND = { app: "Put in or found by the app.", ai: "Only the AI says that it used this. The app did not find it in the text." };
export const tag = s => html`<button type="button" class="flag k-${s.kind} ${s.by === "ai" ? "ai" : ""}" data-src="${s.kind}:${s.id}" aria-describedby="card">${icon(s.mine ? "mine" : s.kind)}<span>${s.title}</span><span class="sr">${s.by === "ai" ? " (only the AI says so)" : ""}</span></button>`;

// Steps as the tabs of a folder; on a small screen they fold into one line.
export const tabs = (steps, line) => {
  const one = (s, body) => s.href ? html`<a href="${s.href}" ${s.state === "now" ? html`aria-current="step"` : ""}>${body}</a>` : s.i !== undefined ? html`<button data-do="stepat" data-i="${s.i}" ${s.state === "now" ? html`aria-current="step"` : ""}>${body}</button>` : html`<span>${body}</span>`;
  return html`<ol class="tabs">${steps.map(s => html`<li class="${s.state}" ${s.note ? html`title="${s.note}"` : ""}>${one(s, html`${s.icon ? icon(s.icon) : ""}<span>${s.name}${s.say ? html`<span class="sr"> (${s.say})</span>` : ""}</span>`)}</li>`)}</ol>
   <details class="stepmenu"><summary>${line}</summary><ol class="steps">${steps.map(s => html`<li class="${s.state}">${icon(s.icon || "done")}${one(s, s.name)}${s.note ? html` <span class="small">${s.note}</span>` : ""}</li>`)}</ol></details>`;
};

// Where a case stands, as a row of marks: a block for a step, a dot for an approval.
export const track = t => html`<span class="track" aria-hidden="true">${t.map(s => html`<i class="${s.state} ${s.approval ? "ap" : ""}" title="${s.name}"></i>`)}</span>`;
export const due = c => c.left === null ? "" : c.left < 0 ? html`<span class="bad">${icon("look")} ${many(-c.left, "day")} late</span>` : c.left === 0 ? html`<span class="wait">today</span>` : `in ${many(c.left, "day")}`;

// An input of the right type for a fact. The name is the fact's key.
export const field = (q, id, value = "") => q.type === "choice" || q.type === "yesno"
  ? html`<select id="${id}" name="${q.key}"><option value="">Please choose</option>${(q.options.length ? q.options : ["yes", "no"]).map(o => html`<option ${new Safe(o === value ? "selected" : "")}>${o}</option>`)}</select>`
  : q.type === "date" ? html`<input id="${id}" name="${q.key}" type="date" value="${value}">`
    : q.type === "number" || q.type === "money" ? html`<input id="${id}" name="${q.key}" inputmode="decimal" autocomplete="off" value="${value}" placeholder="${q.max ? `${q.min} to ${q.max}` : q.type === "money" ? "Rs" : ""}">`
      : html`<input id="${id}" name="${q.key}" autocomplete="off" maxlength="1000" value="${value}">`;
