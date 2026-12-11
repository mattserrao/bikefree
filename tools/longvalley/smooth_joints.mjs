#!/usr/bin/env node
// Long Valley's bends between two ways (user, 9 Dec 2026: "ensure the intersections are smooth"): where only two ways
// meet at a node and turn there (Route de la Brume into Combe de Fer, the Pic's switchback roads, the moor's loop), each
// way was smooth on its own but the two met at a hard corner — a kink in the road, the paint and the ride. Here the corner
// is rounded: a circular arc tangent to both ways, the node moved onto the arc's middle and each way's last metres laid
// along it (10 m samples, its heights eased from the way's own to the node's). Idempotent: a rounded node no longer bends.
// Left as they are: the junctions of three or more ways (planJunctions draws their curb returns) and the bridges' and
// tunnels' ends. Kerbrume's old town and the crater's belvedere keep tight corners: a 12 m radius at most there.
//
//   node tools/longvalley/smooth_joints.mjs [--dry]      (a build step: tools/city/longvalley.json buildSteps)
import { splice } from './json_splice.mjs';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../../', import.meta.url)), FILE = ROOT + 'routes/cities/longvalley.json';
const dry = process.argv.includes('--dry');
const text = readFileSync(FILE, 'utf8'), json = JSON.parse(text);
const KL = json.unit?.latlon ?? 1e-6, KE = json.unit?.ele ?? 0.1;
const O = json.origin, KY = 110540, KX = 111320 * Math.cos(O.lat * Math.PI / 180);
const TOWN = /Remparts|Rue Basse|Faubourg|Pavé|Côte|Cratère/;   // (Kerbrume's old town and the crater's belvedere: tight corners, rounded small)
const MIN_BEND = 8, STEP = 10;

const undelta = (a) => { let s = 0; return a.map((v) => (s += v)); };
const redelta = (a) => a.map((v, i) => (i ? v - a[i - 1] : v));
const E = json.edges.map((e) => {
  const lat = undelta(e.lat), lon = undelta(e.lon), ele = undelta(e.ele);
  return { e, P: lat.map((la, i) => ({ x: (lon[i] * KL - O.lon) * KX, z: -(la * KL - O.lat) * KY, y: ele[i] * KE })) };
});
const nodes = new Map(json.nodes.map((n) => [n.id, n]));
const arms = new Map(); for (const r of E) { for (const [id, end] of [[r.e.from, 0], [r.e.to, 1]]) { if (!arms.has(id)) arms.set(id, []); arms.get(id).push({ r, end }); } }
const cum = (P) => { const c = [0]; for (let i = 1; i < P.length; i++) c.push(c[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].z - P[i - 1].z)); return c; };
// a point d m from the arm's node along its way, and the sample index past it (counted from the node)
const at = (P, d) => { const c = cum(P); let i = 0; while (i < P.length - 2 && c[i + 1] < d) i++; const f = Math.min(1, (d - c[i]) / Math.max(c[i + 1] - c[i], 1e-6)); return { x: P[i].x + (P[i + 1].x - P[i].x) * f, z: P[i].z + (P[i + 1].z - P[i].z) * f, y: P[i].y + (P[i + 1].y - P[i].y) * f, i: i + 1 }; };
const fromNode = (a) => (a.end ? a.r.P.slice().reverse() : a.r.P);
const nearDeck = (a, n) => (a.r.e.bridges || []).some(([s, t]) => (a.end ? t >= a.r.P.length - 1 - n : s <= n));

