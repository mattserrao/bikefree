// The glasshouse in winter dress (js/world/toolbox/structures/glasshouse-winter.js) on Pittsburgh's Oakland lap: it builds, nothing stands or hangs where the rider and the chase camera go, and it is drawn only from near by.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { buildCatalogRoute } from '../js/routes.js';
import { makeProjection, makeRouteIndex } from '../js/world/geo.js';
import { drain } from '../js/world/toolbox/core/jobs.js';
import { makeGlasshousePads, inRing } from '../js/world/toolbox/structures/glasshouse-pads.js';
import { buildWinter } from '../js/world/toolbox/structures/glasshouse-winter.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/pghoakland.json')), item = JSON.parse(read('routes/catalog.json')).find((r) => r.id === 'pghoakland'), route = buildCatalogRoute(read('routes/parks/pghoakland.gpx'), item);
const mid = (a) => { let l = Infinity, h = -Infinity; for (const x of a) { l = Math.min(l, x); h = Math.max(h, x); } return (l + h) / 2; }, proj = makeProjection(mid(route.lat), mid(route.lon)), index = makeRouteIndex(route, proj), pads = makeGlasshousePads(S, proj, route, index);
const group = new THREE.Group(), out = { meshes: [] }, spec = S.glasshouses[0], host = { route, index, D: { proj }, group, night: { value: 1 }, qualityKey: 'high', landscape: { heightAt: (x, z) => pads.at(x, z)?.y ?? 281 }, light: { u: { uSlMap: {}, uSlBox: {}, uSlK: {} }, spot() {} } };
const built = drain(buildWinter(host, spec, out, { value: 0 })), F = built.F, way = []; for (let i = 0; i < route.dist.length; i++) if (route.dist[i] > spec.pathM[0] - 5 && route.dist[i] < spec.pathM[1] + 5) way.push({ ...F.toUV(index.xs[i], index.zs[i]), y: route.ele[i], s: route.dist[i] });
/** A point against the way: metres off its middle, height over it. */
const off = (x, y, z) => { const q = F.toUV(x, z); let d = 1e9, h = 0, s = 0; for (let k = 1; k < way.length; k++) { const a = way[k - 1], b = way[k], du = b.u - a.u, dv = b.v - a.v, t = Math.max(0, Math.min(1, ((q.u - a.u) * du + (q.v - a.v) * dv) / (du * du + dv * dv || 1))), e = Math.hypot(a.u + du * t - q.u, a.v + dv * t - q.v); if (e < d) { d = e; h = y - a.y; s = a.s; } } return { d, h, s }; };

test('winter glasshouse: five doors, two of them grand, planted and lit', () => { assert.equal(built.doors, 5); assert.ok(built.plants > 5000 && built.bulbs > 20000 && built.visitors > 40, JSON.stringify([built.plants, built.bulbs, built.visitors])); });
test('winter glasshouse: nothing in the way of the rider or the chase camera', () => {
  const bad = {}, v = new THREE.Vector3(), seen = (name, x, y, z) => { const o = off(x, y, z); if (o.d < 3.7 && o.h > .45 && o.h < 5.4) (bad[name] ||= []).push(`${o.s.toFixed(0)} m, ${o.d.toFixed(1)} m off, ${o.h.toFixed(1)} m up`); };
  for (const m of out.meshes) { if (m.isInstancedMesh || /glass|floor|water|name/.test(m.name)) continue; const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i += 2) seen(m.name, p.getX(i), p.getY(i), p.getZ(i)); }
  const m4 = new THREE.Matrix4(); for (const m of out.meshes) if (m.isInstancedMesh && /plants: \w+ far/.test(m.name)) { const p = m.geometry.attributes.position; for (let k = 0; k < m.count; k++) { m.getMatrixAt(k, m4); if (off(m4.elements[12], 0, m4.elements[14]).d > 17) continue; for (let i = 0; i < p.count; i += 5) { v.fromBufferAttribute(p, i).applyMatrix4(m4); seen(m.name, v.x, v.y, v.z); } } }
  // (straight pieces between their ends too: a string or a hoop is a run of points)
  assert.deepEqual(Object.fromEntries(Object.entries(bad).map(([k, l]) => [k, [l.length, ...l.slice(0, 3)]])), {});
});
test('winter glasshouse: drawn whole near by, a shell from further off, not at all from the city', () => {
  const cam = new THREE.PerspectiveCamera(60, 1.7, .1, 5000), from = (u, v) => { const q = F.toXZ(u, v); cam.position.set(q.x, 286, q.z); cam.updateMatrixWorld(); built.tick(.016, cam, 900); const g = built.group; return { on: g.visible, tris: g.visible ? g.children.reduce((a, m) => a + (m.visible && m.isMesh ? (m.geometry.index?.count || 0) / 3 * (m.isInstancedMesh ? m.count : 1) : 0), 0) : 0 }; };
  assert.ok(inRing(F.foot, -187, 80)); const inside = from(-187, 80), far = from(-187, 700), city = from(-187, 3000); assert.ok(inside.tris > 3e5 && inside.tris < 1.9e6, `${inside.tris}`); assert.ok(far.on && far.tris < 2.2e5, `${far.tris}`); assert.equal(city.on, false);
});
