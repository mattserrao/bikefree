// The map planner: plan your own route over a map's road network.
// (Part of the app: js/app.js imports every module in js/app/.)
//
// [menu review, 11 Dec 2026] (user: "examine the plan your own tool and its flaws" → "Planner rework"; "Both": tap points
// and drag to adjust) Rebuilt from the segment-by-segment planner (a 45 km loop was ~60 taps, every junction labelled,
// no zoom, no profile):
//   - tap the map to add a point (it snaps to the nearest junction): the route follows the roads between the points —
//     the shortest way, trails and quiet roads preferred, main roads avoided a little
//   - drag a point to move it; drag the route's line to bend it through a new point; double-tap a point to remove it
//   - wheel / pinch to zoom, drag the map to pan; "Whole map" fits it again
//   - Undo, Clear, Back to the start (closes the loop), Reverse
//   - the elevation profile and the numbers (distance, climbing, time at your watts) as you go
//   - the map's painted picture under the roads where it has one (Côte des Brumes), no junction labels
// Saved as before: in settings by segment names (they survive a rebuilt network).
import { saveSettings } from '../settings.js';
import { makePathRoute, planCloses, idsToKeys, edgeLines } from '../network.js';
import { routeBetween } from '../route-between.js';
import { planRide } from '../route-plan.js';
import { drawProfile } from '../views.js';
import { $, log, settings, session, imperial, fmtDist, distUnit, fmtElev, elevUnit, escapeHtml } from './core.js';
import { fmtPlanTime, planWatts } from './route-options.js';
import { routeItems, routeCache, selectedRouteId, resetRouteList, refreshRouteList } from './routes-menu.js';
import { city, renderCity, mapBackdrop } from './city-panel.js';
import { loadRouteItem } from './route-loading.js';

const plan = { net: null, item: null, wps: [], keys: [], legs: [], layout: null, view: { k: 1, tx: 0, ty: 0 }, backdrop: null, drag: null, hist: [] };

// ---------- routing ----------
/** The legs between the points again (only the ones a change touched keep their cache), the route as their join. */
function reroute() {
  const legs = [];
  for (let i = 1; i < plan.wps.length; i++) {
    const a = plan.wps[i - 1], b = plan.wps[i], old = plan.legs.find((l) => l.a === a && l.b === b);
    legs.push(old || { a, b, keys: routeBetween(plan.net, a, b) || [] });
  }
  plan.legs = legs;
  plan.keys = legs.flatMap((l) => l.keys);
}
function change(f) { plan.hist.push(plan.wps.slice()); if (plan.hist.length > 60) plan.hist.shift(); f(); reroute(); renderPlanner(); }

// ---------- opening ----------
async function openPlanner(item = routeItems.find((it) => it.id === selectedRouteId)) {
  if (!item) return;
  let r = routeCache.get(item.id);
  if (!r?.netRide) { try { r = await loadRouteItem(item); } catch (err) { log('app', `Could not open the planner: ${err?.message || err}`, 'error'); return; } }
  if (!r?.netRide) return;
  Object.assign(plan, { net: r.network, item, wps: [], keys: [], legs: [], hist: [], view: { k: 1, tx: 0, ty: 0 }, drag: null });
  plan.backdrop = mapBackdrop(item.baseId);
  $('planTitle').textContent = `Plan your own route · ${(item.name || '').split(' · ')[0]}`;
  $('planName').value = '';
  $('planDlg').showModal();
  requestAnimationFrame(renderPlanner);
}
$('planOpen').addEventListener('click', () => openPlanner());
$('planUndo').addEventListener('click', () => { if (plan.hist.length) { plan.wps = plan.hist.pop(); reroute(); renderPlanner(); } });
$('planClear').addEventListener('click', () => change(() => { plan.wps = []; }));
$('planLoop').addEventListener('click', () => { if (plan.wps.length > 1 && plan.wps.at(-1) !== plan.wps[0]) change(() => plan.wps.push(plan.wps[0])); });
$('planReverse').addEventListener('click', () => { if (plan.wps.length > 1) change(() => plan.wps.reverse()); });
$('planFit').addEventListener('click', () => { plan.view = { k: 1, tx: 0, ty: 0 }; renderPlanner(); });
$('planName').addEventListener('input', () => renderPlanFacts());
$('planDlg').addEventListener('close', () => { if ($('planDlg').returnValue === 'save') savePlan(); });