const log = [];
for (const [id, list] of arms) {
  if (list.length !== 2 || nodes.get(id).round) continue;   // (a node rounded before: its "round" is the arc's radius)
  const [a, b] = list; if (a.r === b.r) continue;
  const nm = `${a.r.e.name} / ${b.r.e.name}`;
  const PA = fromNode(a), PB = fromNode(b), N = PA[0];
  const LA = cum(PA).at(-1), LB = cum(PB).at(-1);
  const ua = at(PA, Math.min(20, LA * .3)), ub = at(PB, Math.min(20, LB * .3));
  const da = { x: ua.x - N.x, z: ua.z - N.z }, db = { x: ub.x - N.x, z: ub.z - N.z };
  const la = Math.hypot(da.x, da.z), lb = Math.hypot(db.x, db.z); da.x /= la; da.z /= la; db.x /= lb; db.z /= lb;
  const between = Math.acos(Math.max(-1, Math.min(1, da.x * db.x + da.z * db.z)));   // (π: straight on)
  const bend = 180 - between * 180 / Math.PI;
  // (whether it bends at the node itself: its first metres either side — a rounded node's arc meets it straight)
  const fa = at(PA, 3), fb = at(PB, 3), ca = { x: fa.x - N.x, z: fa.z - N.z }, cb = { x: fb.x - N.x, z: fb.z - N.z };
  const nearBend = 180 - Math.acos(Math.max(-1, Math.min(1, (ca.x * cb.x + ca.z * cb.z) / (Math.hypot(ca.x, ca.z) * Math.hypot(cb.x, cb.z) || 1)))) * 180 / Math.PI;
  if (bend < MIN_BEND || nearBend < MIN_BEND) continue;
  // the fillet: radius by the bend (a gentle bend a wide arc), its tangent length within a third of each way
  const rMax = TOWN.test(a.r.e.name) || TOWN.test(b.r.e.name) ? 12 : 140;
  const half = between / 2, tanL = Math.min(LA * .33, LB * .33, 40, 14 + bend * .4, rMax / Math.tan(half));
  const R = tanL * Math.tan(half);
  const A = at(PA, tanL), B = at(PB, tanL);
  if (nearDeck(a, A.i + 1) || nearDeck(b, B.i + 1)) { log.push(`skip ${nm} (a deck's end)`); continue; }
  // the arc's centre: along the bisector from N, R / sin(half) out
  const bis = { x: da.x + db.x, z: da.z + db.z }, bl = Math.hypot(bis.x, bis.z); bis.x /= bl; bis.z /= bl;
  const C = { x: N.x + bis.x * R / Math.sin(half), z: N.z + bis.z * R / Math.sin(half) };
  const angA = Math.atan2(A.z - C.z, A.x - C.x), angB = Math.atan2(B.z - C.z, B.x - C.x);
  let sweep = angB - angA; while (sweep > Math.PI) sweep -= 2 * Math.PI; while (sweep < -Math.PI) sweep += 2 * Math.PI;
  const M = { x: C.x + Math.cos(angA + sweep / 2) * R, z: C.z + Math.sin(angA + sweep / 2) * R, y: N.y };
  // each half of the arc (the way's end from its point A to M), 10 m samples, heights eased A → node
  const half_arc = (P0, ang0, dir) => {
    const L = Math.abs(sweep / 2) * R, n = Math.max(1, Math.round(L / Math.min(STEP, R * .3))), out = [];   // (a tight arc in short steps)
    for (let k = 0; k <= n; k++) { const t = k / n, g = ang0 + dir * sweep / 2 * t; out.push({ x: C.x + Math.cos(g) * R, z: C.z + Math.sin(g) * R, y: P0.y + (N.y - P0.y) * (t * t * (3 - 2 * t)) }); }
    return out;   // (A … M)
  };
  const arcA = half_arc(A, angA, 1), arcB = half_arc(B, angB, -1);
  arcA[arcA.length - 1] = arcB[arcB.length - 1] = M;
  // the ways' new samples: their far part as it was, then the arc to the node (in each way's own order)
  const rebuild = (arm, P, X, arc) => {
    const keep = P.slice(X.i);                       // from the node out: the samples past A
    // ([10 Dec, audit item 6] the first sample past A dropped when A lands just short of it: the arc's end then a 0.2–
    //  2.5 m step to it, and the drawn Catmull-Rom curve folded back over that stub — the Voie des Colonnes' shoulder
    //  twisted under the ground there, a 0.5 m bare step at the road's edge. A then carries straight on to the next)
    if (keep.length > 1 && Math.hypot(keep[0].x - X.x, keep[0].z - X.z) < STEP * .3) keep.shift();
    const near = arc.slice().reverse();              // M … A
    const fromN = [...near.slice(0, -1), { x: X.x, z: X.z, y: X.y }, ...keep];
    const shift = fromN.length - P.length;
    arm.r.P = arm.end ? fromN.slice().reverse() : fromN;
    // the decks' sample ranges move with the samples added or dropped at the node's end
    if (!arm.end && arm.r.e.bridges) arm.r.e.bridges = arm.r.e.bridges.map(([s, t]) => [s + shift, t + shift]);
  };
  rebuild(a, PA, A, arcA); rebuild(b, PB, B, arcB);
  // the node onto the arc
  const n = nodes.get(id); n.lat = +(O.lat - M.z / KY).toFixed(6); n.lon = +(O.lon + M.x / KX).toFixed(6); n.round = +R.toFixed(1);
  log.push(`${nm}: ${bend.toFixed(0)}° bend → arc R ${R.toFixed(0)} m (${(2 * tanL).toFixed(0)} m), node moved ${Math.hypot(M.x - N.x, M.z - N.z).toFixed(1)} m`);
}
for (const r of E) {
  const lat = r.P.map((p) => Math.round((O.lat - p.z / KY) / KL)), lon = r.P.map((p) => Math.round((O.lon + p.x / KX) / KL)), ele = r.P.map((p) => Math.round(p.y / KE));
  // (the ends exactly on their nodes)
  for (const [id, i] of [[r.e.from, 0], [r.e.to, r.P.length - 1]]) { const n = nodes.get(id); lat[i] = Math.round(n.lat / KL); lon[i] = Math.round(n.lon / KL); }
  r.e.lat = redelta(lat); r.e.lon = redelta(lon); r.e.ele = redelta(ele);
}
console.log(log.length ? log.join('\n') : 'no bends to round');
if (!dry && log.some((l) => !l.startsWith('skip'))) {
  // (written in the file's own compact form, the rest of it untouched: only "nodes" and "edges" replaced)
  const out = splice(text, { nodes: json.nodes, edges: json.edges });
  if (out === text) throw new Error('smooth_joints: nodes/edges not found in the file\'s layout');
  writeFileSync(FILE, out);
  console.log('→ routes/cities/longvalley.json');
}
