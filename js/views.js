// Canvas views: route elevation profile, route trace, workout chart.
import { zoneColor, segIntensity } from './workout.js';
import { SPAN_M, AHEAD_M, ARROW_SCALE, metresPerDeg, projectLine, makeView, toPx, visibleRuns, easeLean, aheadIndex } from './minimap-view.js';
import { placeLandmarks } from './city-routes.js';

// Theme colours come from the CSS tokens, so charts follow light / dark mode.
const tok = (name, fallback) => getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;

function setup(canvas) {
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  return { ctx, w, h };
}

export function gradeColor(g) {
  if (g < -2) return '#3b8beb';
  if (g < 2) return '#3ccf7a';
  if (g < 5) return '#c9d84a';
  if (g < 8) return '#f2c14e';
  if (g < 11) return '#ff7a1a';
  return '#ff4d4d';
}

/**
 * Elevation profile with ridden part highlighted and a position marker.
 * selection [a, b] (route metres): the stretch a ride covers — bright, the rest dimmed (the route
 * selector). finishAt: route metres of a chequered finish line, labelled endLabel. ticks: route metres of named stops. Returns the layout, so a pointer
 * x can be turned back into route metres (profileDistAt).
 */
export function drawProfile(canvas, route, pos, { metric = false, compact = false, ahead = 805, span = null, selection = null, finishAt = null, ticks = null, endLabel = null, eleRange = null, bands = null, inset = 0 } = {}) {
  const { ctx, w, h } = setup(canvas);
  if (!route) return null;
  // compact: the ride-screen strip — no axis labels, the stretch just ahead is brightest.
  const padL = compact ? inset : 40, padB = compact ? 0 : 18, padT = compact ? 10 : 8, padR = compact ? inset : 8;   // (inset: a phone's strip, so the dot and the finish flag aren't cut by the screen's edge)
  const pw = w - padL - padR, ph = h - padT - padB;
  // eleRange [min, max]: the height scale of the stretch drawn (a network path's, js/network.js profileView),
  // else the whole route's
  const [minEle, maxEle] = eleRange || [route.minEle, route.maxEle];
  const range = Math.max(20, maxEle - minEle);
  const lo = minEle - range * 0.08, hi = maxEle + range * 0.12;
  // span [from, to]: draw just that stretch (a point-to-point ride that ends at the finish: one leg)
  const [from, to] = span || [0, route.total];
  const X = (d) => padL + ((d - from) / (to - from)) * pw;
  const Y = (e) => padT + ph - ((e - lo) / (hi - lo)) * ph;

  const light = document.documentElement.dataset.theme === 'light';
  // ([menu review, 11 Dec] bands: the timed segments on this stretch — [{ from, to, kind: 'climb' | 'sprint', name,
  //  state: 'done' | 'pb' | null }]: a climb orange, a sprint blue, a done one with a tick, a PB gold)
  // ([13 Dec] owner: "segments should be a bar at the bottom, not shaded over the whole elevation profile" — bars along the
  //  profile's foot, drawn after it; overlapping segments stacked in lanes, the longest at the bottom)
  const BAND = { climb: '#f08a3c', sprint: '#3c9df0' };
  const shownBands = (bands || []).filter((b) => b.to > from && b.from < to);
  const lanes = [];
  for (const b of [...shownBands].sort((a, c) => (c.to - c.from) - (a.to - a.from))) {
    let k = lanes.findIndex((L) => L.every((o) => o.to <= b.from || o.from >= b.to));
    if (k < 0) { lanes.push([]); k = lanes.length - 1; }
    lanes[k].push(b); b._lane = k;
  }
  ctx.globalAlpha = 1;
  // Filled profile, coloured by grade, in ~100 columns
  const i0 = Math.max(0, Math.floor(from / 10)), i1 = Math.min(route.dist.length - 1, Math.ceil(to / 10));
  const step = Math.max(1, Math.floor((i1 - i0) / Math.max(60, pw / 3)));
  for (let i = i0; i < i1; i += step) {
    const j = Math.min(i1, i + step);
    const g = (route.ele[j] - route.ele[i]) / Math.max(1, route.dist[j] - route.dist[i]) * 100;
    ctx.fillStyle = gradeColor(g);
    ctx.globalAlpha = selection
      ? (route.dist[j] > selection[0] && route.dist[i] < selection[1] ? 0.95 : light ? 0.28 : 0.18)
      : compact
      ? (route.dist[j] <= pos ? 0.45 : route.dist[i] <= pos + ahead ? 1 : light ? 0.5 : 0.3)
      : (route.dist[j] <= pos ? 0.95 : light ? 0.7 : 0.35);
    ctx.beginPath();
    ctx.moveTo(X(route.dist[i]), Y(lo));
    ctx.lineTo(X(route.dist[i]), Y(route.ele[i]));
    ctx.lineTo(X(route.dist[j]), Y(route.ele[j]));
    ctx.lineTo(X(route.dist[j]), Y(lo));
    ctx.closePath();
    ctx.fill();
  }
  ctx.globalAlpha = 1;
  const layout = { from, to, padL, pw, w, h };

  const barH = compact ? 3 : 4, labelled = [];
  for (const b of shownBands) {
    const x0 = X(Math.max(from, b.from)), x1 = X(Math.min(to, b.to)), y = Y(lo) - (b._lane + 1) * (barH + 1);
    ctx.fillStyle = tok('--panel', light ? '#ffffff' : '#1b1b19');   // a backing, so a bar reads over any grade colour
    ctx.fillRect(x0 - 1, y - 1, Math.max(2, x1 - x0) + 2, barH + 2);
    ctx.fillStyle = b.state === 'pb' ? '#e8b923' : BAND[b.kind] || BAND.climb;
    ctx.globalAlpha = b.state ? .75 : 1;
    ctx.fillRect(x0, y, Math.max(2, x1 - x0), barH);
    ctx.globalAlpha = 1;
    if (!compact && x1 - x0 > 30) {
      // its name just above the top lane, where it doesn't run into another's
      ctx.font = '600 10px -apple-system, sans-serif';
      const t = `${b.state ? '✓ ' : ''}${b.name || ''}`, tw = ctx.measureText(t).width, tx = Math.min(x0 + 2, w - tw - 2);
      const ty = Y(lo) - lanes.length * (barH + 1) - 3;
      if (tw < x1 - x0 + 20 && !labelled.some(([a, z]) => tx < z + 6 && tx + tw > a - 6)) {
        ctx.fillStyle = tok('--ink', '#ece9e1'); ctx.fillText(t, tx, ty); labelled.push([tx, tx + tw]);
      }
    }
  }
  // named stops: small ticks on the baseline
  if (ticks?.length) {
    ctx.fillStyle = tok('--ink-2', '#c2c0b6');
    for (const t of ticks) if (t >= from && t <= to) ctx.fillRect(Math.round(X(t)) - 1, Y(lo) - 5, 2, 5);
  }
  // the end of the planned ride: a chequered finish line
  if (finishAt != null && finishAt > from && finishAt <= to) {
    const ex = X(finishAt);
    const top = padT, bot = Y(lo);
    ctx.strokeStyle = tok('--ink', '#ece9e1'); ctx.lineWidth = 1; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(ex, top + 12); ctx.lineTo(ex, bot); ctx.stroke(); ctx.setLineDash([]);
    for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) {
      ctx.fillStyle = (r + c) % 2 ? '#16181c' : '#f4f4f0';
      ctx.fillRect(ex + c * 3, top + r * 3 + 2, 3, 3);
    }
    if (endLabel && !compact) {
      ctx.font = '600 11px -apple-system, sans-serif';
      ctx.fillStyle = tok('--ink', '#ece9e1');
      const tw = ctx.measureText(endLabel).width;
      ctx.textAlign = ex + 16 + tw > w ? 'right' : 'left';
      ctx.fillText(endLabel, ctx.textAlign === 'right' ? ex - 4 : ex + 16, top + 9);
      ctx.textAlign = 'left';
    }
  }

  if (compact) { drawMarker(); return layout; }
  // Axis labels
  ctx.fillStyle = tok('--muted', '#a8a69d');
  ctx.font = '11px -apple-system, sans-serif';
  const eu = metric ? 1 : 3.28084;
  ctx.textAlign = 'right';
  ctx.fillText(`${Math.round(maxEle * eu)}`, padL - 6, Y(maxEle) + 4);
  ctx.fillText(`${Math.round(minEle * eu)}`, padL - 6, Y(minEle) + 4);
  ctx.textAlign = 'left';
  const du = metric ? 1000 : 1609.344;
  const totalU = (to - from) / du;
  const tick = totalU > 40 ? 10 : totalU > 15 ? 5 : totalU > 6 ? 2 : 1;
  for (let k = tick; k < totalU; k += tick) {
    const x = X(from + k * du);
    ctx.fillText(`${k}`, x - 3, h - 4);
  }
  ctx.fillText(metric ? 'km' : 'mi', padL, h - 4);
  drawMarker();
  return layout;

  function drawMarker() {
    const at = Math.max(from, Math.min(pos, to));
    const i = Math.min(route.dist.length - 1, Math.round(at / 10));
    const mx = X(at), my = Y(route.ele[i]);
    const ink = tok('--ink', '#ece9e1');
    ctx.strokeStyle = ink;
    ctx.lineWidth = compact ? 2 : 1;
    ctx.beginPath(); ctx.moveTo(mx, compact ? my : padT); ctx.lineTo(mx, Y(lo)); ctx.stroke();
    ctx.fillStyle = ink;
    ctx.strokeStyle = tok('--bg', '#262624');
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(mx, my, compact ? 7 : 5, 0, Math.PI * 2); ctx.fill();
    if (compact) ctx.stroke();
  }
}