// ---------- the map ----------
function planLayout(canvas) {
  const net = plan.net, lines = edgeLines(net).map((x) => ({ e: x.e, lat: [...x.lat], lon: [...x.lon] }));
  const rect = canvas.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
  canvas.width = Math.round(rect.width * dpr); canvas.height = Math.round(rect.height * dpr);
  let lat0 = 0, n = 0;
  for (const L of lines) for (const v of L.lat) { lat0 += v; n++; }
  lat0 /= n;
  const kx = Math.cos((lat0 * Math.PI) / 180) * 111320, ky = 110540;
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  const ext = (la, lo) => { const x = lo * kx, y = la * ky; minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y); };
  if (plan.backdrop) { const [bw, bs, be, bn] = plan.backdrop.box; ext(bs, bw); ext(bn, be); }
  else for (const L of lines) for (let i = 0; i < L.lat.length; i++) ext(L.lat[i], L.lon[i]);
  const pad = (plan.backdrop ? 0 : 24) * dpr, w = canvas.width, h = canvas.height;
  const s0 = Math.min((w - pad * 2) / (maxX - minX), (h - pad * 2) / (maxY - minY));
  const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2, { k, tx, ty } = plan.view, sc = s0 * k;
  const X = (lon) => w / 2 + (lon * kx - cx) * sc + tx * dpr, Y = (lat) => h / 2 - (lat * ky - cy) * sc + ty * dpr;
  for (const L of lines) L.pts = L.lat.map((la, i) => [X(L.lon[i]), Y(la)]);
  const nodes = [...net.nodes.values()].map((nd) => ({ nd, x: X(nd.lon), y: Y(nd.lat) }));
  const byNode = new Map(nodes.map((n) => [n.nd.id, n]));
  return { lines, nodes, byNode, byEdge: new Map(lines.map((L) => [L.e.id, L])), dpr, w, h, X, Y };
}
const segDist = (pts, x, y) => {
  let best = Infinity;
  for (let i = 1; i < pts.length; i++) {
    const [ax, ay] = pts[i - 1], [bx, by] = pts[i], dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy || 1;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / l2));
    best = Math.min(best, Math.hypot(ax + dx * t - x, ay + dy * t - y));
  }
  return best;
};
const keyPts = (k) => { const L = plan.layout.byEdge.get(k.slice(0, -1)); return k.endsWith('+') ? L.pts : [...L.pts].reverse(); };

