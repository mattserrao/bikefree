#!/usr/bin/env node
// Long Valley's own checks (Project doc claude/long-valley-plan.md §5: "every new kind of object gets a QC check"),
// offline on the committed map files — the graph (routes/cities/longvalley.json) and its ground grid — so they run in
// `npm test` with no cache and no browser:
//
//   grade          the steepest 50 m of every way ≤ 12 % (fail over 13 %)
//   unguardedDrop  a drop beside a way's edge (> 3 m within 3 m, or > 6 m within 8 m) with nothing to stop a rider:
//                  the spans are written to tools/longvalley/rails.json, and the map's parapets (lv_rails,
//                  js/world/toolbox/landmarks/longvalley/common.js) are built from that list — the check passes only when
//                  every drop has its rail (the fixer: --write-rails)
//   bridgeDeck     the ground under each deck's middle at least 5 m below it (a bridge over something; 0.5 m for a
//                  short one, under 70 m, over the canal or a stream)
//   tunnelCover    the hill over each tunnel's middle at least 6 m above its road
//   lakeBank       the lake's banks above its level all round (no water spilling out of its bowl)
//   waterOverWay   no way below the sea (0 m + 0.8) or in the lake
//   canalLevel     the canal's water (its pounds' levels, longvalley-heroes.json) at least 0.5 m under the towpath
//                  beside it all along, and under the ground on its far bank (no water over the road or out of its cut)
//   canalPound     each canal's levels (longvalley-heroes.json) flat between locks, stepping only at a lock (lv_locks) and only by
//                  that lock's lift; and the water as the canal builder really draws it (cny-landmarks.js canal(), run here
//                  on the ground grid with recording builders): each pound's surface within 2 cm, so water that follows the
//                  ground (a regression of the fixed levels) fails
//   sunContinuity  the ride's day (sun-curve.js, as graph-world.js eases it): no jump in the sun's height or the
//                  exposure over a 45 km ride, nor when a shortcut shortens the plan halfway
//
//   node tools/longvalley/qc_longvalley.mjs [--write-rails] [--json out.json]
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { decodeGraph } from '../../js/graph.js';
import { parseTerrainGrid } from '../../js/terrain-grid.js';
import { dayAt, RIDE_DAY, rideFraction } from '../../js/world/toolbox/atmosphere/sun-curve.js';
import { cnyLandmarkModels } from '../../js/world/toolbox/landmarks/cny-landmarks.js';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));

export function loadLongValley() {
  const json = JSON.parse(readFileSync(ROOT + 'routes/cities/longvalley.json', 'utf8'));
  const G = decodeGraph(json);
  const grid = parseTerrainGrid(gunzipSync(readFileSync(ROOT + json.ground)));
  const { nx, ny } = grid.coarse, H = new Float32Array(nx * ny);
  const dv = new DataView(grid.coarse.h.buffer, grid.coarse.h.byteOffset, grid.coarse.h.byteLength);
  for (let j = 0; j < ny; j++) { let acc = 0; for (let i = 0; i < nx; i++) { acc = (acc + dv.getUint16((j * nx + i) * 2, true)) & 0xffff; H[j * nx + i] = grid.base + acc * grid.scale; } }
  const ky = 110540, kx = 111320 * Math.cos((grid.north + grid.south) / 2 * Math.PI / 180);
  const ground = (lat, lon) => {
    const fx = (lon - grid.west) * kx / grid.cellM, fy = (grid.north - lat) * ky / grid.cellM;
    const i = Math.max(0, Math.min(nx - 2, Math.floor(fx))), j = Math.max(0, Math.min(ny - 2, Math.floor(fy))), a = Math.min(1, Math.max(0, fx - i)), b = Math.min(1, Math.max(0, fy - j));
    const h = (ii, jj) => H[jj * nx + ii];
    return h(i, j) * (1 - a) * (1 - b) + h(i + 1, j) * a * (1 - b) + h(i, j + 1) * (1 - a) * b + h(i + 1, j + 1) * a * b;
  };
  return { json, G, ground, kx, ky };
}

