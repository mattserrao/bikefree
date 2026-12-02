#!/usr/bin/env node
// Long Valley's own checks (Project doc claude/long-valley-plan.md §5: "every new kind of object gets a QC check"),
// offline on the committed map files — the graph (routes/cities/longvalley.json) and its ground grid — so they run in
// `npm test` with no cache and no browser:
//
//   grade          the steepest 50 m of every way ≤ 12 % (fail over 13 %)
//   unguardedDrop  a drop beside a way's edge (> 3 m within 3 m, or > 6 m within 8 m) with nothing to stop a rider:
//                  the spans are written to tools/longvalley/rails.json, and the map's parapets (lv_rails,
//                  js/world/toolbox/city/longvalley/common.js) are built from that list — the check passes only when
//                  every drop has its rail (the fixer: --write-rails)
//   bridgeDeck     the ground under each deck's middle at least 5 m below it (a bridge over something; 0.5 m for a
//                  short one, under 70 m, over the canal or a stream)
//   tunnelCover    the hill over each tunnel's middle at least 6 m above its road
//   lakeBank       the lake's banks above its level all round (no water spilling out of its bowl)
//   waterOverWay   no way below the sea (0 m + 0.8) or in the lake
//   canalLevel     the canal's water (its pounds' levels, longvalley-heroes.json) at least 0.5 m under the towpath
//                  beside it all along, and under the ground on its far bank (no water over the road or out of its cut)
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
        for (const e of G.edges) for (let i = 0; i <= e.n; i += 2) { const d = Math.hypot((e.lon[i] - lo) * kx, (e.lat[i] - la) * ky); if (d < 20 && (!best || d < best.d)) best = { d, ele: e.ele[i], e, i }; }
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
  // the rails (the fixer writes them; the check holds the map to them)
  const railPath = ROOT + 'tools/longvalley/rails.json';
  if (writeRails) {
    // each run with its line (lat, lon, the road's height) and the way's half width: what the parapet builder needs
    const out = rails.map((r) => { const e = G.byId.get(r.edge), a = Math.max(0, r.i0 - 2), b = Math.min(e.n, r.i1 + 2);
      return { ...r, hw: (json.widths[e.kind] || 7) / 2, path: Array.from({ length: b - a + 1 }, (_, k) => [+e.lat[a + k].toFixed(7), +e.lon[a + k].toFixed(7), +e.ele[a + k].toFixed(2)]) }; });
    writeFileSync(railPath, JSON.stringify({ note: 'tools/longvalley/qc_longvalley.mjs --write-rails: the drops beside the ways, each with its parapet (lv_rails, js/world/toolbox/city/longvalley/common.js)', rails: out }) + '\n');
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
  return { findings, rails };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const args = process.argv.slice(2);
  const { findings, rails } = runChecks({ writeRails: args.includes('--write-rails') });
  const out = args.includes('--json') ? args[args.indexOf('--json') + 1] : ROOT + 'tools/.cache/qc/longvalley/qc-longvalley.json';
  mkdirSync(out.replace(/[^/]+$/, ''), { recursive: true });
  writeFileSync(out, JSON.stringify(findings, null, 1));
  const by = {}; for (const f of findings) (by[f.check] ||= []).push(f);
  console.log(`Long Valley checks: ${findings.filter((f) => f.severity === 'fail').length} fail, ${findings.filter((f) => f.severity === 'warn').length} warn · ${rails.length} drops needing a parapet`);
  for (const [k, list] of Object.entries(by)) { console.log(`  ${k}: ${list.length}`); for (const f of list.slice(0, 4)) console.log(`    ${f.severity} ${f.note}`); }
  // (--write-rails: the fixer, run as a build step — it reports, the build goes on; the check itself fails on any fail)
  process.exit(!args.includes('--write-rails') && findings.some((f) => f.severity === 'fail') ? 1 : 0);
}