/** Route metres under a pointer x (CSS px) on a profile drawn with this layout. */
export function profileDistAt(layout, x) {
  if (!layout) return 0;
  const f = Math.max(0, Math.min(1, (x - layout.padL) / layout.pw));
  return layout.from + f * (layout.to - layout.from);
}

/** Bird's-eye route outline with a position dot. section [a, b] (route metres, may run past the end
 *  and wrap): the stretch a planned ride covers, drawn in the accent, with a finish dot at b. */
export function drawTrace(canvas, route, pos, { markerOnly = false, section = null } = {}) {
  const { ctx, w, h } = setup(canvas);
  if (!route) return;
  const lat0 = (Math.min(...route.lat) + Math.max(...route.lat)) / 2;
  const kx = Math.cos((lat0 * Math.PI) / 180);
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (let i = 0; i < route.lat.length; i++) {
    const x = route.lon[i] * kx, y = route.lat[i];
    minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y);
  }
  const pad = 10;
  const s = Math.min((w - pad * 2) / (maxX - minX || 1e-9), (h - pad * 2) / (maxY - minY || 1e-9));
  const ox = (w - (maxX - minX) * s) / 2, oy = (h - (maxY - minY) * s) / 2;
  const P = (i) => [ox + (route.lon[i] * kx - minX) * s, h - (oy + (route.lat[i] - minY) * s)];
  const cut = Math.min(route.lat.length - 1, Math.round(pos / 10));
  const path = (from, to, color, width) => {
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.beginPath();
    const cuts = cutsOf(route) || []; let was = from;
    for (let i = from; i <= to; i += 2) { const [x, y] = P(i); i === from || cuts.some((c) => c > was && c <= i) ? ctx.moveTo(x, y) : ctx.lineTo(x, y); was = i; }
    const [x, y] = P(to); ctx.lineTo(x, y);
    ctx.stroke();
  };
  path(0, route.lat.length - 1, tok('--muted', '#a8a69d'), 2.5);
  if (cut > 0 && !markerOnly) path(0, cut, tok('--accent', '#7aa9f5'), 3);
  const last = route.lat.length - 1;
  if (section) {
    // a long ride can turn and come back, or lap: draw each pass (the way back retraces the way out)
    const total = route.total || last * 10;
    let a = section[0], left = Math.min(section[1] - section[0], total * 3);
    while (left > 0) {
      let x0 = ((a % total) + total) % total; if (total - x0 < 1e-6) x0 = 0;   // ([1.5.0] a lap's end in floating point: 995.99999… had made a run of 1e-13 m, the loop all but endless)
      const run = Math.min(left, total - x0);
      const i0 = Math.round(x0 / 10), i1 = Math.min(last, Math.round((x0 + run) / 10));
      if (i1 > i0) path(i0, i1, tok('--accent', '#7aa9f5'), 3.5);
      a += run; left -= run;
    }
    const e = Math.min(last, Math.round((((section[1] % total) + total) % total) / 10));
    const [ex, ey] = P(e);
    ctx.fillStyle = tok('--ink', '#ece9e1'); ctx.strokeStyle = tok('--inset', '#20201f'); ctx.lineWidth = 2;
    ctx.beginPath(); ctx.rect(ex - 4, ey - 4, 8, 8); ctx.fill(); ctx.stroke();
  }
  const [x, y] = P(cut);
  ctx.fillStyle = tok('--accent', '#7aa9f5'); ctx.beginPath(); ctx.arc(x, y, 5, 0, Math.PI * 2); ctx.fill();
}

