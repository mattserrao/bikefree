// Timed segments and achievements for any map (11 Dec 2026, map review: "KOMs, sprints and achievements on every map"):
// the pure pieces of tools/segments/build_segments.mjs, shared with its tests (test/segments-build.test.mjs).
//
// Two kinds of map:
//   graph  a "ride anywhere" road graph (routes/cities/<map>.json: PGH, CNY, SKAN, NYC, Out West): a segment is a run of
//          the graph's own edges (their 10 m samples and heights: exactly the road the rider rides), found by road name
//   scene  one fixed route (routes/parks/<id>.gpx through routes/scenes/<id>.json: Alpe d'Huez, Big Sur…): a segment is a
//          stretch of the route as the app builds it (js/routes.js buildCatalogRoute: its 10 m samples and smoothed heights),
//          by outbound metres; one ridden the other way (the way back of a there-and-back) runs from the higher metre down
// Either way the output is js/segments.js's format ("bikefree-segments-1"): the detection only needs `path`.

export const STEP = 10;
const R = 6371000, toRad = Math.PI / 180;

export function slug(name) {
  return String(name).normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim().split(/\s+/).join('-');
}

export function haversine(a, b) {
  const dLat = (b[0] - a[0]) * toRad, dLon = (b[1] - a[1]) * toRad;
  const s = Math.sin(dLat / 2) ** 2 + Math.cos(a[0] * toRad) * Math.cos(b[0] * toRad) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(s)));
}

const r6 = (v) => Math.round(v * 1e6) / 1e6;

// ---------- Graph maps ----------

/** routes/cities/<map>.json → { id, edges: [{ id, name, kind, from, to, pts: [[lat, lon, ele]], cum: [m] }], byId, nodes } */
export function decodeGraph(json) {
  const kl = json.unit?.latlon ?? 1e-6, ke = json.unit?.ele ?? 0.1;
  const edges = json.edges.map((e) => {
    let a = 0, b = 0, c = 0;
    const pts = e.lat.map((_, i) => { a += e.lat[i]; b += e.lon[i]; c += e.ele[i]; return [a * kl, b * kl, c * ke]; });
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + haversine(pts[i - 1], pts[i]));
    return { id: e.id, name: e.name || '', kind: e.kind, from: e.from, to: e.to, pts, cum, L: cum[cum.length - 1], bridges: e.bridges || [] };
  });
  return { id: json.id, edges, byId: new Map(edges.map((e) => [e.id, e])), nodes: new Map((json.nodes || []).map((n) => [n.id, n])) };
}

const matches = (re, s) => (re instanceof RegExp ? re.test(s) : new RegExp(re, 'i').test(s));

/**
 * The longest chain of edges whose names match `roads` (regexes, any of them), connected end to end through the graph's
 * nodes: [{ edge, dir: +1 | -1 }] in order. `near: [lat, lon], radiusM`: only edges with a sample within radiusM of it.
 */
export function chainFor(G, { roads, near = null, radiusM = 1500, kinds = null }) {
  const pick = G.edges.filter((e) => roads.some((r) => matches(r, e.name)) && (!kinds || kinds.includes(e.kind)) && e.from !== e.to &&
    (!near || e.pts.some((p) => haversine(p, near) <= radiusM)));
  if (!pick.length) return [];
  const adj = new Map();
  for (const e of pick) for (const [n, m, dir] of [[e.from, e.to, 1], [e.to, e.from, -1]]) {
    if (!adj.has(n)) adj.set(n, []);
    adj.get(n).push({ e, to: m, dir });
  }
  // the longest trail (no edge twice, no node twice) from every node: the name's sub-graph is small (a few dozen edges)
  let best = { L: 0, path: [] }, budget = 200000;
  const used = new Set(), seen = new Set();
  const dfs = (n, L, path) => {
    if (--budget < 0) return;
    if (L > best.L) best = { L, path: path.slice() };
    for (const a of adj.get(n) || []) {
      if (used.has(a.e.id) || seen.has(a.to)) continue;
      used.add(a.e.id); seen.add(a.to); path.push({ edge: a.e, dir: a.dir });
      dfs(a.to, L + a.e.L, path);
      path.pop(); used.delete(a.e.id); seen.delete(a.to);
    }
  };
  // (start from the ends first: a road's sub-graph is mostly a line)
  const starts = [...adj.keys()].sort((a, b) => adj.get(a).length - adj.get(b).length);
  for (const n of starts) { seen.add(n); dfs(n, 0, []); seen.delete(n); }
  return best.path;
}

