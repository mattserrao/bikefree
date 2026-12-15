// [1.6.1] A tour stage's part of its route (owner: "when building a tour: select either whole route, predefined segment, or
// a custom amount of the route. For Velodrome, need ability to choose how many laps"; answers: segments are the route's
// timed climbs and sprints AND sections between its landmarks (made from the route's own named stops); a custom part is
// dragged out on the profile, its start and its finish; the velodrome is a bunch race over the laps chosen).
// A stage: { item, startM, laps, lengthM, km, climbM, part: { kind: 'whole' | 'segment' | 'section' | 'custom', label,
// seg?, from?, to? } }. The builder (js/app/tours-ui.js renderBuild) puts each stage's editor under its row; the race rides
// the part (js/app/race-ui.js finishOf: lengthM; js/app/route-options.js setRaceStart: offsetM).
// (Part of the app: js/app.js imports every module in js/app/.)
import { wrapDist, routeAt } from '../gpx.js';
import { $, fmtDist, distUnit, fmtElev, elevUnit, escapeHtml } from './core.js';
import { loadRouteItem } from './route-loading.js';
import { segmentsOnRoute } from './segments-ui.js';

export const PART_KINDS = [['whole', 'Whole route'], ['segment', 'A climb or sprint'], ['section', 'Between two landmarks'], ['custom', 'Your own stretch']];
export const LAPS_MAX = 100, LEAD_IN_M = 150, MIN_PART_M = 300;
const PAD = 8;   // (the profile's inset each side, px)

/** A route's metres ridden from `a` to `b` (a loop wraps) and its climbing (m), sampled every 20 m. */
export function partStats(r, a, b) {
  const len = r.closed ? (((b - a) % r.total) + r.total) % r.total : Math.max(0, b - a);
  let climb = 0, prev = routeAt(r, wrapDist(r, a)).ele;
  for (let d = 20; d <= len; d += 20) { const e = routeAt(r, wrapDist(r, a + d)).ele; if (e > prev) climb += e - prev; prev = e; }
  return { lengthM: Math.round(len), climbM: Math.round(climb) };
}

/** Set a stage to a part: the race starts at startM and finishes lengthM later. */
export function setPart(st, r, kind, { a = 0, b = r?.total || 0, label = '', ...more } = {}) {
  if (kind === 'whole' || !r) { delete st.lengthM; delete st.km; delete st.climbM; st.startM = 0; st.part = { kind: 'whole' }; return st; }
  const { lengthM, climbM } = partStats(r, a, b);
  Object.assign(st, { startM: Math.round(a), lengthM, km: lengthM / 1000, climbM, part: { kind, label, ...more } });
  return st;
}

// ---------- the routes (loaded once each, for the editors) ----------
const loaded = new Map();   // item id → Promise<route>
export function routeFor(item) {
  if (!item) return Promise.resolve(null);
  if (!loaded.has(item.id)) loaded.set(item.id, loadRouteItem(item).catch((err) => { loaded.delete(item.id); throw err; }));
  return loaded.get(item.id);
}

// ---------- the editor under a stage's row ----------
/** The editor's frame: the kind (or the laps, on the velodrome); its body is filled once the route has loaded. */
export function partEditorHtml(st, i, fact) {
  if (fact?.item?.velodrome) {
    return `<div class="tb-part" data-part="${i}"><label class="tb-laps">Laps <input type="number" min="1" max="${LAPS_MAX}" step="1" value="${st.laps || 10}" data-tb-laps="${i}" aria-label="Laps of stage ${i + 1}"></label>
      <small class="hub-mu">a bunch race on the boards, ${fmtDist((st.laps || 10) * 1000, 1)} ${distUnit()}</small></div>`;
  }
  const kind = st.part?.kind || 'whole';
  return `<div class="tb-part" data-part="${i}"><select class="rb-sel" data-tb-kind="${i}" aria-label="Which part of the route for stage ${i + 1}">${PART_KINDS.map(([k, l]) => `<option value="${k}"${k === kind ? ' selected' : ''}>${l}</option>`).join('')}</select>
    ${kind === 'whole' ? '' : `<div class="tb-part-ed" id="tbPartEd${i}"><small class="hub-mu">Loading the route…</small></div>`}</div>`;
}

