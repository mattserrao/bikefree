#!/usr/bin/env node
// NYC alive pass, item 1 (user, 5 Dec 2026: "check the drive's elevation against the real profile and correct it"):
// the Park Drive loop's heights, from the z14 terrain tiles (build_pgh.py), carried two kinds of error —
//   · notches where the tiles saw what passes *under* the drive: the 79th Street transverse under East Drive (−9.7 %
//     then +10.8 % in 150 m at 79th) and under West Drive (−10.8 % at 81st), the arches' cuts, Center Drive's dip;
//   · a short Harlem Hill: 22 m in 540 m, where the real climb from the Harlem Meer's corner up the West Drive to the
//     top by the Great Hill is ~30 m in ~0.6 km (the park's biggest; the Meer's drive ~8 m, the top ~38 m).
// This rewrites the loop's samples (and every drive / path end that meets it) in routes/cities/nyc.json:
//   1. a closing (170 m window) then an opening (90 m windows: narrow notches and pimples out, real rollers kept), then a 30 m
//      Gaussian — the drive rolls as the park's does;
//   2. Harlem Hill: the top lifted to ~39.5 m with a raised cosine over 1.1 km (the bottom by the Meer untouched);
//   3. bridge decks never lowered (a path or a transverse under them keeps its clearance);
//   4. every other edge meeting a moved junction takes the offset there, faded out along it over ≤150 m.
// Then each preset's climbM is recounted (nyc.json and nyc-presets.json). Idempotent from the cached original:
// tools/city/nyc-ele-tiles.json (the tiles' heights, written on the first run) — re-running starts from the tiles' heights again.
//   node tools/nyc_elevation.mjs [--dry] [--fresh]
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { decodeGraph, graphNetwork } from '../js/graph.js';
import { loadNetwork } from '../js/network.js';
import { loopProfile, summary } from './nyc_profile.mjs';

const ROOT = new URL('../', import.meta.url), P = (p) => new URL(p, ROOT);
const dry = process.argv.includes('--dry');
const FILE = P('routes/cities/nyc.json'), CACHE = P('tools/city/nyc-ele-tiles.json');
const json = JSON.parse(readFileSync(FILE, 'utf8'));
mkdirSync(P('tools/.cache/'), { recursive: true });
// (--fresh, as npm run nyc:build runs it: the map was just built from source, so its heights are the tiles' own — the cache is
//  written again from them; [11 Dec rebuild check] a rebuild renumbers the edges, and the old cache keyed by edge id
//  would put one way's heights on another)
if (!existsSync(CACHE) || process.argv.includes('--fresh')) writeFileSync(CACHE, JSON.stringify({ edges: Object.fromEntries(json.edges.map((e) => [e.id, e.ele])), nodes: Object.fromEntries(json.nodes.map((n) => [n.id, n.ele])) }));
const orig = JSON.parse(readFileSync(CACHE, 'utf8'));
for (const e of json.edges) e.ele = orig.edges[e.id]; for (const n of json.nodes) n.ele = orig.nodes[n.id];
const before = summary(loopProfile(json));