/** A chain of edges → its samples in order: [{ lat, lon, ele, s, edge, m }] (m: metres along the edge from its own start). */
export function chainProfile(chain) {
  const out = [];
  for (const { edge: e, dir } of chain) {
    const idx = [...e.pts.keys()];
    if (dir < 0) idx.reverse();
    for (const i of idx) {
      const [lat, lon, ele] = e.pts[i];
      if (out.length && haversine([out[out.length - 1].lat, out[out.length - 1].lon], [lat, lon]) < 0.5) continue;   // (the shared node)
      const s = out.length ? out[out.length - 1].s + haversine([out[out.length - 1].lat, out[out.length - 1].lon], [lat, lon]) : 0;
      out.push({ lat, lon, ele, s, edge: e.id, m: e.cum[i] });
    }
  }
  return out;
}

/** Reverses a profile (its arc lengths again from 0). */
export function reverseProfile(P) {
  const L = P.length ? P[P.length - 1].s : 0;
  return P.slice().reverse().map((p) => ({ ...p, s: L - p.s }));
}

/** The edge runs a stretch of a profile rides over: [{ edge, dir, fromM, toM }] (informational: js/segments.js). */
export function edgeRuns(P) {
  const runs = [];
  for (const p of P) {
    if (p.edge == null) continue;
    const m = Math.round(p.m), last = runs[runs.length - 1];
    if (last && last.edge === p.edge) last.toM = m;
    else runs.push({ edge: p.edge, fromM: m, toM: m });
  }
  return runs.filter((r) => r.fromM !== r.toM || runs.length === 1).map((r) => ({ edge: r.edge, dir: r.toM >= r.fromM ? '+' : '-', fromM: r.fromM, toM: r.toM }));
}

// ---------- Profiles: the climbs and the flats ----------

/** Heights of a profile smoothed over ±w metres (the ride's own grade: a kerb's or a sample's spike isn't a climb). */
export function smoothEle(P, w = 30) {
  const out = new Array(P.length);
  let a = 0, b = 0, sum = 0;
  for (let i = 0; i < P.length; i++) {
    while (b < P.length && P[b].s <= P[i].s + w) sum += P[b++].ele;
    while (P[a].s < P[i].s - w) sum -= P[a++].ele;
    out[i] = sum / (b - a);
  }
  return out;
}

/**
 * The best climb on a profile: the window [i, j] (i < j) with the most net rise, its feet trimmed of flat ends (the first
 * and last 100 m climbing less than `trimPct`). Returns { i, j, rise } or null.
 */
export function bestClimb(P, { trimPct = 1.5 } = {}) {
  if (P.length < 3) return null;
  const z = smoothEle(P);
  let lo = 0, best = null;
  for (let j = 1; j < P.length; j++) {
    if (z[j] < z[lo]) lo = j;
    else if (!best || z[j] - z[lo] > best.rise) best = { i: lo, j, rise: z[j] - z[lo] };
  }
  if (!best || best.rise <= 0) return null;
  let { i, j } = best;
  const ahead = (k, d) => { let q = k; while (q < j && P[q].s - P[k].s < d) q++; return q; };
  const behind = (k, d) => { let q = k; while (q > i && P[k].s - P[q].s < d) q--; return q; };
  while (i < j - 2) { const q = ahead(i, 100); if ((z[q] - z[i]) / Math.max(1, P[q].s - P[i].s) * 100 >= trimPct) break; i++; }
  while (j > i + 2) { const q = behind(j, 100); if ((z[j] - z[q]) / Math.max(1, P[j].s - P[q].s) * 100 >= trimPct) break; j--; }
  return { i, j, rise: z[j] - z[i] };
}