/** Fill the editors whose route has loaded. `changed()`: a stage's part moved (the builder redraws its totals). */
export function fillPartEditors(box, stages, facts, changed) {
  stages.forEach((st, i) => {
    const kind = st.part?.kind || 'whole';
    if (kind === 'whole' || facts[i]?.item?.velodrome) return;
    routeFor(facts[i]?.item).then((r) => {
      const ed = box.querySelector(`#tbPartEd${i}`);
      if (!ed || !r) return;
      if (kind === 'segment') segmentEditor(ed, st, r, changed);
      else if (kind === 'section') sectionEditor(ed, st, r, changed);
      else customEditor(ed, st, r, changed);
    }).catch(() => { const ed = box.querySelector(`#tbPartEd${i}`); if (ed) ed.innerHTML = '<small class="hub-mu">This route could not be loaded</small>'; });
  });
}
const partLine = (st) => `<small class="hub-mu tb-part-sum">${fmtDist(st.lengthM || 0, 1)} ${distUnit()} · ${Math.round(fmtElev(st.climbM || 0)).toLocaleString()} ${elevUnit()} climbing</small>`;

function segmentEditor(ed, st, r, changed) {
  const draw = (list) => {
    if (!list?.length) { ed.innerHTML = '<small class="hub-mu">No timed climbs or sprints on this route — pick another part</small>'; return; }
    const segs = list.map((s, k) => ({ k, name: s.def.name, kind: s.def.kind, fromM: s.fromM, toM: s.toM }));
    let cur = segs.find((s) => s.name === st.part.seg) || segs[0];
    const apply = () => { setPart(st, r, 'segment', { a: Math.max(0, cur.fromM - LEAD_IN_M), b: cur.toM, label: cur.name, seg: cur.name }); };
    if (st.part.seg !== cur.name) { apply(); changed(); }
    ed.innerHTML = `<select class="rb-sel" data-seg>${segs.map((s) => `<option value="${s.k}"${s === cur ? ' selected' : ''}>${s.kind === 'climb' ? 'KOM' : 'Sprint'} · ${escapeHtml(s.name)}</option>`).join('')}</select>${partLine(st)}`;
    ed.querySelector('[data-seg]').addEventListener('change', (e) => { cur = segs[+e.target.value]; apply(); changed(); });
  };
  const now = segmentsOnRoute(r, draw);
  if (now) draw(now);
}

function sectionEditor(ed, st, r, changed) {
  const stops = (r.stops || []).filter((s) => Number.isFinite(s.atM)).sort((a, b) => a.atM - b.atM)
    .filter((s, k, all) => k === 0 || s.atM - all[k - 1].atM > 100);   // (each landmark once)
  if (stops.length < 2) { ed.innerHTML = '<small class="hub-mu">This route has too few named places — use your own stretch</small>'; return; }
  let from = stops.findIndex((s) => s.name === st.part.from), to = stops.findIndex((s) => s.name === st.part.to);
  if (from < 0) from = 0;
  if (to <= from) to = Math.min(stops.length - 1, from + 1);
  const apply = () => setPart(st, r, 'section', { a: stops[from].atM, b: stops[to].atM, label: `${stops[from].name} → ${stops[to].name}`, from: stops[from].name, to: stops[to].name });
  if (st.part.from !== stops[from].name || st.part.to !== stops[to].name) { apply(); changed(); }
  const opts = (sel, min) => stops.map((s, k) => `<option value="${k}"${k === sel ? ' selected' : ''}${k < min ? ' disabled' : ''}>${escapeHtml(s.name)}</option>`).join('');
  ed.innerHTML = `<div class="tb-sec"><label>From <select class="rb-sel" data-from>${opts(from, 0)}</select></label><label>to <select class="rb-sel" data-to>${opts(to, from + 1)}</select></label></div>${partLine(st)}`;
  ed.querySelector('[data-from]').addEventListener('change', (e) => { from = +e.target.value; if (to <= from) to = Math.min(stops.length - 1, from + 1); apply(); changed(); });
  ed.querySelector('[data-to]').addEventListener('change', (e) => { to = Math.max(from + 1, +e.target.value); apply(); changed(); });
}