/**
 * The canal's pounds (canalPound): `levels` piecewise constant, each step at a lock of lv_locks (a path point within 15 m of
 * its line) and equal to its lift (hi − lo, from lo), every lock used once; then the real canal builder (cny-landmarks.js
 * canal()) run on the ground grid, its water quads recorded, and each pound's vertex heights (those nearest a path point of
 * the pound, more than 8 m from a step) within 2 cm. Returns { pounds: [{ canal, level, n, spread }] } for the report.
 */
export function canalPounds({ G, ground, kx, ky, add }) {
  const H = JSON.parse(readFileSync(ROOT + 'routes/cities/longvalley-heroes.json', 'utf8'));
  const canals = (H.landmarks || []).filter((l) => l.model === 'canal' && !l.creek && l.levels);
  const locks = (H.landmarks || []).filter((l) => l.model === 'lv_locks').flatMap((l) => l.locks || []);
  const o = G.json.origin, m = (la, lo) => ({ x: (lo - o.lon) * kx, z: -(la - o.lat) * ky });
  const used = new Set(), out = [];
  if (!canals.length) add('canalPound', 'fail', null, 'no canal with levels in longvalley-heroes.json');
  for (const c of canals) {
    const P = c.path.map(([la, lo]) => m(la, lo)), lv = c.levels;
    if (lv.length !== P.length || lv.some((v) => typeof v !== 'number')) { add('canalPound', 'fail', c.path[0], `${c.label}: ${lv.length} levels for ${P.length} path points`); continue; }
    const steps = [];
    for (let i = 1; i < lv.length; i++) {
      const d = lv[i] - lv[i - 1]; if (Math.abs(d) < 1e-6) continue;
      const mid = { x: (P[i].x + P[i - 1].x) / 2, z: (P[i].z + P[i - 1].z) / 2 };
      let best = null;
      for (const lk of locks) for (const [la, lo] of lk.line) { const q = m(la, lo), dd = Math.hypot(q.x - mid.x, q.z - mid.z); if (!best || dd < best.dd) best = { lk, dd }; }
      steps.push({ i, at: mid });
      if (!best || best.dd > 15) add('canalPound', 'fail', c.path[i], `${c.label}: the water steps ${d.toFixed(2)} m at point ${i} with no lock (nearest ${best ? best.dd.toFixed(0) : '–'} m)`);
      else {
        used.add(best.lk);
        if (Math.abs(lv[i - 1] - Math.min(best.lk.lo, best.lk.hi)) > 1e-6 || Math.abs(lv[i] - Math.max(best.lk.lo, best.lk.hi)) > 1e-6 && Math.abs(lv[i] - Math.min(best.lk.lo, best.lk.hi)) > 1e-6
          || Math.abs(Math.abs(d) - Math.abs(best.lk.hi - best.lk.lo)) > 1e-6) add('canalPound', 'fail', c.path[i], `${c.label}: ${lv[i - 1]} → ${lv[i]} m at ${best.lk.name}, whose lift is ${best.lk.lo} → ${best.lk.hi} m`);
      }
    }
    // the water as drawn: the real builder, recording its quads (Ca: the canal's water; everything else no-ops)
    const quads = [], rec = { color() { return rec; }, quad(...v) { quads.push(v); }, triangle(...v) { quads.push(v); } };
    const noop = new Proxy({}, { get: (t, k) => (k === 'set' || k === 'color' ? () => noop : () => {}) });
    const pts = []; for (const e of G.edges) for (let i = 0; i <= e.n; i += 1) pts.push(m(e.lat[i], e.lon[i]));
    const grid = new Map(); for (const q of pts) { const k = `${Math.floor(q.x / 20)},${Math.floor(q.z / 20)}`; (grid.get(k) || grid.set(k, []).get(k)).push(q); }
    const L = {
      heightAt: (x, z) => ground(o.lat - z / ky, o.lon + x / kx),
      wayDist: (x, z, r) => { let b = r; const gi = Math.floor(x / 20), gj = Math.floor(z / 20); for (let a = -1; a <= 1; a++) for (let bb = -1; bb <= 1; bb++) for (const q of grid.get(`${gi + a},${gj + bb}`) || []) b = Math.min(b, Math.max(0, Math.hypot(q.x - x, q.z - z) - 2)); return b; },
      lifeSpots: [],
    };
    const M = cnyLandmarkModels({ S: noop, N: noop, glows: [], plan: () => ({}), ground: () => 0, local: m, L, Ca: rec });
    M.models?.canal ? M.models.canal(c) : M.canal(c);
    if (!quads.length) { add('canalPound', 'fail', c.path[0], `${c.label}: the builder drew no water`); continue; }
    // each vertex to its nearest path point's pound (runs of equal level), away from the steps
    const runOf = new Int32Array(lv.length); for (let i = 1; i < lv.length; i++) runOf[i] = runOf[i - 1] + (lv[i] !== lv[i - 1] ? 1 : 0);
    const R = new Map();
    for (const v of quads.flat()) {
      if (steps.some((st) => Math.hypot(v.x - st.at.x, v.z - st.at.z) < 8)) continue;
      let bi = 0, bd = Infinity; for (let i = 0; i < P.length; i++) { const d = (P[i].x - v.x) ** 2 + (P[i].z - v.z) ** 2; if (d < bd) { bd = d; bi = i; } }
      if (bd > 30 * 30) continue;   // (the water run on past the line's ends)
      const r = runOf[bi]; let e = R.get(r); if (!e) R.set(r, (e = { level: lv[bi], lo: Infinity, hi: -Infinity, n: 0, at: c.path[bi] })); e.lo = Math.min(e.lo, v.y); e.hi = Math.max(e.hi, v.y); e.n++;
    }
    for (let r = 0; r <= runOf[lv.length - 1]; r++) {
      const e = R.get(r);
      if (!e) { add('canalPound', 'fail', null, `${c.label}: pound ${r + 1} has no water drawn`); continue; }
      out.push({ canal: c.label, level: e.level, n: e.n, spread: e.hi - e.lo, lo: e.lo, hi: e.hi });
      if (e.hi - e.lo > .02) add('canalPound', 'fail', e.at, `${c.label}: the pound at ${e.level} m drawn from ${e.lo.toFixed(2)} to ${e.hi.toFixed(2)} m (${((e.hi - e.lo) * 100).toFixed(0)} cm; ≤ 2)`);
      else if (Math.abs((e.hi + e.lo) / 2 - e.level) > .05) add('canalPound', 'fail', e.at, `${c.label}: the pound drawn at ${e.lo.toFixed(2)} m, its level ${e.level} m`);
    }
  }
  for (const lk of locks) if (!used.has(lk)) add('canalPound', 'fail', lk.line[0], `${lk.name} (${lk.lo} → ${lk.hi} m): no step of the canal's levels at it`);
  return { pounds: out };
}