/**
 * Every climb on a profile (the auto finder): runs from a low to a high that never drop more than `dipM` on the way, with at
 * least `minGain` m of net rise, sorted by a hardness score (rise × average grade). [{ i, j, rise, avg }]
 */
export function findClimbs(P, { minGain = 30, dipM = 10, minAvg = 2 } = {}) {
  const z = smoothEle(P), out = [];
  let i = 0;
  while (i < P.length - 1) {
    // a foot: walk to the next local low
    while (i < P.length - 1 && z[i + 1] <= z[i]) i++;
    let j = i, top = i;
    while (j < P.length - 1 && z[top] - z[j + 1] <= dipM) { j++; if (z[j] > z[top]) top = j; }
    const rise = z[top] - z[i], L = P[top].s - P[i].s;
    if (rise >= minGain && L > 0 && rise / L * 100 >= minAvg) out.push({ i, j: top, rise, avg: rise / L * 100 });
    i = Math.max(top, i + 1);
  }
  return out.sort((a, b) => b.rise * b.avg - a.rise * a.avg);
}

/** The flattest, straightest window of `lengthM` on a profile between metres a and b: { i, j, score } or null. */
export function flatWindow(P, lengthM, { a = 0, b = Infinity, turnW = 30 } = {}) {
  const z = smoothEle(P, 20);
  let best = null;
  for (let i = 0; i < P.length && P[i].s <= b - lengthM; i++) {
    if (P[i].s < a) continue;
    let j = i; while (j < P.length - 1 && P[j].s - P[i].s < lengthM) j++;
    if (P[j].s - P[i].s < lengthM * 0.97) break;
    // steepest 50 m, the net grade, and the turning (the heading's spread over the window, every ~40 m)
    let g = 0, turn = 0, h0 = null;
    for (let k = i; k < j; k += 4) {
      const q = Math.min(j, k + 5);
      g = Math.max(g, Math.abs(z[q] - z[k]) / Math.max(1, P[q].s - P[k].s) * 100);
      const h = Math.atan2(P[q].lat - P[k].lat, (P[q].lon - P[k].lon) * Math.cos(P[k].lat * toRad));
      if (h0 == null) h0 = h; else turn = Math.max(turn, Math.abs(((h - h0 + Math.PI * 3) % (2 * Math.PI)) - Math.PI));
    }
    const net = Math.abs(z[j] - z[i]) / (P[j].s - P[i].s) * 100;
    const score = turn * turnW + g + net * 3;
    if (!best || score < best.score) best = { i, j, score };
  }
  return best;
}

/** The numbers of a stretch: { lengthM, gainM, avgGradePct, maxGradePct, eleStart, eleEnd } (max: the steepest 200 m). */
export function stats(P) {
  const z = smoothEle(P, 15), n = P.length;
  const L = P[n - 1].s - P[0].s;
  let gain = 0;
  for (let k = 1; k < n; k++) gain += Math.max(0, z[k] - z[k - 1]);
  let mx = 0;
  for (let k = 0, q = 0; k < n; k++) {
    while (q < n - 1 && P[q].s - P[k].s < 200) q++;
    if (P[q].s - P[k].s >= 150) mx = Math.max(mx, (z[q] - z[k]) / (P[q].s - P[k].s) * 100);
  }
  if (L < 200) mx = Math.max(mx, (z[n - 1] - z[0]) / Math.max(1, L) * 100);
  return { lengthM: Math.round(L), gainM: Math.round(gain), avgGradePct: Math.round((z[n - 1] - z[0]) / Math.max(1, L) * 1000) / 10,
    maxGradePct: Math.round(mx * 10) / 10, eleStart: Math.round(z[0] * 10) / 10, eleEnd: Math.round(z[n - 1] * 10) / 10 };
}