/**
 * Ride-screen minimap: north-up route outline with the current leg's progress, the rider (an arrow
 * pointing the way they're riding) and the pacer. mode 'follow' (the default since 18 Nov) shows about `spanM`
 * metres across, centred a little ahead of the rider and following them (js/minimap-view.js); 'course' fits the
 * whole route. Lines are projected once (cached per route) and only the chunks in view are drawn.
 */
/** The first sample of each piece after a cut (js/route-cuts.js), or null. */
const cutsOf = (route) => route.pieces?.slice(1).map((p) => Math.round(p.at / 10)) || null;
const mapCache = new WeakMap();
function mapPoints(route) {
  let m = mapCache.get(route);
  if (m && m.ver === route.netRide?.version && m.lat === route.lat) return m;   // a network route's path changes as you choose turns
  let lat0 = 0;
  for (let i = 0; i < route.lat.length; i++) lat0 += route.lat[i];
  lat0 /= route.lat.length;
  const { kx, ky } = metresPerDeg(lat0);
  const L = projectLine(route.lat, route.lon, kx, ky), n = route.lat.length;
  // On a mirrored there-and-back route the return leg retraces the outbound one, so only one leg is outlined.
  const outlineEnd = route.mirrored && route.turnIdx ? route.turnIdx : n - 1;
  m = { L, outlineEnd, ver: route.netRide?.version, lat: route.lat, cuts: cutsOf(route) };
  mapCache.set(route, m);
  return m;
}

// Each minimap canvas's eased lean ahead (js/minimap-view.js easeLean).
const leans = new WeakMap();
const leanOf = (canvas) => { let s = leans.get(canvas); if (!s) leans.set(canvas, (s = { dx: 0, dy: 0, t: null })); return s; };

// Adds the visible runs of a projected line (from…to) to a path, a vertex every `step` points.
function addRuns(path, v, L, from, to, step, cuts = null) {
  if (cuts?.length) {   // (highlights: no line across a cut)
    let a = from; for (const c of [...cuts, to + 1]) { const b = Math.min(to, c - 1); if (b > a) addRuns(path, v, L, a, b, step); a = Math.max(a, c); if (a >= to) break; }
    return;
  }
  const { x, y } = L, ox = v.w / 2 - v.cx * v.s, oy = v.h / 2 + v.cy * v.s, s = v.s;
  for (const [a, b] of visibleRuns(L, v, from, to)) {
    path.moveTo(ox + x[a] * s, oy - y[a] * s);
    for (let i = a + step; i < b; i += step) path.lineTo(ox + x[i] * s, oy - y[i] * s);
    path.lineTo(ox + x[b] * s, oy - y[b] * s);
  }
}
function strokePath(ctx, path, color, width, dash = null) {
  ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  if (dash) ctx.setLineDash(dash);
  ctx.stroke(path);
  if (dash) ctx.setLineDash([]);
}
// The rider: an arrow along the way they're riding (half the size it was, 18 Nov).
function riderArrow(ctx, x, y, ang, fill) {
  ctx.save();
  ctx.translate(x, y); ctx.rotate(ang); ctx.scale(ARROW_SCALE, ARROW_SCALE);
  ctx.fillStyle = fill; ctx.strokeStyle = '#fff'; ctx.lineWidth = 2.5; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(12, 0); ctx.lineTo(-7, 8); ctx.lineTo(-3, 0); ctx.lineTo(-7, -8); ctx.closePath();
  ctx.stroke(); ctx.fill();
  ctx.restore();
}