function renderPlanner() {
  const c = $('planMap');
  if (!plan.net || !c.clientWidth) return;
  plan.layout = planLayout(c);
  const { lines, nodes, byNode, dpr, w, h, X, Y } = plan.layout, ctx = c.getContext('2d');
  const css = (v, d) => getComputedStyle(document.documentElement).getPropertyValue(v).trim() || d;
  const onImg = !!plan.backdrop?.img;
  const accent = onImg ? '#ff6a2b' : css('--accent', '#7aa9f5'), ink = css('--ink', '#ece9e1'), muted = css('--muted', '#a8a69d');
  ctx.clearRect(0, 0, w, h);
  if (onImg) { const [bw, bs, be, bn] = plan.backdrop.box; ctx.drawImage(plan.backdrop.img, X(bw), Y(bn), X(be) - X(bw), Y(bs) - Y(bn)); }
  const stroke = (pts, color, width, alpha = 1) => {
    ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = width * dpr; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.stroke(); ctx.globalAlpha = 1;
  };
  // the roads: on the picture a cream line on a dark casing (owner, 11 Dec: "make the roads stand out more"), else one
  // quiet style; side ways thinner
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const passes = onImg ? [['#2a2a26', .55, 3.4, 4.8], ['#fff8e6', 1, 1.7, 2.8]] : [[muted, 1, 1.2, 2]];
  for (const [color, alpha, wMinor, wMain] of passes) for (const minor of [true, false]) {
    ctx.globalAlpha = onImg ? alpha : minor ? .5 : .85; ctx.strokeStyle = color; ctx.lineWidth = (minor ? wMinor : wMain) * dpr; ctx.beginPath();
    for (const L of lines) if (/^(service|footway|path|track)$/.test(L.e.kind || '') === minor) L.pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
  // junction dots only close in (where you'd pick one)
  if (plan.view.k >= 2.5) { ctx.fillStyle = onImg ? 'rgba(255,255,255,.8)' : ink; for (const { x, y } of nodes) { if (x < 0 || y < 0 || x > w || y > h) continue; ctx.beginPath(); ctx.arc(x, y, 2.2 * dpr, 0, Math.PI * 2); ctx.fill(); } }
  // the route: a white casing, the colour, an arrow now and then
  const route = plan.keys.map(keyPts);
  for (const pts of route) stroke(pts, '#ffffff', 8, .95);
  for (const pts of route) stroke(pts, accent, 5);
  let acc = 0;
  for (const pts of route) for (let i = 1; i < pts.length; i++) {
    acc += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (acc < 90 * dpr) continue;
    acc = 0;
    const ang = Math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0]);
    ctx.save(); ctx.translate(pts[i][0], pts[i][1]); ctx.rotate(ang); ctx.fillStyle = '#fff';
    ctx.beginPath(); ctx.moveTo(5 * dpr, 0); ctx.lineTo(-4 * dpr, 4 * dpr); ctx.lineTo(-4 * dpr, -4 * dpr); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  // the points: the start a green disc, the end a flag, the ones between numbered; the one being dragged under the finger
  plan.wps.forEach((id, i) => {
    const drag = plan.drag?.kind === 'wp' && plan.drag.i === i && plan.drag.moved ? plan.drag : null;
    const n = byNode.get(id), x = drag ? drag.x : n.x, y = drag ? drag.y : n.y, first = i === 0, last = i === plan.wps.length - 1 && i > 0;
    const back = last && id === plan.wps[0];
    if (back && !drag) return;   // (a loop back to the start: the start's own marker)
    ctx.fillStyle = first ? '#2fa75a' : last ? '#1d1d1c' : '#ffffff'; ctx.strokeStyle = first || last ? '#ffffff' : accent; ctx.lineWidth = 2.5 * dpr;
    ctx.beginPath(); ctx.arc(x, y, 9 * dpr, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = first || last ? '#ffffff' : '#1d1d1c'; ctx.font = `700 ${10 * dpr}px system-ui`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(first ? 'S' : last ? 'F' : String(i), x, y + .5 * dpr); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  });
  if (plan.drag?.kind === 'line' && plan.drag.moved) {
    ctx.fillStyle = '#ffffff'; ctx.strokeStyle = accent; ctx.lineWidth = 2.5 * dpr;
    ctx.beginPath(); ctx.arc(plan.drag.x, plan.drag.y, 8 * dpr, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  $('planFit').hidden = plan.view.k === 1 && !plan.view.tx && !plan.view.ty;
  $('planSub').textContent = !plan.wps.length ? 'Tap the map where you want to start.'
    : plan.wps.length === 1 ? 'Now tap where to go — the route follows the roads.'
    : 'Tap to add more · drag a point or the line to change it · double-tap a point to remove it';
  $('planLoop').disabled = plan.wps.length < 2 || plan.wps.at(-1) === plan.wps[0];
  $('planReverse').disabled = plan.wps.length < 2;
  $('planUndo').disabled = !plan.hist.length;
  $('planClear').disabled = !plan.wps.length;
  renderPlanFacts();
}
function renderPlanFacts() {
  const keys = plan.keys, prof = $('planProfile');
  if (!keys.length) { $('planFacts').innerHTML = ''; $('planSave').disabled = true; prof.hidden = true; return; }
  const r = makePathRoute(plan.net, { id: 'plan', name: 'plan', path: keys });
  const sim = planRide(r, 0, { mode: 'dist', value: r.lapM }, { watts: planWatts(), params: session.physicsParams(), pointToPoint: false, stopAtEnd: false });
  const loop = planCloses(plan.net, keys);
  $('planFacts').innerHTML = `<span><b>${fmtDist(r.lapM, 1)}</b> ${distUnit()}</span><span><b>${fmtElev(r.lapClimbM).toLocaleString()}</b> ${elevUnit()} climb</span>` +
    `<span><b>~${fmtPlanTime(sim.timeS)}</b> at ${planWatts()} W</span><span>${loop ? 'Loop' : 'One way'}</span>`;
  $('planSave').disabled = false;
  prof.hidden = false;
  requestAnimationFrame(() => {
    const v = r.netRide.eleRange(0, r.lapM);
    drawProfile(prof, r, 0, { metric: !imperial(), span: [0, r.lapM], eleRange: [v.minEle, v.maxEle] });
  });
}

// ---------- the pointer: tap to add, drag a point or the line, drag the map to pan, wheel / pinch to zoom ----------
const at = (e) => { const r = $('planMap').getBoundingClientRect(), d = plan.layout?.dpr || 1; return { x: (e.clientX - r.left) * d, y: (e.clientY - r.top) * d }; };
function nearestNode(x, y, maxPx = 40) {
  let best = null;
  for (const n of plan.layout.nodes) { const dd = Math.hypot(n.x - x, n.y - y); if (!best || dd < best.d) best = { id: n.nd.id, d: dd }; }
  return best && best.d <= maxPx * plan.layout.dpr ? best.id : null;
}
const pointers = new Map();
let lastTap = { t: 0, i: -1 };
$('planMap').addEventListener('pointerdown', (e) => {
  if (!plan.layout) return;
  $('planMap').setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pointers.size === 2) { const [a, b] = [...pointers.values()]; plan.drag = { kind: 'pinch', d0: Math.hypot(a.x - b.x, a.y - b.y), k0: plan.view.k }; return; }
  const p = at(e), d = plan.layout.dpr;
  const wi = plan.wps.findIndex((id) => { const n = plan.layout.byNode.get(id); return Math.hypot(n.x - p.x, n.y - p.y) < 14 * d; });
  if (wi >= 0) { plan.drag = { kind: 'wp', i: wi, x0: p.x, y0: p.y, x: p.x, y: p.y, moved: false }; return; }
  // on the route's line: dragging it puts a new point between the two it runs between
  let leg = -1, kOff = 0;
  for (let i = 0; i < plan.legs.length && leg < 0; i++) for (const k of plan.legs[i].keys) if (segDist(keyPts(k), p.x, p.y) < 10 * d) { leg = i; break; }
  void kOff;
  plan.drag = leg >= 0 ? { kind: 'line', leg, x0: p.x, y0: p.y, x: p.x, y: p.y, moved: false } : { kind: 'pan', x0: p.x, y0: p.y, tx0: plan.view.tx, ty0: plan.view.ty, moved: false };
});
$('planMap').addEventListener('pointermove', (e) => {
  if (!plan.drag || !pointers.has(e.pointerId)) return;
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  const D = plan.drag;
  if (D.kind === 'pinch') { const [a, b] = [...pointers.values()]; zoomAt(Math.max(1, Math.min(12, D.k0 * Math.hypot(a.x - b.x, a.y - b.y) / D.d0)) / plan.view.k, (a.x + b.x) / 2, (a.y + b.y) / 2); return; }
  const p = at(e), d = plan.layout.dpr;
  if (!D.moved && Math.hypot(p.x - D.x0, p.y - D.y0) < 6 * d) return;
  D.moved = true; D.x = p.x; D.y = p.y;
  if (D.kind === 'pan') { plan.view.tx = D.tx0 + (p.x - D.x0) / d; plan.view.ty = D.ty0 + (p.y - D.y0) / d; }
  renderPlanner();
});
const endPointer = (e) => {
  pointers.delete(e.pointerId);
  const D = plan.drag;
  if (!D) return;
  if (D.kind === 'pinch') { if (!pointers.size) plan.drag = null; return; }
  plan.drag = null;
  if (D.kind === 'wp' && D.moved) {
    const id = nearestNode(D.x, D.y, 60);
    if (id && id !== plan.wps[D.i]) change(() => { const wasLoop = plan.wps.length > 1 && plan.wps.at(-1) === plan.wps[0]; plan.wps[D.i] = id; if (wasLoop && D.i === 0) plan.wps[plan.wps.length - 1] = id; });
    else renderPlanner();
    return;
  }
  if (D.kind === 'line' && D.moved) {
    const id = nearestNode(D.x, D.y, 60);
    if (id) change(() => plan.wps.splice(D.leg + 1, 0, id)); else renderPlanner();
    return;
  }
  if (D.moved) { renderPlanner(); return; }
  // a tap: on a point twice quickly removes it; elsewhere adds a point at the nearest junction
  if (D.kind === 'wp') {
    const now = performance.now();
    if (lastTap.i === D.i && now - lastTap.t < 400) { lastTap = { t: 0, i: -1 }; change(() => plan.wps.splice(D.i, 1)); return; }
    lastTap = { t: now, i: D.i };
    return;
  }
  const id = nearestNode(D.x0, D.y0);
  if (id && id !== plan.wps.at(-1)) change(() => plan.wps.push(id));
};
$('planMap').addEventListener('pointerup', endPointer);
$('planMap').addEventListener('pointercancel', (e) => { pointers.delete(e.pointerId); plan.drag = null; renderPlanner(); });
function zoomAt(f, clientX, clientY) {
  const r = $('planMap').getBoundingClientRect(), k = Math.max(1, Math.min(12, plan.view.k * f)), g = k / plan.view.k;
  const cx = clientX - r.left - r.width / 2, cy = clientY - r.top - r.height / 2;
  plan.view.tx = cx - (cx - plan.view.tx) * g; plan.view.ty = cy - (cy - plan.view.ty) * g; plan.view.k = k;
  if (k === 1) { plan.view.tx = 0; plan.view.ty = 0; }
  renderPlanner();
}
$('planMap').addEventListener('wheel', (e) => { e.preventDefault(); zoomAt(Math.exp(-e.deltaY * .0015), e.clientX, e.clientY); }, { passive: false });

async function savePlan() {
  if (!plan.keys.length) return;
  const cityName = (plan.item.name || '').split(' · ')[0];
  const name = $('planName').value.trim() || `My route ${(settings.netRoutes || []).length + 1}`;
  const id = `mynet-${Date.now().toString(36)}`;
  settings.netRoutes = [...(settings.netRoutes || []), { id, network: plan.item.network, name, keys: idsToKeys(plan.net, plan.keys), created: Date.now() }];
  saveSettings(settings);
  log('app', `Saved your route: ${cityName} · ${name}`, 'ok');
  resetRouteList();   // rebuild the list with it
  await refreshRouteList(id);
  if ($('cityDlg').open) { city.sel = id; city.seg = null; renderCity(); }
}

export { plan, openPlanner };
