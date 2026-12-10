#!/usr/bin/env node
// Long Valley's junctions (user, 9 Dec 2026: "review all intersections on the long valley map and ensure the intersections
// are smooth and do not have improper connections"), offline on the committed graph (routes/cities/longvalley.json):
//
//   armAngle      two arms of a junction leaving within 28° of each other (they run on top of each other: a merge, not a
//                 junction)
//   armHeight     an arm's first sample off the node's height by more than 0.4 m, or its first 12 m steeper than 14 %
//                 (a step or a ramp at the mouth)
//   armKink       an arm turning more than 35° within its first 40 m (a jog at the mouth)
//   cornerSharp   a two-way node (a bend between two edges) sharper than 100° between them
//   nodeCluster   two junctions within 30 m of each other (a junction split in two, a short dog-leg)
//   shortEdge     an edge under 25 m between two junctions
//   crossing      two ways crossing without a node (neither a bridge's or a tunnel's span over the other)
//   nearMiss      a way passing within its half width + 4 m of another's node or samples without meeting it (a road
//                 that touches another but doesn't connect), away from the ends of a junction's own arms
//   deadEnd       a node with one way (listed; a planned end — the lighthouse, a summit loop's spur — is allowed by name)
//
//   node tools/longvalley/qc_junctions.mjs [--json out.json]
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { decodeGraph } from '../../js/graph.js';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const json = JSON.parse(readFileSync(ROOT + 'routes/cities/longvalley.json', 'utf8'));
const G = decodeGraph(json);
const O = json.origin, KY = 110540, KX = 111320 * Math.cos(O.lat * Math.PI / 180);
const P = (lat, lon) => ({ x: (lon - O.lon) * KX, z: -(lat - O.lat) * KY });
const W = { primary: 12, secondary: 10, tertiary: 8, residential: 7, unclassified: 6, path: 3, track: 4, ...(json.widths || {}) };
const half = (e) => (W[e.kind] || 7) / 2;
for (const e of G.edges) { e.p = Array.from(e.lat, (la, i) => P(la, e.lon[i])); e.cum = [0]; for (let i = 1; i <= e.n; i++) e.cum.push(e.cum[i - 1] + Math.hypot(e.p[i].x - e.p[i - 1].x, e.p[i].z - e.p[i - 1].z)); e.len = e.cum[e.n]; }
const nodeP = new Map([...G.nodes.values()].map((n) => [n.id, { ...P(n.lat, n.lon), y: n.ele, n }]));
const arms = new Map(); for (const id of nodeP.keys()) arms.set(id, []);
for (const e of G.edges) { arms.get(e.from)?.push({ e, rev: false }); arms.get(e.to)?.push({ e, rev: true }); }
// a point d m along an arm from its node, and its height
const along = (a, d) => {
  const { e, rev } = a, s = rev ? e.len - d : d, S = Math.max(0, Math.min(e.len, s));
  let i = 0; while (i < e.n - 1 && e.cum[i + 1] < S) i++;
  const f = (S - e.cum[i]) / Math.max(e.cum[i + 1] - e.cum[i], 1e-6);
  return { x: e.p[i].x + (e.p[i + 1].x - e.p[i].x) * f, z: e.p[i].z + (e.p[i + 1].z - e.p[i].z) * f, y: e.ele[i] + (e.ele[i + 1] - e.ele[i]) * f };
};
const head = (a, d0, d1) => { const p = along(a, d0), q = along(a, d1); return Math.atan2(q.x - p.x, q.z - p.z); };
const dAng = (a, b) => { let d = Math.abs(a - b) % (2 * Math.PI); if (d > Math.PI) d = 2 * Math.PI - d; return d * 180 / Math.PI; };
const inSpan = (e, i) => e.bridges.some(([a, b]) => i >= a - 1 && i <= b + 1);
const DEAD_OK = /Phare|Pic|Belv|Cratère|Lighthouse|Tour du Phare|Môle/;