export function drawMinimap(canvas, route, pos, { mode = 'course', pacerPos = null, others = null, spanM = SPAN_M, now = null } = {}) {
  const { ctx, w, h } = setup(canvas);
  if (!route || !route.lat?.length) return;
  const m = mapPoints(route), L = m.L, n = L.x.length;
  const idx = (d) => Math.max(0, Math.min(n - 1, Math.round(d / 10)));
  const cut = idx(pos);
  let off = null;
  if (mode === 'follow') {
    let j = aheadIndex(cut, n, AHEAD_M, !!route.closed);
    if (m.cuts) { const next = m.cuts.find((c) => c > cut); if (next != null) j = Math.min(j < cut ? n - 1 : j, next - 1); }   // (it doesn't lean across a cut)
    off = easeLean(leanOf(canvas), L.x[j] - L.x[cut], L.y[j] - L.y[cut], now);
  }
  const v = makeView(w, h, { mode, rx: L.x[cut], ry: L.y[cut], off, spanM, bounds: L });
  const P = (i) => toPx(v, L.x[i], L.y[i]);
  // A vertex every ~1.5 px is plenty.
  const step = Math.max(1, Math.floor(1.5 / (10 * v.s)));
  const ink = tok('--ink', '#ece9e1'), bg = tok('--bg', '#262624'), accent = tok('--accent', '#7aa9f5');
  const light = document.documentElement.dataset.theme === 'light';

  // Outline (with a soft casing so it reads over the glass), then this leg's ridden part.
  const outline = new Path2D();
  addRuns(outline, v, L, 0, m.outlineEnd, step, m.cuts);
  strokePath(ctx, outline, light ? 'rgba(255,255,255,.75)' : 'rgba(0,0,0,.35)', 6);
  strokePath(ctx, outline, tok('--hud-muted', '#a8a69d'), 3);
  const turn = route.turnIdx || 0;
  const legStart = turn && cut > turn ? turn : 0;
  const ridden = new Path2D();
  addRuns(ridden, v, L, legStart, cut, step, m.cuts);
  strokePath(ctx, ridden, accent, 4);

  // Start / turnaround marks
  const mark = (i, fill) => {
    const [x, y] = P(i);
    if (x < -8 || y < -8 || x > w + 8 || y > h + 8) return;
    ctx.fillStyle = fill; ctx.strokeStyle = bg; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.rect(x - 3.5, y - 3.5, 7, 7); ctx.fill(); ctx.stroke();
  };
  mark(0, ink);
  if (turn && route.mirrored) mark(turn, tok('--hud-muted', '#a8a69d'));

  // [features, 12 Dec] a race's field: a small dot each, in its kit's colour
  if (others?.length) {
    ctx.strokeStyle = '#1d1d1c'; ctx.lineWidth = 1;
    for (const o of others) { const [x, y] = P(idx(o.pos)); ctx.fillStyle = o.color || '#ddd'; ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  }
  // Pacer: a yellow dot
  if (pacerPos != null) {
    const [x, y] = P(idx(pacerPos));
    ctx.fillStyle = '#f5c400'; ctx.strokeStyle = '#1d1d1c'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(x, y, 4.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }

  // Rider: sampled within the current leg so the U-turn doesn't flip it.
  const legEnd = turn && cut <= turn ? turn : n - 1;
  let a = Math.max(legStart, cut - 2), b = Math.min(legEnd, cut + 2);
  for (const c of m.cuts || []) { if (c <= cut) a = Math.max(a, c); else b = Math.min(b, c - 1); }
  const ang = b > a ? Math.atan2(-(L.y[b] - L.y[a]), L.x[b] - L.x[a]) : -Math.PI / 2;
  const [rx, ry] = P(cut);
  riderArrow(ctx, rx, ry, ang, accent);
}

// A network's lines projected once (per edgeLines array, built once per network), and its path route per version.
const netCache = new WeakMap(), pathCache = new WeakMap();
function netPoints(lines) {
  let c = netCache.get(lines);
  if (c) return c;
  let lat0 = 0, nn = 0;
  for (const Ln of lines) for (let i = 0; i < Ln.lat.length; i += 5) { lat0 += Ln.lat[i]; nn++; }
  const { kx, ky } = metresPerDeg(lat0 / (nn || 1));
  const ls = lines.map((Ln) => projectLine(Ln.lat, Ln.lon, kx, ky));
  const bounds = { minX: Infinity, minY: Infinity, maxX: -Infinity, maxY: -Infinity };
  for (const P of ls) {
    bounds.minX = Math.min(bounds.minX, P.minX); bounds.minY = Math.min(bounds.minY, P.minY);
    bounds.maxX = Math.max(bounds.maxX, P.maxX); bounds.maxY = Math.max(bounds.maxY, P.maxY);
  }
  c = { kx, ky, ls, bounds };
  netCache.set(lines, c);
  return c;
}
function pathPoints(ride, r, kx, ky) {
  let c = pathCache.get(ride);
  if (!c || c.lat !== r.lat || c.ver !== ride.version || c.kx !== kx) {
    c = { L: projectLine(r.lat, r.lon, kx, ky), lat: r.lat, ver: ride.version, kx };
    pathCache.set(ride, c);
  }
  return c.L;
}

/**
 * Ride-screen minimap for a network route (js/network.js): every rideable segment faint, the path ahead
 * bold, the next junction's ways on (when `up` is given: NetRide.upcoming) with the chosen one bright,
 * the rider's arrow and the pacer. mode 'follow' shows about `spanM` across, following the rider a little
 * behind centre (js/minimap-view.js); 'course' fits the whole network. Only the chunks in view are drawn.
 */
export function drawNetworkMinimap(canvas, ride, p, { mode = 'course', pacerPos = null, others = null, spanM = SPAN_M, up = null, aheadTo = null, now = null } = {}) {
  const { ctx, w, h } = setup(canvas);
  const r = ride.route, N = netPoints(ride.edgeLines()), { kx, ky } = N;
  const R = pathPoints(ride, r, kx, ky), n = R.x.length;
  const ci = Math.max(0, Math.min(n - 1, Math.round(p / 10)));
  let off = null;
  if (mode === 'follow') {
    const j = aheadIndex(ci, n, AHEAD_M);
    off = easeLean(leanOf(canvas), R.x[j] - R.x[ci], R.y[j] - R.y[ci], now);
  }
  const v = makeView(w, h, { mode, rx: R.x[ci], ry: R.y[ci], off, spanM, bounds: N.bounds });
  const X = (lon) => v.w / 2 + (lon * kx - v.cx) * v.s, Y = (lat) => v.h / 2 - (lat * ky - v.cy) * v.s;
  const step = Math.max(1, Math.floor(1.5 / (10 * v.s)));
  const accent = tok('--accent', '#7aa9f5'), ink = tok('--ink', '#ece9e1'), bg = tok('--bg', '#262624');
  const light = document.documentElement.dataset.theme === 'light';
  const casing = light ? 'rgba(255,255,255,.75)' : 'rgba(0,0,0,.35)';
  // the network, faint: one path of every segment's part in view
  const faint = new Path2D();
  for (const Ln of N.ls) addRuns(faint, v, Ln, 0, Ln.x.length - 1, step);
  strokePath(ctx, faint, casing, 5);
  strokePath(ctx, faint, tok('--hud-muted', '#a8a69d'), 2.5);
  // the path ahead, bold
  const end = Math.max(ci, Math.min(n - 1, Math.round((aheadTo ?? p + 3000) / 10)));
  const ahead = new Path2D();
  addRuns(ahead, v, R, ci, end, step);
  strokePath(ctx, ahead, casing, 7);
  strokePath(ctx, ahead, accent, 4);
  // the next junction: each way on, the chosen one bright (a stub is ~20 points: drawn whole)
  if (up) {
    up.options.forEach((o, j) => {
      const st = ride.stub(o.t, 220), last = st.lat.length - 1;
      if (last < 1) return;
      const sp = new Path2D();
      sp.moveTo(X(st.lon[0]), Y(st.lat[0]));
      for (let i = 1; i <= last; i++) sp.lineTo(X(st.lon[i]), Y(st.lat[i]));
      if (j === up.selected) strokePath(ctx, sp, ink, 5);
      else strokePath(ctx, sp, ink, 2.5, [3, 3]);
    });
    const x = X(up.node.lon), y = Y(up.node.lat);
    ctx.fillStyle = ink; ctx.strokeStyle = bg; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  // [features, 12 Dec] a race's field (path metres): a small dot each, in its kit's colour
  if (others?.length) {
    ctx.strokeStyle = '#1d1d1c'; ctx.lineWidth = 1;
    for (const o of others) { const j = Math.max(0, Math.min(n - 1, Math.round(o.pos / 10))); const [x, y] = toPx(v, R.x[j], R.y[j]); ctx.fillStyle = o.color || '#ddd'; ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  }
  // pacer (a path metre, or {lat, lon}: where it is on its own way)
  if (pacerPos != null) {
    let x, y;
    if (typeof pacerPos === 'object') { x = X(pacerPos.lon); y = Y(pacerPos.lat); }
    else { const j = Math.max(0, Math.min(n - 1, Math.round(pacerPos / 10))); [x, y] = toPx(v, R.x[j], R.y[j]); }
    ctx.fillStyle = '#f5c400'; ctx.strokeStyle = '#1d1d1c'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(x, y, 4.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  // rider arrow along the path
  const a = Math.max(0, ci - 2), b = Math.min(n - 1, ci + 2);
  const ang = Math.atan2(-(R.y[b] - R.y[a]), R.x[b] - R.x[a]);
  const [rx, ry] = toPx(v, R.x[ci], R.y[ci]);
  riderArrow(ctx, rx, ry, ang, accent);
}

/**
 * A city's network map (the city card's thumbnail and its panel, js/app.js): rivers, every segment faint, the
 * ones the goal filter lights a little brighter, the selected route bold with an arrow on each step, the tapped
 * segment outlined and the junctions as dots. lines: [{ id, lat, lon }] (js/network.js edgeLines); rivers:
 * [{ widthM, path: [[lat, lon], …] }] (or waterAreas: [{rings: [[[lat, lon], …], …]}], a city's baked banks, F101);
 * labels: [{text, lat, lon, kind: river|area|place, angle?}] (not on a thumbnail); lit: Set of edge ids (null: all); route: traversal keys ("e12+") drawn
 * bold; marked: an edge id (the tapped segment); focus: an edge id (keyboard); landmarks: the map's landmarks
 * (PLAN 7.9: a marker each, a label up to landmarkRank as a leader-line callout where it fits, 7.9b; null: none; never on a thumbnail). Returns the
 * lines in CSS px ({ id, pts }) for hit testing (js/city-routes.js nearestLine), with .landmarks: the markers placed.
 */
export function drawCityMap(canvas, { lines, rivers = [], waterAreas = null, labels = [], nodes = [], lit = null, route = null, marked = null, focus = null, thumb = false, landmarks = null, landmarkRank = 3, project, backdrop = null }) {
  const { ctx, w, h } = setup(canvas);
  if (!lines?.length || !w) return [];
  const small = !thumb && w < 520, k = small ? 0.7 : 1;   // a phone: thinner lines, smaller dots
  const { X, Y, scale } = project(lines, w, h, thumb ? 8 : small ? 12 : 26);
  const light = document.documentElement.dataset.theme === 'light';
  // ([menu review, 11 Dec] backdrop: a map's painted aerial picture — Long Valley's, tools/longvalley/map_image.py —
  //  laid under the lines by its box [west, south, east, north]; the roads then white, the labels white on a dark halo)
  const onImg = !!(backdrop?.img?.complete && backdrop.img.naturalWidth);
  if (onImg) { const [bw, bs, be, bn] = backdrop.box; ctx.drawImage(backdrop.img, X(bw), Y(bn), X(be) - X(bw), Y(bs) - Y(bn)); }
  const accent = onImg ? '#ff6a2b' : tok('--accent', '#7aa9f5'), ink = onImg ? '#ffffff' : tok('--ink', '#ece9e1'), muted = onImg ? '#f4f1ea' : tok('--muted', '#a8a69d'), faint = onImg ? '#ffffff' : tok('--faint', '#62615c');
  const bg = onImg ? 'rgba(24,28,22,.78)' : tok('--inset', '#20201f'), water = tok('--map-water', light ? '#cfe0ea' : '#24343b');
  const stroke = (pts, color, width, dash = null) => {
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.setLineDash(dash || []);
    ctx.beginPath(); pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.stroke(); ctx.setLineDash([]);
  };
  // rivers: the baked outline when the city has one (F101: its banks and islands, filled even-odd), else the scenes'
  // river lines as wide as they are (a few px at least); under everything
  if (onImg) { /* (the picture has its own water) */ } else if (waterAreas?.length) {
    ctx.fillStyle = water;
    for (const wa of waterAreas) {
      ctx.beginPath();
      for (const ring of wa.rings) ring.forEach(([la, lo], i) => (i ? ctx.lineTo(X(lo), Y(la)) : ctx.moveTo(X(lo), Y(la))));
      ctx.fill('evenodd');
    }
  } else for (const r of rivers) stroke(r.path.map(([la, lo]) => [X(lo), Y(la)]), water, Math.max(thumb ? 3 : 5, (r.widthM || 200) * scale));
  const out = lines.map((L) => {
    const pts = [], n = L.lat.length, step = Math.max(1, Math.floor(n / 80));
    for (let i = 0; i < n; i += step) pts.push([X(L.lon[i]), Y(L.lat[i])]);
    pts.push([X(L.lon[n - 1]), Y(L.lat[n - 1])]);
    return { id: L.id, pts, minor: L.minor === 2, frame: !!L.frame };   // (frame: sizes the view, not drawn as a road)
  });
  const byId = new Map(out.map((L) => [L.id, L]));
  // the tapped segment: a soft halo under everything
  if (marked && byId.has(marked)) { ctx.globalAlpha = 0.3; stroke(byId.get(marked).pts, accent, 18 * k); ctx.globalAlpha = 1; }
  // the network: one faint style for every road, so nothing but the selected route (drawn below) reads as
  // highlighted (menu-simplify-test: the cards used to draw only main roads and trails, dark, and a goal brightened
  // its routes' roads — both looked like chosen routes). Side streets (L.minor 2) thinner, and not on a thumbnail;
  // `lit` (a goal's roads) no longer changes the look.
  void lit;
  if (thumb) {
    // a menu card: every road, one solid dark line (light mode; a mid grey on the dark theme, where dark wouldn't
    // show), stroked as one path so joins don't stack into dots
    ctx.strokeStyle = light ? '#555550' : muted; ctx.lineWidth = 1; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath();
    for (const L of out) if (!L.frame) L.pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.stroke();
  } else {
    // side streets thinner, then the rest; each kind stroked as one path, so joins don't stack into dots
    const tier = (minor, width, alpha) => {
      ctx.globalAlpha = alpha; ctx.strokeStyle = faint; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.beginPath();
      for (const L of out) if (!L.frame && L.minor === minor) L.pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
      ctx.stroke(); ctx.globalAlpha = 1;
    };
    if (onImg) {
      // ([map picture, 11 Dec, owner: "Make the roads stand out more"] on the painted map: every road a cream line on a
      //  dark casing, side ways thinner — a road map's look, not a faint white thread)
      const road = (minor, casing, fill) => {
        for (const [color, width, alpha] of [['#2a2a26', casing, .55], ['#fff8e6', fill, 1]]) {
          ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
          ctx.beginPath();
          for (const L of out) if (!L.frame && L.minor === minor) L.pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
      };
      road(true, 3.2 * k, 1.6 * k);
      road(false, 4.6 * k, 2.6 * k);
    } else {
      tier(true, 1 * k, 0.5);
      tier(false, 1.5 * k, 0.8);
    }
  }
  // landmarks (PLAN 7.9): a dot in its kind's colour, ringed (the T's stations: a square), under the map's labels;
  // their own short labels where they fit, over the network, under the route's highlight (taps go to the lines
  // first: js/app.js). Rank 3 (the T's stations, the ones beside another) only once zoomed in
  // ([map picture, 11 Dec, owner: "Same treatment for the names for legibility"] on the painted map the names bolder and a
  //  size up, cream on a dark casing like the roads)
  const labelFont = (lb) => `${lb.kind === 'river' ? 'italic ' : ''}${onImg ? '700 ' : lb.kind === 'area' ? '600 ' : ''}${Math.round((lb.kind === 'river' ? 12 : lb.kind === 'area' ? 11.5 : 10.5) * (small ? .9 : 1) * (onImg ? 1.15 : 1))}px system-ui, sans-serif`;
  let placed = [];
  const color = { city: '#e8b04a', park: '#6cc06a', sport: '#4fb0a0', view: '#5fa6e8', culture: '#d98fd0', church: '#a58cf0', steel: '#e07a4f', transit: '#9aa3ad' };
  if (!thumb && landmarks?.length) {
    const r = small ? 4 : 5, fs = small ? 10 : 11, lh = fs + 3;
    // the map's own labels to keep clear of: a box each; a slanted one (the rivers) as a chain of small boxes along it
    const avoid = labels.flatMap((lb) => {
      ctx.font = labelFont(lb);
      const tw = ctx.measureText(lb.text).width, x = X(lb.lon), y = Y(lb.lat), hh = parseFloat(/(\d+(\.\d+)?)px/.exec(ctx.font)[1]) / 2 + 2;
      if (!lb.angle) return [[x - tw / 2 - 2, y - hh, x + tw / 2 + 2, y + hh]];
      const a = (lb.angle * Math.PI) / 180, m = Math.max(2, Math.ceil(tw / (hh * 2))), c = Math.cos(a), sn = Math.sin(a);
      return Array.from({ length: m + 1 }, (_, i) => { const t = -tw / 2 + (tw * i) / m; return [x + c * t - hh, y + sn * t - hh, x + c * t + hh, y + sn * t + hh]; });
    });
    ctx.font = `600 ${fs}px system-ui, sans-serif`;
    const shown = landmarks.filter((lm) => lm.rank <= (landmarkRank >= 3 ? 3 : 2));
    placed = placeLandmarks(shown, X, Y, { w, h, r, lh, maxRank: landmarkRank, measure: (t) => ctx.measureText(t).width, avoid, lines: out });
    for (const p of placed) {
      const tr = p.lm.kind === 'transit';
      ctx.fillStyle = color[p.lm.kind] || ink; ctx.strokeStyle = bg; ctx.lineWidth = 2;
      ctx.beginPath();
      if (tr) ctx.roundRect(p.x - r, p.y - r, r * 2, r * 2, 2); else ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = bg;
      if (tr) { ctx.font = `800 ${Math.round(r * 1.6)}px system-ui, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('T', p.x, p.y + .5); }
      else { ctx.beginPath(); ctx.arc(p.x, p.y, r * .38, 0, Math.PI * 2); ctx.fill(); }
    }
  }
  // labels (F101): the rivers along their banks, the areas at their segments, places; over the network, under the route
  // ([ride test 29 Nov, menus pass] two labels that would overlap — "Camillus Forest" over "Amboy" — the first kept,
  //  the other left out; rivers, set along their banks, always drawn)
  // ([map picture] on the painted map the names go over the route, so none is hidden under its line)
  const drawLabels = () => {
  const lbBoxes = [];
  if (!thumb) for (const lb of labels) {
    const river = lb.kind === 'river';
    if (!lb.angle) {
      ctx.font = labelFont(lb);
      const tw = ctx.measureText(lb.text).width, x = X(lb.lon), y = Y(lb.lat), hh = parseFloat(/(\d+(\.\d+)?)px/.exec(ctx.font)[1]) / 2 + 2;
      const b = [x - tw / 2 - 3, y - hh, x + tw / 2 + 3, y + hh];
      if (lbBoxes.some((o) => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1])) continue;
      lbBoxes.push(b);
    }
    ctx.save(); ctx.translate(X(lb.lon), Y(lb.lat)); if (lb.angle) ctx.rotate((lb.angle * Math.PI) / 180);
    ctx.font = labelFont(lb);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    if (onImg) { ctx.lineWidth = 4; ctx.strokeStyle = '#2a2a26'; ctx.globalAlpha = .8; ctx.strokeText(lb.text, 0, 0); ctx.globalAlpha = 1; ctx.fillStyle = '#fff8e6'; ctx.fillText(lb.text, 0, 0); ctx.restore(); continue; }
    ctx.lineWidth = 3; ctx.strokeStyle = river ? water : bg; ctx.globalAlpha = .85; ctx.strokeText(lb.text, 0, 0);
    ctx.globalAlpha = 1; ctx.fillStyle = river ? tok('--map-water-ink', light ? '#5d8199' : '#7fa3b5') : lb.kind === 'area' ? ink : muted;
    ctx.fillText(lb.text, 0, 0);
    ctx.restore();
  }
  };
  if (!onImg) drawLabels();
  if (placed.length) {
    ctx.font = `600 ${small ? 10 : 11}px system-ui, sans-serif`; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    // the leaders (PLAN 7.9b): a thin line from each callout to its dot in the dot's colour (not to be taken for a
    // street), haloed so it reads over the network
    const leads = placed.filter((p) => p.label?.leader);
    ctx.lineCap = 'round';
    ctx.strokeStyle = bg; ctx.lineWidth = 3; ctx.globalAlpha = .8; ctx.beginPath();
    for (const p of leads) { const [x1, y1, x2, y2] = p.label.leader; ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); }
    ctx.stroke(); ctx.globalAlpha = 1; ctx.lineWidth = 1.25;
    for (const p of leads) {
      const [x1, y1, x2, y2] = p.label.leader;
      ctx.strokeStyle = color[p.lm.kind] || ink; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    }
    ctx.globalAlpha = 1;
    for (const p of placed) if (p.label) {
      ctx.textAlign = p.label.align;
      ctx.lineWidth = 3; ctx.strokeStyle = bg; ctx.globalAlpha = .9; ctx.strokeText(p.lm.label, p.label.x, p.label.y);
      ctx.globalAlpha = 1; ctx.fillStyle = tok('--ink-2', '#c2c0b6'); ctx.fillText(p.lm.label, p.label.x, p.label.y);
    }
  }
  // the selected route, bold, an arrow on each step
  const steps = (route || []).map((k) => { const m = /^(.+)([+-])$/.exec(k); const L = m && byId.get(m[1]); return L && (m[2] === '+' ? L.pts : [...L.pts].reverse()); }).filter(Boolean);
  for (const pts of steps) stroke(pts, onImg ? 'rgba(255,255,255,.95)' : light ? 'rgba(255,255,255,.85)' : 'rgba(0,0,0,.45)', thumb ? 5 : 9 * k);
  for (const pts of steps) stroke(pts, accent, thumb ? 3 : 5 * k);
  if (!thumb) for (const pts of steps) {
    if (pts.length < 3) continue;
    const m = Math.floor(pts.length / 2), [ax, ay] = pts[m - 1], [bx, by] = pts[m + 1];
    ctx.save(); ctx.translate(pts[m][0], pts[m][1]); ctx.rotate(Math.atan2(by - ay, bx - ax)); ctx.scale(k, k);
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(6, 0); ctx.lineTo(-4, 4.5); ctx.lineTo(-4, -4.5); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  if (onImg) drawLabels();
  if (focus && byId.has(focus)) { stroke(byId.get(focus).pts, bg, 5); stroke(byId.get(focus).pts, ink, 2.5, [5, 4]); }
  // junctions
  if (!thumb) for (const nd of nodes) {
    ctx.fillStyle = muted; ctx.strokeStyle = bg; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(X(nd.lon), Y(nd.lat), small ? 2.5 : 3.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  out.landmarks = placed;
  return out;
}

/** Workout blocks coloured by zone, with progress. */
export function drawWorkout(canvas, workout, t, ftp, bias = 1, { compact = false } = {}) {
  const { ctx, w, h } = setup(canvas);
  if (!workout) return;
  const padB = compact ? 0 : 16, padT = compact ? 4 : 6;
  const ph = h - padB - padT;
  const maxI = Math.max(1.3, ...workout.segments.map((s) => Math.max(s.from, s.to) * (s.unit === 'w' ? 1 / ftp : 1)));
  const X = (sec) => (sec / workout.duration) * w;
  const Y = (frac) => padT + ph - (Math.min(frac, maxI) / maxI) * ph;
  for (const s of workout.segments) {
    const a = s.unit === 'w' ? s.from / ftp : s.from;
    const b = s.unit === 'w' ? s.to / ftp : s.to;
    ctx.fillStyle = s.kind === 'free' ? tok('--line-strong', '#4a4a46') : zoneColor(segIntensity(s, ftp));
    ctx.globalAlpha = s.start + s.duration <= t ? 0.95 : 0.5;
    ctx.beginPath();
    ctx.moveTo(X(s.start) + 0.5, Y(0));
    ctx.lineTo(X(s.start) + 0.5, Y(s.kind === 'free' ? 0.5 : a));
    ctx.lineTo(X(s.start + s.duration) - 0.5, Y(s.kind === 'free' ? 0.5 : b));
    ctx.lineTo(X(s.start + s.duration) - 0.5, Y(0));
    ctx.closePath();
    ctx.fill();
  }
  ctx.globalAlpha = 1;
  // FTP line
  ctx.strokeStyle = tok('--muted', '#a8a69d');
  ctx.globalAlpha = 0.5;
  ctx.setLineDash([4, 4]);
  ctx.beginPath(); ctx.moveTo(0, Y(1)); ctx.lineTo(w, Y(1)); ctx.stroke();
  ctx.setLineDash([]);
  ctx.globalAlpha = 1;
  if (!compact) drawLabels();
  // Progress
  const x = X(Math.min(t, workout.duration));
  ctx.strokeStyle = tok('--ink', '#ece9e1'); ctx.lineWidth = 2;
  if (t > 0 || !compact) { ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, Y(0)); ctx.stroke(); }

  function drawLabels() {
    ctx.fillStyle = tok('--muted', '#a8a69d');
    ctx.font = '11px -apple-system, sans-serif';
    ctx.fillText(`FTP ${ftp} W${bias !== 1 ? ` · ${Math.round(bias * 100)}%` : ''}`, 4, Y(1) - 4);
    // Time ticks every 10 min
    for (let m = 10; m * 60 < workout.duration; m += 10) ctx.fillText(`${m}′`, X(m * 60) - 6, h - 3);
  }
}
