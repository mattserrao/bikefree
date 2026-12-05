#!/usr/bin/env node
// NYC: the Central Park Full Loop's elevation profile as ridden (the preset's traversals laid end to end, 10 m samples):
// total climb, the steepest grade (over 10 m and over 50 m), and the two named hills — Harlem Hill (the north end,
// West Drive climbing from the Harlem Meer's corner) and Cat Hill (East Drive, ~72nd–79th St).
//   node tools/nyc_profile.mjs [preset-id] [--json out.json]
import { readFileSync, writeFileSync } from 'node:fs';
import { decodeGraph } from '../js/graph.js';

const json = JSON.parse(readFileSync(new URL('../routes/cities/nyc.json', import.meta.url), 'utf8'));
const args = process.argv.slice(2), jo = args.indexOf('--json'), out = jo >= 0 ? args.splice(jo, 2)[1] : null;
const id = (args[0] && !args[0].startsWith('--') && process.argv[1]?.endsWith('nyc_profile.mjs')) ? args[0] : 'nyc-full-loop';
export function loopProfile(j = json, presetId = id) {
  const G = decodeGraph(j), byId = new Map(G.edges.map((e) => [e.id, e]));
  const pr = j.presets.find((p) => p.id === presetId);
  const lat = [], lon = [], ele = [], name = [];
  for (const k of pr.path) {
    const e = byId.get(k.slice(0, -1)), fwd = k.endsWith('+');
    for (let q = 0; q <= e.n; q++) { const i = fwd ? q : e.n - q; if (q === 0 && ele.length) continue; lat.push(e.lat[i]); lon.push(e.lon[i]); ele.push(e.ele[i]); name.push(e.name); }
  }
  return { lat, lon, ele, name };
}
const grade = (ele, i, span) => { const h = Math.max(1, Math.round(span / 20)), a = Math.max(0, i - h), b = Math.min(ele.length - 1, i + h); return (ele[b] - ele[a]) / ((b - a) * 10) * 100; };
/** A climb: the longest stretch round the steepest point in [i0, i1] that keeps climbing (5 % tolerance of a flat 30 m). */
function hill(P, i0, i1) {
  let lo = i0, hi = i0;
  // the lowest point, then the highest after it, in the window
  for (let i = i0; i <= i1; i++) if (P.ele[i] < P.ele[lo]) lo = i;
  hi = lo; for (let i = lo; i <= i1; i++) if (P.ele[i] > P.ele[hi]) hi = i;
  // the climb's body: from its last point within 5 % of the bottom to its first within 8 % of the top (no flat run-in
  // or run-out on either end)
  const full = P.ele[hi] - P.ele[lo];
  let b = hi; for (let i = lo; i <= hi; i++) if (P.ele[i] >= P.ele[lo] + 0.92 * full) { b = i; break; }
  let a = lo; for (let i = b; i >= lo; i--) if (P.ele[i] <= P.ele[lo] + 0.05 * full) { a = i; break; }
  lo = a; hi = b;
  const rise = P.ele[hi] - P.ele[lo], len = (hi - lo) * 10;
  let max = 0; for (let i = lo; i <= hi; i++) max = Math.max(max, grade(P.ele, i, 50));
  return { fromM: lo * 10, toM: hi * 10, lengthM: len, riseM: +rise.toFixed(1), avg: +(rise / Math.max(1, len) * 100).toFixed(1), max50: +max.toFixed(1), at: [P.lat[lo], P.lon[lo]] };
}
export function summary(P) {
  let climb = 0, max10 = 0, max50 = 0, min50 = 0;
  for (let i = 1; i < P.ele.length; i++) if (P.ele[i] > P.ele[i - 1]) climb += P.ele[i] - P.ele[i - 1];
  for (let i = 0; i < P.ele.length; i++) { const g = i ? (P.ele[i] - P.ele[i - 1]) * 10 : 0; max10 = Math.max(max10, Math.abs(g)); max50 = Math.max(max50, grade(P.ele, i, 50)); min50 = Math.min(min50, grade(P.ele, i, 50)); }
  // Harlem Hill: West Drive north of 106th St (lat > 40.796); Cat Hill: East Drive between 72nd and 80th (40.770–40.779)
  const idx = (f) => { const r = []; P.lat.forEach((la, i) => { if (f(la, P.lon[i], P.name[i])) r.push(i); }); return r; };
  const hh = idx((la, lo, n) => la > 40.7955), ch = idx((la, lo, n) => la > 40.7695 && la < 40.7790 && /East Drive/.test(n));
  return { lengthM: (P.ele.length - 1) * 10, climbM: +climb.toFixed(1), minEle: Math.min(...P.ele), maxEle: Math.max(...P.ele), maxGrade10: +max10.toFixed(1), maxGrade50: +max50.toFixed(1), maxDescent50: +min50.toFixed(1),
    harlemHill: hh.length ? hill(P, hh[0], hh.at(-1)) : null, catHill: ch.length ? hill(P, ch[0], ch.at(-1)) : null };
}
if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split('/').pop())) {
  const P = loopProfile(), s = summary(P);
  console.log(JSON.stringify(s, null, 1));
  // the profile every 200 m
  const rows = []; for (let i = 0; i < P.ele.length; i += 20) rows.push(`${(i / 100).toFixed(1).padStart(5)} km ${P.ele[i].toFixed(1).padStart(5)} m  ${P.lat[i].toFixed(5)},${P.lon[i].toFixed(5)}  ${P.name[i]}`);
  console.log(rows.join('\n'));
  if (out) writeFileSync(out, JSON.stringify({ summary: s, ele: P.ele, lat: P.lat, lon: P.lon }, null, 0));
}