export function runChecks({ writeRails = false } = {}) {
  const { json, G, ground, kx, ky } = loadLongValley();
  const findings = [];
  const add = (check, severity, at, note) => findings.push({ target: 'longvalley', source: 'qc_longvalley', check, severity, at, note });
  const rails = [];
  for (const e of G.edges) {
    const hw = (json.widths[e.kind] || 7) / 2;
    const inDeck = new Uint8Array(e.n + 1);
    for (const [a, b] of e.bridges) for (let i = a; i <= b; i++) inDeck[i] = 1;
    const xy = (i) => [(e.lon[i] - G.json.origin.lon) * kx, (e.lat[i] - G.json.origin.lat) * ky];
    // grade over 50 m
    let worst = 0, at = null;
    for (let i = 0, j = 0; i <= e.n; i++) {
      let s = 0; j = i;
      while (j < e.n && s < 50) { const [x0, y0] = xy(j), [x1, y1] = xy(j + 1); s += Math.hypot(x1 - x0, y1 - y0); j++; }
      if (s >= 40) { const g = Math.abs(e.ele[j] - e.ele[i]) / s; if (g > worst) { worst = g; at = [e.lat[i], e.lon[i]]; } }
    }
    if (worst > 0.13) add('grade', 'fail', at, `${e.name}: ${(worst * 100).toFixed(1)} % over 50 m`);
    else if (worst > 0.12) add('grade', 'warn', at, `${e.name}: ${(worst * 100).toFixed(1)} % over 50 m`);
    // drops beside the edge, per side (rails list)
    for (const side of [1, -1]) {
      let run = null;
      for (let i = 1; i < e.n; i++) {
        const [x0, y0] = xy(i - 1), [x1, y1] = xy(i + 1), L = Math.hypot(x1 - x0, y1 - y0) || 1;
        const nxv = (y1 - y0) / L * side, nyv = -(x1 - x0) / L * side;   // (side 1: right of the edge's direction)
        const [x, y] = xy(i);
        const at3 = ground(G.json.origin.lat + (y + nyv * (hw + 3)) / ky, G.json.origin.lon + (x + nxv * (hw + 3)) / kx);
        const at8 = ground(G.json.origin.lat + (y + nyv * (hw + 8)) / ky, G.json.origin.lon + (x + nxv * (hw + 8)) / kx);
        const drop = !inDeck[i] && (e.ele[i] - at3 > 3 || e.ele[i] - at8 > 6);
        if (drop && !run) run = { edge: e.id, name: e.name, side, i0: i, i1: i };
        else if (drop) run.i1 = i;
        else if (run) { if (run.i1 - run.i0 >= 1) rails.push(run); run = null; }
      }
      if (run && run.i1 - run.i0 >= 1) rails.push(run);
    }
    // bridges: the ground under each deck's middle third
    for (const [a, b] of e.bridges) {
      let low = Infinity;
      for (let i = Math.round(a + (b - a) / 3); i <= Math.round(b - (b - a) / 3); i++) low = Math.min(low, e.ele[i] - ground(e.lat[i], e.lon[i]));
      const tunnel = low < -4;   // (a deck under the ground: a tunnel, the hill over it)
      if (tunnel) { if (-low < 6) add('tunnelCover', 'fail', [e.lat[a], e.lon[a]], `${e.name}: ${(-low).toFixed(1)} m of hill over the bore`); }
      // (a short bridge — under 70 m: over the canal, a stream — needs only to clear its channel, which the 24 m ground
      //  grid can't resolve: half a metre)
      else if (low < ((b - a) * 10 < 70 ? 0.5 : 5)) add('bridgeDeck', 'fail', [e.lat[a], e.lon[a]], `${e.name} samples ${a}–${b}: the ground ${low.toFixed(1)} m under the deck's middle`);
    }
    // ways in the water
    for (let i = 0; i <= e.n; i++) {
      if (inDeck[i]) continue;
      if (e.ele[i] < 0.8) { add('waterOverWay', 'fail', [e.lat[i], e.lon[i]], `${e.name} at ${e.ele[i].toFixed(1)} m: the sea's level is 0`); break; }
      for (const p of json.pools || []) {
        const [s, w, n, ea] = p.box;
        if (e.lat[i] > s && e.lat[i] < n && e.lon[i] > w && e.lon[i] < ea && e.ele[i] < p.level + 0.5) { add('waterOverWay', 'fail', [e.lat[i], e.lon[i]], `${e.name} at ${e.ele[i].toFixed(1)} m in ${p.name} (${p.level} m)`); i = e.n; break; }
      }
    }
  }
  // the lake's banks (an ellipse round its pool: the bowl's rim above the level)
  for (const p of json.pools || []) {
    const [s, w, n, ea] = p.box, cl = (s + n) / 2, co = (w + ea) / 2, ra = (n - s) / 2, ro = (ea - w) / 2;
    let low = Infinity, lowAt = null;
    for (let k = 0; k < 72; k++) { const t = k / 72 * Math.PI * 2; const la = cl + Math.sin(t) * ra * 1.05, lo = co + Math.cos(t) * ro * 1.05; const g = ground(la, lo); if (g < low) { low = g; lowAt = [la, lo]; } }
    if (low < p.level + 0.2) add('lakeBank', 'fail', lowAt, `${p.name}: the bank at ${low.toFixed(1)} m, under its ${p.level} m level`);
  }
  // the canal's levels against the towpath beside it and the far bank
  try {
    const H = JSON.parse(readFileSync(ROOT + 'routes/cities/longvalley-heroes.json', 'utf8'));
    for (const c of (H.landmarks || []).filter((l) => l.model === 'canal' && l.levels)) {
      let worstRoad = Infinity, atRoad = null, worstBank = Infinity, atBank = null;
      for (let k = 0; k < c.path.length; k++) {
        const [la, lo] = c.path[k], lv = c.levels[k]; if (lv == null) continue;
        let best = null;
        for (const e of G.edges) for (let i = 0; i <= e.n; i += 2) { const d = Math.hypot((e.lon[i] - lo) * kx, (e.lat[i] - la) * ky); if (d < 26 && (!best || d < best.d)) best = { d, ele: e.ele[i], e, i }; }
        if (best && !best.e.bridges.some(([a, b]) => best.i >= a && best.i <= b) && best.ele - lv < worstRoad) { worstRoad = best.ele - lv; atRoad = [la, lo]; }
        const nearDeck = G.edges.some((e) => e.bridges.some(([a, b]) => { for (let i = a; i <= b; i++) if (Math.hypot((e.lon[i] - lo) * kx, (e.lat[i] - la) * ky) < 45) return true; return false; }));
        if (best && !nearDeck) {   // (not under a bridge — the canal runs under it; the far bank: 20 m past the line, away from the towpath — the 24 m ground grid can't see nearer)
          const ox = (lo - best.e.lon[best.i]) * kx, oy = (la - best.e.lat[best.i]) * ky, L = Math.hypot(ox, oy) || 1;
          const g = ground(la + oy / L * 20 / ky, lo + ox / L * 20 / kx);
          if (g - lv < worstBank) { worstBank = g - lv; atBank = [la, lo]; }
        }
      }
      if (worstRoad < 0.5) add('canalLevel', 'fail', atRoad, `the towpath ${worstRoad.toFixed(2)} m over the canal's water (≥ 0.5)`);
      if (worstBank < 0) add('canalLevel', 'warn', atBank, `the far bank ${worstBank.toFixed(2)} m under the water`);
    }
  } catch { /* no heroes file yet */ }
  // [5 Dec] the canal's pounds: the levels, then the water as drawn
  let pounds = [];
  try { pounds = canalPounds({ G, ground, kx, ky, add }).pounds; } catch (err) { add('canalPound', 'fail', null, `the canal could not be built here: ${err.message}`); }
  // the rails (the fixer writes them; the check holds the map to them)
  const railPath = ROOT + 'tools/longvalley/rails.json';
  if (writeRails) {
    // each run with its line (lat, lon, the road's height) and the way's half width: what the parapet builder needs
    // ([cdb polish, 11 Dec, bridges review items 7, 9] a run that stops short of a deck runs on to the deck's end (the
    //  gorge bridge's north end had ~10 m with no parapet), and no run's 20 m pad reaches onto a deck (the Sky Bridges'
    //  timber rail had stood on the model's walkway beside its own railing))
    const deckEnds = (e) => { const s = [], t = []; for (const [p, q] of e.bridges || []) { s.push(p); t.push(q); } return { s, t }; };
    const out = rails.map((r) => { const e = G.byId.get(r.edge), { s: starts, t: ends } = deckEnds(e);
      let i0 = r.i0, i1 = r.i1;
      for (const p of starts) if (p > i1 && p <= i1 + 3) i1 = p;
      for (const q of ends) if (q < i0 && q >= i0 - 3) i0 = q;
      let a = Math.max(0, i0 - 2), b = Math.min(e.n, i1 + 2);
      for (const q of ends) if (q <= i0 && q > a) a = q;
      for (const p of starts) if (p >= i1 && p < b) b = p;
      return { ...r, hw: (json.widths[e.kind] || 7) / 2, path: Array.from({ length: b - a + 1 }, (_, k) => [+e.lat[a + k].toFixed(7), +e.lon[a + k].toFixed(7), +e.ele[a + k].toFixed(2)]) }; });
    writeFileSync(railPath, JSON.stringify({ note: 'tools/longvalley/qc_longvalley.mjs --write-rails: the drops beside the ways, each with its parapet (lv_rails, js/world/toolbox/landmarks/longvalley/common.js)', rails: out }) + '\n');
  }
  let have = []; try { have = JSON.parse(readFileSync(railPath, 'utf8')).rails; } catch { /* none yet */ }
  const covered = (r) => have.some((h) => h.edge === r.edge && h.side === r.side && h.i0 <= r.i0 + 2 && h.i1 >= r.i1 - 2);
  for (const r of rails) if (!covered(r)) { const e = G.byId.get(r.edge); add('unguardedDrop', 'fail', [e.lat[r.i0], e.lon[r.i0]], `${r.name}: ${((r.i1 - r.i0) * 10).toFixed(0)} m of drop on the ${r.side > 0 ? 'right' : 'left'} with no parapet`); }
  // the sun over a ride (graph-world.js _tickRideDay's easing, 1 s steps): a 45 km loop at 30 km/h, the plan cut to
  // 36 km at the halfway point (a shortcut)
  {
    let f = null, worstEl = 0, worstEx = 0, prev = null;
    const v = 30 / 3.6;
    for (let t = 0; t < 45000 / v; t += 1) {
      const ridden = t * v, planned = ridden < 22500 ? 45000 : 36000;
      const target = rideFraction(ridden, planned, 0);
      f = f == null ? target : f + (target - f) * Math.min(1, 1 / 60);
      const d = dayAt(f, RIDE_DAY);
      if (prev) { worstEl = Math.max(worstEl, Math.abs(d.elev - prev.elev)); worstEx = Math.max(worstEx, Math.abs(d.exposure - prev.exposure)); }
      prev = d;
    }
    if (worstEl > 0.5) add('sunContinuity', 'fail', null, `the sun moved ${worstEl.toFixed(2)}° in one second`);
    if (worstEx > 0.01) add('sunContinuity', 'fail', null, `the exposure moved ${worstEx.toFixed(3)} in one second`);
  }
  return { findings, rails, pounds };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const args = process.argv.slice(2);
  const { findings, rails, pounds } = runChecks({ writeRails: args.includes('--write-rails') });
  const out = args.includes('--json') ? args[args.indexOf('--json') + 1] : ROOT + 'tools/.cache/qc/longvalley/qc-longvalley.json';
  mkdirSync(out.replace(/[^/]+$/, ''), { recursive: true });
  writeFileSync(out, JSON.stringify(findings, null, 1));
  const by = {}; for (const f of findings) (by[f.check] ||= []).push(f);
  console.log(`Long Valley checks: ${findings.filter((f) => f.severity === 'fail').length} fail, ${findings.filter((f) => f.severity === 'warn').length} warn · ${rails.length} drops needing a parapet`);
  console.log(`  canal pounds drawn: ${pounds.length}, widest spread ${(Math.max(0, ...pounds.map((p) => p.spread)) * 100).toFixed(1)} cm (${pounds.map((p) => p.level).join(' / ')} m)`);
  for (const [k, list] of Object.entries(by)) { console.log(`  ${k}: ${list.length}`); for (const f of list.slice(0, 4)) console.log(`    ${f.severity} ${f.note}`); }
  // (--write-rails: the fixer, run as a build step — it reports, the build goes on; the check itself fails on any fail)
  process.exit(!args.includes('--write-rails') && findings.some((f) => f.severity === 'fail') ? 1 : 0);
}
