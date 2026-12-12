#!/usr/bin/env node
// Port-Lanterne's Môle as a ride (user, 9 Dec 2026: "the road to the lighthouse … is disconnected and should be fixed. As
// well as make the road out a rideable option"): a way out along the breakwater from Quai des Lanternes to the green
// light at its end — "Jetée du Môle", a path ridden out and back (a dead end: the U-turn under the light).
//   - Quai des Lanternes is split where the breakwater's line meets it (a new junction);
//   - the way runs from there across the quay, down to the breakwater's deck (3 m, coast.js), along it to 9 m short of
//     the light; its samples over the water are a deck (no ground filled under it) that the landmark draws
//     (profile.modelBridges: no slab sides, parapets or piers of the world's own on it).
// Idempotent: nothing happens when the way is there. A build step (tools/city/longvalley.json buildSteps), after
// smooth_joints.mjs; then the routes (tools/pgh_routes.mjs --city longvalley --write) find it like any other way.
//   node tools/longvalley/mole_spur.mjs [--dry]
import { splice } from './json_splice.mjs';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../../', import.meta.url)), FILE = ROOT + 'routes/cities/longvalley.json';
const dry = process.argv.includes('--dry');
const NAME = 'Jetée du Môle';
const text = readFileSync(FILE, 'utf8'), json = JSON.parse(text);
if (json.edges.some((e) => e.name === NAME)) { console.log(`${NAME}: already there`); process.exit(0); }
const KL = json.unit?.latlon ?? 1e-6, KE = json.unit?.ele ?? 0.1;
// (tools/longvalley's own frame: x east, y north, metres from layout.ORIGIN — the placements' numbers)
const O = { lat: 44.30, lon: -3.50 }, KY = 110540, KX = 111320 * Math.cos(O.lat * Math.PI / 180);
const toXY = (lat, lon) => ({ x: (lon - O.lon) * KX, y: (lat - O.lat) * KY });
const toLL = (x, y) => [O.lat + y / KY, O.lon + x / KX];
// the breakwater (tools/longvalley/placements/coast.py: m0 at the shore, m1 its end; its deck at 3 m: coast.js)
const M0 = { x: 342, y: 1700 }, M1 = { x: 225, y: 1760 }, DECK = 3.0;
const ux = (M0.x - M1.x), uy = (M0.y - M1.y), ul = Math.hypot(ux, uy), U = { x: ux / ul, y: uy / ul };   // (out → shore)

const undelta = (a) => { let s = 0; return a.map((v) => (s += v)); };
const redelta = (a) => a.map((v, i) => (i ? v - a[i - 1] : v));
const dec = (e) => { const la = undelta(e.lat), lo = undelta(e.lon), el = undelta(e.ele); return la.map((v, i) => ({ ...toXY(v * KL, lo[i] * KL), z: el[i] * KE })); };
const enc = (e, P) => { e.lat = redelta(P.map((p) => Math.round(toLL(p.x, p.y)[0] / KL))); e.lon = redelta(P.map((p) => Math.round(toLL(p.x, p.y)[1] / KL))); e.ele = redelta(P.map((p) => Math.round(p.z / KE))); };

