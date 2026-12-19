#!/usr/bin/env node
// Central Park's code-built landmarks as placed models. [central park, 19 Dec 2026]
// The free-ride NYC map drew them at run time (js/world/toolbox/landmarks/nyc-landmarks.js); the route places kits. This runs that code once, offline, and keeps
// each landmark as an asset pk_<id> of models/nyc/park.json, its origin on its own centre, +x east, +z south (place it with rot 0).
// Those that stand on the map's own levels (the two bridges, Bethesda's terrace) keep metres above the sea: place them with "yAbs": 0.
//   node tools/bake_park_landmarks.mjs      reads tools/sources/centralpark-landmarks.json (landmarks, bridge ways, pools: from the old map)
import { readFileSync, writeFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { MeshBuilder } from '../js/world/toolbox/core/mesh-builder.js';
import { nycLandmarkModels } from '../js/world/toolbox/landmarks/nyc-landmarks.js';
import { orient, centroid, frameOf, makeFrame, inPoly } from '../js/world/toolbox/city/hero-geom.js';

const D = JSON.parse(readFileSync('tools/sources/centralpark-landmarks.json')), [la0, lo0] = [40.782, -73.966], KX = 111320 * Math.cos(la0 * Math.PI / 180);
const local = (la, lo) => ({ x: (lo - lo0) * KX, z: -(la - la0) * 111320 });
const pools = D.pools.map((p) => ({ name: p.name, y: p.y, ring: p.ring.map(([a, o]) => local(a, o)) }));
const edges = D.ways.map((e) => ({ x: e.pts.map((p) => local(p[0], p[1]).x), z: e.pts.map((p) => local(p[0], p[1]).z), ele: e.pts.map((p) => p[2]), bridges: e.bridges, kind: e.kind }));
const poolAt = (x, z) => { const p = pools.find((q) => inPoly(x, z, q.ring)); return p ? p.y : undefined; };
const b64 = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64'), assets = {}, srgb = (v) => Math.round(255 * Math.min(1, Math.max(0, v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055)));
function save(name, S, c) {
  if (!S.i.length) return 0; const n = S.i.length, P = new Int16Array(n * 3), N = new Int8Array(n * 3), C = new Uint8Array(n * 3); let far = 0;
  for (let k = 0; k < n; k++) { const i = S.i[k]; for (let j = 0; j < 3; j++) { const v = S.p[i * 3 + j] - [c.x, 0, c.z][j]; far = Math.max(far, Math.abs(v)); P[k * 3 + j] = Math.round(v * 100); N[k * 3 + j] = Math.round(S.n[i * 3 + j] * 127); C[k * 3 + j] = srgb(S.c[i * 3 + j]); } }
  if (far > 327) throw new Error(`${name}: ${far} m from its centre`);
  assets[name] = { position: b64(P), normal: b64(N), color: b64(C), triangles: n / 3 }; return n / 3;
}
for (const l of D.landmarks) {
  const S = new MeshBuilder(), N = new MeshBuilder(), L = { heightAt: () => 0, pools, edges, poolAt, wOf: () => 3.4, lifeSpots: [], wayDist: () => 40 };
  const rectRing = (c, hl, hw, deg = 0) => { const r = deg * Math.PI / 180; return makeFrame(c, { x: Math.sin(r), z: -Math.cos(r) }, undefined, hl, hw).rect(-hl, hl, -hw, hw); };
  const plan = (q, hl = 15, hw = 10, deg = 0) => { const c = local(...q.center), ring = q.ring?.length >= 4 ? orient(q.ring.map(([a, o]) => local(a, o))) : rectRing(c, hl, hw, deg); return { ring, F: frameOf(ring), c: q.ring ? centroid(ring) : c, g: 0 }; };
  const host = { kits: { get: () => null }, own: (x) => x, group: { add() {} }, world: {} };
  const M = nycLandmarkModels({ S, N, glows: [], plan, ground: () => 0, local, L, Wa: S, host }), id = l.model.replace('nyc_', '') + (l.id ? `_${l.id}` : '');
  if (!M[l.model.replace('nyc_', '')]) { console.log('no model', l.model); continue; }
  M[l.model.replace('nyc_', '')](l); const c = local(...l.center), n = save(`pk_${id}`, S, c), g = save(`pk_${id}-glow`, N, c), ys = S.p.filter((_, i) => i % 3 === 1); let a = 1e9, b = -1e9; for (const y of ys) { a = Math.min(a, y); b = Math.max(b, y); }
  console.log(`pk_${id}`.padEnd(22), `${n} triangles${g ? ` + ${g} lit` : ''}, y ${a.toFixed(1)} to ${b.toFixed(1)}`);
}
writeFileSync('models/nyc/park.json', JSON.stringify({ format: 'bikefree-scenery-1', positionScale: 100, note: 'Central Park’s landmarks, baked from js/world/toolbox/landmarks/nyc-landmarks.js by tools/bake_park_landmarks.mjs', assets }));