const G = decodeGraph(json), byId = G.byId, ke = json.unit.ele;
const pr = json.presets.find((p) => p.id === 'nyc-full-loop');
// the loop's samples: [edge, index] per 10 m, the junctions shared
const at = [], E = [], deck = [];
for (const k of pr.path) {
  const e = byId.get(k.slice(0, -1)), fwd = k.endsWith('+');
  for (let q = 0; q <= e.n; q++) {
    const i = fwd ? q : e.n - q;
    if (q === 0 && at.length) { at.at(-1).push([e, i]); continue; }
    at.push([[e, i]]); E.push(e.ele[i]); deck.push(e.bridges.some(([a, b]) => i >= a - 1 && i <= b + 1));
  }
}
const n = E.length, closed = Math.abs(E[0] - E[n - 1]) < 0.5;
const idx = (i) => (closed ? ((i % (n - 1)) + (n - 1)) % (n - 1) : Math.max(0, Math.min(n - 1, i)));
const filt = (a, w, f) => a.map((_, i) => { let v = a[i]; for (let d = -w; d <= w; d++) v = f(v, a[idx(i + d)]); return v; });
// 1. closing (max then min) fills notches; opening (min then max) shaves pimples; then a Gaussian (σ 30 m)
let S = filt(filt(E, 8, Math.max), 8, Math.min);
S = filt(filt(S, 4, Math.min), 4, Math.max);
const gauss = (a, sig) => { const w = Math.ceil(sig * 3), k = []; for (let d = -w; d <= w; d++) k.push(Math.exp(-(d * d) / (2 * sig * sig))); const ks = k.reduce((x, y) => x + y, 0); return a.map((_, i) => { let v = 0; for (let d = -w; d <= w; d++) v += a[idx(i + d)] * k[d + w]; return v / ks; }); };
S = gauss(S, 3);
// 2. Harlem Hill: the top of the West Drive's climb from the Meer (the highest loop sample north of 40.7965 on the
//    West Drive) lifted to 39.5 m, faded out with a raised cosine 600 m before (the Meer's corner, ~0.6 km back) and
//    520 m after (the dip by the Pool at 100th, 21 m, kept)
const L = loopProfile(json);
let top = -1; for (let i = 0; i < n; i++) if (L.lat[i] > 40.7965 && /West Drive/.test(L.name[i]) && (top < 0 || S[i] > S[top])) top = i;
const lift = 39.5 - S[top], A = 60, B = 52;
for (let i = top - A; i <= top + B; i++) { const t = i < top ? (top - i) / A : (i - top) / B; S[idx(i)] += lift * 0.5 * (1 + Math.cos(Math.PI * Math.min(1, t))); }
// (the ground round the top raised with it: graph-world.js liftGround — the lawns and woods rise, not an embankment)
json.profile.groundLift = [{ lat: +L.lat[top].toFixed(6), lon: +L.lon[top].toFixed(6), r: 280, h: +(lift * 0.85).toFixed(1) }];
console.error(`Harlem Hill top at ${L.lat[top].toFixed(5)}, ${L.lon[top].toFixed(5)}: lifted ${lift.toFixed(1)} m`);
// 3. decks never lowered (and their ends eased)
//    (a deck that the smoothing would lower: the drive lifted over it with a raised cosine ±120 m, no step)
const D = S.map((v, i) => (deck[i] ? Math.max(0, E[i] - v) : 0)), bump = new Array(n).fill(0);
for (let j = 0; j < n; j++) if (D[j] > 0) for (let d = -12; d <= 12; d++) { const k = idx(j + d), w = 0.5 * (1 + Math.cos(Math.PI * Math.abs(d) / 12)); bump[k] = Math.max(bump[k], D[j] * w); }
S = S.map((v, i) => v + bump[i]);
// write the loop back, the junction samples to the same height on every edge that shares them
const nodeVal = new Map(), fixed = new Set();
for (let i = 0; i < n; i++) for (const [e, k] of at[i]) {
  e.ele[k] = S[i];
  if (k === 0) nodeVal.set(e.from, S[i]); if (k === e.n) nodeVal.set(e.to, S[i]);
}
for (const x of at) for (const [e] of x) fixed.add(e.id);
// (the modelled bridges — Bow Bridge, Gapstow — and the ways that meet them keep the tiles' heights: their models, lamps
//  and abutments were fitted to them; a ride passing there is held to them: the bridge's own way only)
{
  const lat0 = json.origin.lat, kx = 111320 * Math.cos(lat0 * Math.PI / 180);
  for (const [bla, blo, r] of json.profile.modelBridges || []) for (const e of G.edges) {
    if (fixed.has(e.id) || !e.bridges.length) continue;
    let near = false; for (let i = 0; i <= e.n && !near; i++) near = Math.hypot((e.lat[i] - bla) * 110540, (e.lon[i] - blo) * kx) < r + 40;
    if (!near) continue;
    fixed.add(e.id); nodeVal.set(e.from, e.ele[0]); nodeVal.set(e.to, e.ele[e.n]);
  }
}
// 3b. the other named rides (the Lower Loop's 72nd Street cross drive, the bridle path, the Landmarks tour's paths):
//     smoothed along their own way the same way (shorter windows: 50 m closing / opening, σ 20 m), held exactly to
//     what is already set where they share it (the residual there interpolated across the stretch between)
for (const id of ['nyc-lower-loop', 'nyc-bridle-harlem-hill', 'nyc-landmarks']) {
  const q = json.presets.find((x) => x.id === id); if (!q) continue;
  const seq = [];
  for (const k of q.path) {
    const e = byId.get(k.slice(0, -1)), fwd = k.endsWith('+');
    for (let u = 0; u <= e.n; u++) {
      const i = fwd ? u : e.n - u, node = i === 0 ? e.from : i === e.n ? e.to : null;
      if (u === 0 && seq.length) { seq.at(-1).list.push([e, i]); if (fixed.has(e.id)) { seq.at(-1).fix = e.ele[i]; } continue; }
      const fx = fixed.has(e.id) ? e.ele[i] : node && nodeVal.has(node) ? nodeVal.get(node) : null;
      seq.push({ list: [[e, i]], v: e.ele[i], fix: fx, deck: e.bridges.some(([a, b]) => i >= a - 1 && i <= b + 1) });
    }
  }
  for (const x of seq) for (const [e, i] of x.list) { const node = i === 0 ? e.from : i === e.n ? e.to : null; if (x.fix == null && node && nodeVal.has(node)) x.fix = nodeVal.get(node); }
  const m = seq.length, cl = (i) => Math.max(0, Math.min(m - 1, i));
  const f2 = (a, w, f) => a.map((_, i) => { let v = a[i]; for (let d = -w; d <= w; d++) v = f(v, a[cl(i + d)]); return v; });
  const g2 = (a, sig) => { const w = Math.ceil(sig * 3); return a.map((_, i) => { let v = 0, ws = 0; for (let d = -w; d <= w; d++) { const k = Math.exp(-(d * d) / (2 * sig * sig)); v += a[cl(i + d)] * k; ws += k; } return v / ws; }); };
  const V = seq.map((x) => (x.fix ?? x.v));
  let T = f2(f2(V, 5, Math.max), 5, Math.min); T = f2(f2(T, 2, Math.min), 2, Math.max); T = g2(T, 2);
  T = T.map((v, i) => (seq[i].deck ? Math.max(v, seq[i].v) : v));
  // the residual at the held samples, interpolated between them
  const held = seq.map((x, i) => (x.fix != null ? i : -1)).filter((i) => i >= 0), R = new Array(m).fill(0);
  if (held.length) for (let i = 0; i < m; i++) {
    let lo = -1, hi = -1; for (const h of held) { if (h <= i) lo = h; if (h >= i && hi < 0) hi = h; }
    const r = (h) => seq[h].fix - T[h];
    R[i] = lo < 0 ? r(hi) : hi < 0 ? r(lo) : lo === hi ? r(lo) : r(lo) + (r(hi) - r(lo)) * (i - lo) / (hi - lo);
  }
  // …then made smooth through the held runs (least second difference, Gauss–Seidel): where a ride leaves a held
  // stretch its slope carries on from that stretch's, no kink at the junction
  const isHeld = seq.map((x) => x.fix != null);
  if (held.length) for (let it = 0; it < 4000; it++) for (let i = 0; i < m; i++) {
    if (isHeld[i]) continue;
    const a = R[cl(i - 2)], b = R[cl(i - 1)], c = R[cl(i + 1)], d = R[cl(i + 2)];
    R[i] = (4 * (b + c) - (a + d)) / 6;
  }
  // …and within 60 m of a held stretch the values themselves eased the same way (a steep path meeting a gentle drive
  // rounds into it over its last metres)
  const Y = T.map((v, i) => seq[i].fix ?? v + R[i]), near = Y.map((_, i) => !isHeld[i] && held.some((h) => Math.abs(h - i) <= 6));
  for (let it = 0; it < 600; it++) for (let i = 0; i < m; i++) if (near[i]) Y[i] = (4 * (Y[cl(i - 1)] + Y[cl(i + 1)]) - (Y[cl(i - 2)] + Y[cl(i + 2)])) / 6;
  const wrote = new Set();
  for (let i = 0; i < m; i++) for (const [e, k] of seq[i].list) {
    if (fixed.has(e.id)) continue;
    const v = Y[i];
    e.ele[k] = v; wrote.add(e.id);
    if (k === 0 && !nodeVal.has(e.from)) nodeVal.set(e.from, v); if (k === e.n && !nodeVal.has(e.to)) nodeVal.set(e.to, v);
  }
  for (const id2 of wrote) fixed.add(id2);
}
// (a junction a ride passes twice gets the first pass's height: every end there snapped to it, eased over ≤60 m)
for (const e of G.edges) for (const [end, node] of [[0, e.from], [e.n, e.to]]) {
  if (!fixed.has(e.id) || !nodeVal.has(node)) continue;
  const dh = nodeVal.get(node) - e.ele[end]; if (Math.abs(dh) < 0.01) continue;
  const w = Math.max(1, Math.min(6, e.n));
  for (let u = 0; u <= w; u++) e.ele[end === 0 ? u : e.n - u] += dh * 0.5 * (1 + Math.cos(Math.PI * u / w));
}
// 4. every other edge at a moved junction: the offset faded along it (≤150 m)
const nodeOff = new Map([...nodeVal].map(([id, v]) => [id, v - orig.nodes[id]]));
for (const e of G.edges) {
  if (fixed.has(e.id)) continue;
  const a = nodeOff.get(e.from) || 0, b = nodeOff.get(e.to) || 0; if (!a && !b) continue;
  const fade = Math.min(15, e.n);
  for (let i = 0; i <= e.n; i++) {
    const fa = e.n ? Math.max(0, 1 - i / fade) : 1, fb = e.n ? Math.max(0, 1 - (e.n - i) / fade) : 0;
    e.ele[i] += a * 0.5 * (1 + Math.cos(Math.PI * (1 - fa))) + b * 0.5 * (1 + Math.cos(Math.PI * (1 - fb)));
  }
}
for (const [id, v] of nodeVal) { const nd = json.nodes.find((x) => x.id === id); nd.ele = +v.toFixed(1); }
// encode
for (const e of json.edges) {
  const d = byId.get(e.id); let prev = 0; e.ele = Array.from(d.ele, (v) => { const q = Math.round(v / ke); const out = q - prev; prev = q; return out; });
}
delete json._decoded;
// 5. the presets' climb, recounted as the app counts it (NetRide.lapClimbM)
const { base, network } = graphNetwork(json), net = loadNetwork(network, base);
const presets = JSON.parse(readFileSync(P('routes/cities/nyc-presets.json'), 'utf8'));
for (const p of net.presets) {
  const climb = p.path.reduce((s, k) => { const e = net.edges.get(k.slice(0, -1)); return s + (k.endsWith('+') ? e.climbM[0] : e.climbM[1]); }, 0);
  for (const list of [json.presets, presets]) { const q = list.find((x) => x.id === p.id); if (q) q.climbM = Math.round(climb); }
}
delete json._decoded;
const after = summary(loopProfile(json));
console.log(JSON.stringify({ before, after }, null, 1));
console.log('presets climb:', json.presets.map((p) => `${p.id} ${p.climbM} m`).join(', '));
if (!dry) { writeFileSync(FILE, JSON.stringify(json)); writeFileSync(P('routes/cities/nyc-presets.json'), JSON.stringify(presets, null, 1) + '\n'); }