// where the breakwater's line, run on toward the shore, meets Quai des Lanternes
let best = null;
for (const e of json.edges) {
  if (e.name !== 'Quai des Lanternes') continue;
  const P = dec(e);
  for (let i = 3; i < P.length - 3; i++) {
    const t = (P[i].x - M1.x) * U.x + (P[i].y - M1.y) * U.y, off = Math.abs((P[i].x - M1.x) * U.y - (P[i].y - M1.y) * U.x);
    if (t > ul - 5 && (!best || off < best.off)) best = { e, P, i, off, t };
  }
}
if (!best || best.off > 12) throw new Error(`mole_spur: no point of Quai des Lanternes on the breakwater's line (best ${best?.off?.toFixed(1)} m off)`);
const { e: Q, P: QP, i: J } = best;
const ids = new Set(json.edges.map((e) => e.id)), nids = new Set(json.nodes.map((n) => n.id));
const freshE = () => { let k = json.edges.length; while (ids.has(`e${k}`)) k++; ids.add(`e${k}`); return `e${k}`; };
const freshN = () => { let k = json.nodes.length; while (nids.has(`n${k}`)) k++; nids.add(`n${k}`); return `n${k}`; };
// split the quay at J: a new junction
const nJ = freshN(), R = QP[J], [rla, rlo] = toLL(R.x, R.y);
json.nodes.push({ id: nJ, name: `Quai des Lanternes & ${NAME}`, lat: +rla.toFixed(6), lon: +rlo.toFixed(6), ele: Math.round(R.z * 10) / 10 });
const Q2 = { id: freshE(), from: nJ, to: Q.to, name: Q.name, kind: Q.kind, lat: [], lon: [], ele: [] };
const br = Q.bridges || [];
const b1 = br.filter(([, b]) => b <= J), b2 = br.filter(([a]) => a >= J).map(([a, b]) => [a - J, b - J]);
if (br.some(([a, b]) => a < J && b > J)) throw new Error('mole_spur: the split falls on a deck');
enc(Q2, QP.slice(J)); if (b2.length) Q2.bridges = b2;
Q.to = nJ; enc(Q, QP.slice(0, J + 1)); if (b1.length) Q.bridges = b1; else delete Q.bridges;
// the way out: from the quay to the breakwater's root (the deck's height reached at the shore), along it to the light
const end = { x: M1.x + U.x * 9, y: M1.y + U.y * 9 };
const shore = { x: M0.x, y: M0.y };   // (the deck's root: coast.js runs the deck on to the shore from here)
const rootD = Math.hypot(R.x - shore.x, R.y - shore.y), runD = Math.hypot(shore.x - end.x, shore.y - end.y), total = rootD + runD;
const n = Math.max(2, Math.round(total / 10)), P = [];
for (let k = 0; k <= n; k++) {
  const d = total * k / n;
  const p = d <= rootD ? { x: R.x + (shore.x - R.x) * d / rootD, y: R.y + (shore.y - R.y) * d / rootD } : { x: shore.x + (end.x - shore.x) * (d - rootD) / runD, y: shore.y + (end.y - shore.y) * (d - rootD) / runD };
  const f = Math.min(1, d / rootD), s = f * f * (3 - 2 * f);
  P.push({ ...p, z: R.z + (DECK - R.z) * s });
}
const nE = freshN(), [ela, elo] = toLL(end.x, end.y);
json.nodes.push({ id: nE, name: `${NAME} (le feu)`, lat: +ela.toFixed(6), lon: +elo.toFixed(6), ele: DECK });
const S = { id: freshE(), from: nJ, to: nE, name: NAME, kind: 'path', lat: [], lon: [], ele: [] };
enc(S, P);
// every sample but the junction's mouth: a deck — over the water nothing filled under it, and across the quay no
// embankment sloping off its edges into the harbour (the quay's setts and the breakwater are its ground)
const k0 = 2;   // (from 20 m out: the junction at the quay planned as any other — a deck at a node skips it)
S.bridges = [[k0, n]];
json.edges.push(Q2, S);
// the deck drawn by the landmark: no slab, parapets or piers of the world's own (profile.modelBridges)
const mid = toLL((R.x + end.x) / 2, (R.y + end.y) / 2);
// ([cdb polish 2, 12 Dec] once only: the config carries the same entry since the first pass — a full rebuild had doubled it)
const MB = (json.profile.modelBridges ||= []), mb = [+mid[0].toFixed(6), +mid[1].toFixed(6), Math.round(total / 2 + 4)];
if (!MB.some(([a, o]) => Math.abs(a - mb[0]) < 2e-5 && Math.abs(o - mb[1]) < 2e-5)) MB.push(mb);
console.log(`${NAME}: Quai des Lanternes split at sample ${J} of ${Q.id} (${best.off.toFixed(1)} m off the line) → ${nJ}; ${S.id} ${total.toFixed(0)} m (${rootD.toFixed(0)} m across the quay, ${runD.toFixed(0)} m out along the breakwater), deck from sample ${k0}; ${Q2.id} the quay's far part`);
if (!dry) {
  const out = splice(text, { profile: json.profile, nodes: json.nodes, edges: json.edges });
  if (!out.includes(NAME) || !out.includes('"modelBridges"')) throw new Error('mole_spur: the file\'s layout changed');
  writeFileSync(FILE, out);
  console.log('→ routes/cities/longvalley.json');
}