const issues = [];
const add = (kind, where, detail, extra = {}) => issues.push({ kind, where, detail, ...extra });
for (const [id, N] of nodeP) {
  const A = arms.get(id), nm = N.n.name || id;
  if (A.length === 1) { if (!DEAD_OK.test(nm) && !DEAD_OK.test(A[0].e.name)) add('deadEnd', nm, `${A[0].e.name} ends here`, { node: id }); continue; }
  for (const a of A) {
    const p0 = along(a, 0), p12 = along(a, Math.min(12, a.e.len));
    if (Math.abs(p0.y - N.y) > .4) add('armHeight', nm, `${a.e.name} starts ${(p0.y - N.y).toFixed(2)} m off the node`, { node: id });
    const g = Math.abs(p12.y - p0.y) / Math.min(12, a.e.len); if (g > .14) add('armHeight', nm, `${a.e.name}: ${(g * 100).toFixed(0)} % in its first 12 m`, { node: id });
    if (a.e.len > 45) { const k = dAng(head(a, 0, 10), head(a, 15, 40)); if (k > 35) add('armKink', nm, `${a.e.name} turns ${k.toFixed(0)}° within 40 m of the node`, { node: id }); }
  }
  if (A.length === 2) {
    const between = dAng(head(A[0], 0, 12), head(A[1], 0, 12));   // (180: straight on)
    if (between < 100) add('cornerSharp', nm, `${A[0].e.name} → ${A[1].e.name}: a ${(180 - between).toFixed(0)}° turn`, { node: id });
  }
  for (let i = 0; i < A.length; i++) for (let j = i + 1; j < A.length; j++) {
    const d = dAng(head(A[i], 0, 15), head(A[j], 0, 15));
    if (d < 28) add('armAngle', nm, `${A[i].e.name} and ${A[j].e.name} leave ${d.toFixed(0)}° apart`, { node: id });
  }
  for (const [id2, M] of nodeP) if (id2 > id && Math.hypot(M.x - N.x, M.z - N.z) < 30) add('nodeCluster', nm, `${(M.n.name || id2)} is ${Math.hypot(M.x - N.x, M.z - N.z).toFixed(0)} m away`, { node: id });
}
for (const e of G.edges) if (e.len < 25 && arms.get(e.from).length > 2 && arms.get(e.to).length > 2) add('shortEdge', e.name, `${e.len.toFixed(0)} m between two junctions`, { edge: e.id });
// crossings without a node, and near misses
const segs = []; for (const e of G.edges) for (let i = 0; i < e.n; i++) segs.push({ e, i });
const X = (a, b, c, d) => { const r = (b.x - a.x) * (d.z - c.z) - (b.z - a.z) * (d.x - c.x); if (Math.abs(r) < 1e-9) return null; const t = ((c.x - a.x) * (d.z - c.z) - (c.z - a.z) * (d.x - c.x)) / r, u = ((c.x - a.x) * (b.z - a.z) - (c.z - a.z) * (b.x - a.x)) / r; return t > 0 && t < 1 && u > 0 && u < 1 ? { t, u } : null; };
const near = (p, a, b) => { const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.z - a.z) * dz) / l2)); return Math.hypot(a.x + dx * t - p.x, a.z + dz * t - p.z); };
const seen = new Set();
for (let s = 0; s < segs.length; s++) for (let r = s + 1; r < segs.length; r++) {
  const A = segs[s], B = segs[r]; if (A.e === B.e) continue;
  const a0 = A.e.p[A.i], a1 = A.e.p[A.i + 1], b0 = B.e.p[B.i], b1 = B.e.p[B.i + 1];
  if (Math.max(a0.x, a1.x) < Math.min(b0.x, b1.x) - 20 || Math.max(b0.x, b1.x) < Math.min(a0.x, a1.x) - 20 || Math.max(a0.z, a1.z) < Math.min(b0.z, b1.z) - 20 || Math.max(b0.z, b1.z) < Math.min(a0.z, a1.z) - 20) continue;
  const shared = [A.e.from, A.e.to].filter((n) => n === B.e.from || n === B.e.to);
  // distance from each to the shared node (crossings and touches at the mouth of a junction are its own)
  const nearShared = (p) => shared.some((n) => Math.hypot(p.x - nodeP.get(n).x, p.z - nodeP.get(n).z) < 45);
  const hit = X(a0, a1, b0, b1);
  if (hit) {
    const p = { x: a0.x + (a1.x - a0.x) * hit.t, z: a0.z + (a1.z - a0.z) * hit.t }, ya = A.e.ele[A.i] + (A.e.ele[A.i + 1] - A.e.ele[A.i]) * hit.t, yb = B.e.ele[B.i] + (B.e.ele[B.i + 1] - B.e.ele[B.i]) * hit.u;
    if (nearShared(p)) continue;
    if ((inSpan(A.e, A.i) || inSpan(B.e, B.i)) && Math.abs(ya - yb) > 4) continue;
    const k = `x${A.e.id}${B.e.id}`; if (seen.has(k)) continue; seen.add(k);
    add('crossing', `${A.e.name} × ${B.e.name}`, `cross without a junction (heights ${ya.toFixed(1)} / ${yb.toFixed(1)} m)`, { x: p.x, z: p.z });
    continue;
  }
  const lim = Math.max(half(A.e), half(B.e)) + 4;
  for (const [p, oth] of [[a0, [b0, b1]], [a1, [b0, b1]], [b0, [a0, a1]], [b1, [a0, a1]]]) {
    const d = near(p, oth[0], oth[1]);
    if (d < lim && !nearShared(p)) {
      if ((inSpan(A.e, A.i) || inSpan(B.e, B.i))) break;
      const k = `n${A.e.id}${B.e.id}`; if (seen.has(k)) break; seen.add(k);
      add('nearMiss', `${A.e.name} / ${B.e.name}`, `${d.toFixed(1)} m apart without meeting`, { x: p.x, z: p.z });
      break;
    }
  }
}
const by = {}; for (const i of issues) (by[i.kind] ||= []).push(i);
console.log(`Long Valley junctions: ${nodeP.size} nodes (${[...arms.values()].filter((a) => a.length >= 3).length} junctions), ${G.edges.length} ways`);
for (const [k, l] of Object.entries(by)) { console.log(`\n${k} (${l.length})`); for (const i of l) console.log(`  ${i.where}: ${i.detail}`); }
if (!issues.length) console.log('no issues');
if (opt('--json')) writeFileSync(opt('--json'), JSON.stringify(issues, null, 1));
process.exitCode = issues.some((i) => i.kind !== 'deadEnd') ? 1 : 0;
if (args.includes('--table')) for (const [id, N] of nodeP) {
  const A = arms.get(id); if (A.length < 2) continue;
  let mn = 180; for (let i = 0; i < A.length; i++) for (let j = i + 1; j < A.length; j++) mn = Math.min(mn, dAng(head(A[i], 0, 15), head(A[j], 0, 15)));
  const kink = Math.max(...A.map((a) => (a.e.len > 45 ? dAng(head(a, 0, 10), head(a, 15, 40)) : 0)));
  const dy = Math.max(...A.map((a) => Math.abs(along(a, 0).y - N.y)));
  console.log(`${id.padEnd(4)} ${String(A.length)} min ${mn.toFixed(0).padStart(3)}° kink ${kink.toFixed(0).padStart(3)}° dy ${dy.toFixed(2)}  ${N.n.name}`);
}