/** A stretch of a profile → a segment definition (js/segments.js). */
export function makeSegment(map, { kind, name, sub = null }, P, extra = {}) {
  const st = stats(P);
  return { id: `${map}-${kind}-${slug(name)}${extra.idSuffix ? `-${extra.idSuffix}` : ''}`, name, sub: sub || (kind === 'climb' ? 'Climb' : 'Sprint'), kind, map,
    start: [r6(P[0].lat), r6(P[0].lon)], end: [r6(P[P.length - 1].lat), r6(P[P.length - 1].lon)], ...st,
    ...(extra.route ? { route: extra.route } : {}), ...(extra.arch === false ? { arch: false } : {}), edges: edgeRuns(P), path: P.map((p) => [r6(p.lat), r6(p.lon)]) };
}

/** Does a segment hold up as what it says? → the reason it doesn't, or null. */
export function verdict(seg, spec = {}) {
  if (seg.kind === 'climb') {
    const minGain = spec.minGain ?? 25, minAvg = spec.minAvg ?? 2.5;
    if (seg.lengthM < 250) return `too short (${seg.lengthM} m)`;
    if (seg.eleEnd - seg.eleStart < minGain) return `rises only ${Math.round(seg.eleEnd - seg.eleStart)} m (< ${minGain})`;
    if (seg.avgGradePct < minAvg) return `averages only ${seg.avgGradePct} % (< ${minAvg})`;
    return null;
  }
  if (seg.lengthM < 250) return `too short (${seg.lengthM} m)`;
  if (Math.abs(seg.avgGradePct) > (spec.maxAvg ?? 1.5)) return `not flat (${seg.avgGradePct} %)`;
  return null;
}

// ---------- Scene routes ----------

/** The route's samples (js/gpx.js buildRoute: 10 m apart) from outbound metre a to b as a profile; a > b: ridden downward. */
export function routeProfile(route, a, b) {
  const n = route.dist.length, i0 = Math.max(0, Math.min(n - 1, Math.round(Math.min(a, b) / STEP))), i1 = Math.max(0, Math.min(n - 1, Math.round(Math.max(a, b) / STEP)));
  const P = [];
  for (let i = i0; i <= i1; i++) P.push({ lat: route.lat[i], lon: route.lon[i], ele: route.ele[i], s: route.dist[i] - route.dist[i0], at: route.dist[i] });
  return a <= b ? P : reverseProfile(P);
}

/**
 * A climb by rough outbound metres refined on the route: its foot moved to the lowest point within `slackM` of fromM, its
 * top to the highest within slackM of toM (the way back: fromM > toM, the foot the higher metre). → { a, b } outbound metres.
 */
export function refineClimb(route, fromM, toM, slackM = 600) {
  const n = route.dist.length, at = (m) => Math.max(0, Math.min(n - 1, Math.round(m / STEP)));
  const ext = (m, fn) => { let k = at(m); for (let q = at(m - slackM); q <= at(m + slackM); q++) if (fn(route.ele[q], route.ele[k])) k = q; return k * STEP; };
  return { a: ext(fromM, (v, w) => v < w), b: ext(toM, (v, w) => v > w) };
}

// ---------- Achievements ----------

/** A visit point: { id, name, lat, lon, r }. */
export const point = (id, name, lat, lon, r) => ({ id, name, lat: r6(lat), lon: r6(lon), r: Math.round(r) });

/** Metres from (lat, lon) to the nearest sample of any of `lines` ([[lat, lon]…] each), searched coarsely. */
export function nearestOn(lines, lat, lon) {
  let best = Infinity;
  const cos = Math.cos(lat * toRad);
  for (const L of lines) for (const p of L) {
    const dy = (p[0] - lat) * 110540, dx = (p[1] - lon) * 111320 * cos;
    if (Math.abs(dy) < best && Math.abs(dx) < best) best = Math.min(best, Math.hypot(dx, dy));
  }
  return best;
}