// your own stretch: the route's profile with a start and a finish to drag
function customEditor(ed, st, r, changed) {
  const total = r.closed ? r.total : r.total || 0;
  let a = st.part.kind === 'custom' && Number.isFinite(st.startM) ? st.startM : 0;
  let b = st.part.kind === 'custom' && st.lengthM > 0 ? Math.min(total, a + st.lengthM) : Math.min(total, Math.max(MIN_PART_M, total / 2));
  const N = 160, ele = Array.from({ length: N + 1 }, (_, k) => routeAt(r, wrapDist(r, (total * k) / N)).ele);
  const lo = Math.min(...ele), hi = Math.max(lo + 20, ...ele);
  const apply = () => setPart(st, r, 'custom', { a, b, label: `${fmtDist(a, 1)}–${fmtDist(b, 1)} ${distUnit()}` });
  if (!(st.part.kind === 'custom' && st.lengthM > 0)) { apply(); changed(); }
  ed.innerHTML = `<div class="tb-prof-ed"><canvas data-prof aria-label="Drag the start and the finish along the route's profile"></canvas></div>${partLine(st)}`;
  const c = ed.querySelector('canvas');
  const draw = () => {
    const w = c.clientWidth || 300, h = c.clientHeight || 90, dpr = Math.min(2, globalThis.devicePixelRatio || 1);
    c.width = w * dpr; c.height = h * dpr;
    const g = c.getContext?.('2d');
    if (!g) return;
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h);
    const X = (m) => PAD + (m / total) * (w - 2 * PAD), Y = (e) => h - 6 - ((e - lo) / (hi - lo)) * (h - 22);   // ([1.6.2] inset: the handles whole at either end)
    const css = getComputedStyle(c), ink = css.getPropertyValue('--muted').trim() || '#888', acc = css.getPropertyValue('--accent').trim() || '#ff7a1a';
    g.beginPath(); g.moveTo(X(0), h); ele.forEach((e, k) => g.lineTo(X((k / N) * total), Y(e))); g.lineTo(X(total), h); g.closePath();
    g.fillStyle = 'rgba(128,128,128,.18)'; g.fill();
    g.save(); g.beginPath(); g.rect(X(a), 0, X(b) - X(a), h); g.clip();
    g.beginPath(); g.moveTo(X(0), h); ele.forEach((e, k) => g.lineTo(X((k / N) * total), Y(e))); g.lineTo(X(total), h); g.closePath();
    g.globalAlpha = .35; g.fillStyle = acc; g.fill(); g.restore();
    for (const [m, t] of [[a, 'START'], [b, 'FINISH']]) {
      g.strokeStyle = acc; g.lineWidth = 2; g.beginPath(); g.moveTo(X(m), 12); g.lineTo(X(m), h); g.stroke();
      g.fillStyle = acc; g.beginPath(); g.arc(X(m), 12, 5, 0, Math.PI * 2); g.fill();
      g.fillStyle = ink; g.font = '600 9px system-ui, sans-serif'; g.textAlign = m === a ? 'left' : 'right'; g.fillText(t, X(m) + (m === a ? 7 : -7), 10);
    }
  };
  let drag = null;
  const at = (e) => { const R = c.getBoundingClientRect(); return Math.max(0, Math.min(total, ((e.clientX - R.left - PAD) / Math.max(1, (R.width || 1) - 2 * PAD)) * total)); };
  c.addEventListener('pointerdown', (e) => { const m = at(e); drag = Math.abs(m - a) <= Math.abs(m - b) ? 'a' : 'b'; c.setPointerCapture?.(e.pointerId); move(e); });
  const move = (e) => {
    if (!drag) return;
    const m = at(e);
    if (drag === 'a') a = Math.max(0, Math.min(m, b - MIN_PART_M)); else b = Math.min(total, Math.max(m, a + MIN_PART_M));
    apply(); draw();
    const sum = ed.querySelector('.tb-part-sum'); if (sum) sum.outerHTML = partLine(st);
  };
  c.addEventListener('pointermove', move);
  const end = () => { if (drag) { drag = null; changed(); } };
  c.addEventListener('pointerup', end); c.addEventListener('pointercancel', end);
  requestAnimationFrame(draw);
}
