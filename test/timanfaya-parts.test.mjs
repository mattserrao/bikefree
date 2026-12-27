// What the Lanzarote treatment added to the toolbox: a burning volcano, a lava tube with its lake, frozen lava, wine pits, a tuff wall, a camel train. [timanfaya treatment, 25 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { grownAt, fountainPulse } from '../js/world/toolbox/effects/lava-fire.js';
import { riverRows } from '../js/world/toolbox/effects/lava-river.js';
import { tubeAt, wallAt } from '../js/world/toolbox/landscape/lava-tube.js';
import { crustSlab, lump } from '../js/world/toolbox/landscape/lava-sea.js';
import { pitPlaces } from '../js/world/toolbox/landscape/wine-pits.js';
import { bedAt } from '../js/world/toolbox/landscape/shore-rock.js';
import { along, CamelTrains } from '../js/world/toolbox/life/camel-train.js';
import { pansOf } from '../js/world/toolbox/landscape/salt-pans.js';
import { spireAt } from '../js/world/toolbox/landscape/hornitos.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/timanfaya.json'), KEYS = ['lavaFire', 'lavaTube', 'lavaSea', 'winePits', 'shoreRock', 'camelTrain', 'saltPans', 'hornitos'];

test('a fountain grows with the ride and never goes out once it plays', () => {
  const f = S.lavaFire.fountains[0]; assert.equal(grownAt(0, f), 0); assert.equal(grownAt(20000, f), 1); let was = 0; for (let s = 0; s < 20000; s += 50) { const k = grownAt(s, f); assert.ok(k >= was); was = k; } for (let t = 0; t < 200; t += .3) { const p = fountainPulse(t, .4); assert.ok(p > .5 && p <= 1.001); }
});
test('the rivers run downhill, end to end, and keep out of the road', () => {
  for (const r of S.lavaFire.rivers.filter((r) => r.line[0][3] != null)) { for (let i = 1; i < r.line.length; i++) assert.ok(r.line[i][3] <= r.line[i - 1][3] + .25, `${i}: ${r.line[i - 1][3]} → ${r.line[i][3]}`); const R = riverRows(r.line.map(([a, b, w, y]) => [b * 97000, -a * 111320, w, y])); for (const q of R) assert.ok(Number.isFinite(q.x + q.z + q.nx + q.nz + q.u) && q.half > 3); }
});
test('the tube clears the road everywhere and opens into its cavern at the lake', () => {
  const c = S.lavaTube; for (let s = c.fromM; s <= c.toM; s += 5) { const P = tubeAt(s, c); assert.ok(P[0] > 5.6 && P[1] > 5.6 && P[2] > 6, `${s}: ${P}`); const [r, h] = wallAt(.5, P); assert.ok(Math.abs(r) < 1e-6 && h > 6); } const [R, L] = tubeAt((c.lake.fromM + c.lake.toM) / 2, c); assert.ok(L > 28 && R < 12); assert.ok(c.lake.shoreM > 7);
});
test('slabs, rubble and beds are whole', () => {
  for (const o of [crustSlab(3), crustSlab(9, 5, .4, 1), lump(4)]) { assert.equal(o.p.length / 3, o.c.length); for (const v of o.p) assert.ok(Number.isFinite(v)); for (const i of o.i) assert.ok(i >= 0 && i < o.c.length); } for (let h = 0; h < 50; h += .7) { const [b, u] = bedAt(h, 100, 4); assert.ok(b > 0 && u >= 0 && u <= 1); }
});
test('the pits stand clear of the road, a stride from one another; the camels walk their line', () => {
  for (const f of S.winePits.fields) { assert.ok(f.fromLat >= 7.5); const P = pitPlaces(f, 1); assert.ok(P.length > 3000); for (const q of P.slice(0, 400)) assert.ok(q.lat > 7); }
  const L = [{ x: 0, z: 0, u: 0 }, { x: 10, z: 0, u: 10 }, { x: 10, z: 10, u: 20 }]; assert.deepEqual(along(L, 5), { x: 5, z: 0, dx: 1, dz: 0 }); assert.equal(along(L, 99).z, 10); for (const c of S.camelTrain) for (const [, r] of c.path) assert.ok(Math.abs(r) > 12);
});
test('the camel train says where it is, also when the ride begins far away', () => {
  const T = new CamelTrains({ add() {} }, [{ path: [[0, 15], [400, 15]], count: 6, atM: .5 }], { frameAt: (s) => ({ x: s, y: 0, z: 0, fx: 1, fz: 0 }), heightAt: () => 0 }), g = T.sets[0].g;
  T.tick(.02, { x: -9000, y: 2, z: 0 }); T.tick(.02, { x: 150, y: 2, z: 0 }); const s = g.boundingSphere; assert.ok(Math.abs(s.center.x - 186) < 8 && Math.abs(s.center.z - 15) < 1, JSON.stringify(s)); assert.ok(s.radius > 12 && s.radius < 30); T.dispose();
});
test('no salt pan lies on another; a chimney of lava narrows to its lip', () => {
  const [c] = S.saltPans, P = pansOf(c); assert.ok(P.length > 250); for (let i = 0; i < P.length; i++) for (let j = i + 1; j < Math.min(P.length, i + 60); j++) { const a = P[i], b = P[j]; assert.ok(Math.abs(a.u - b.u) >= (a.w + b.w) / 2 || Math.abs(a.v - b.v) >= (a.d + b.d) / 2, `${i} ${j}`); }
  for (let a = 0; a < 6; a += .5) { assert.ok(spireAt(0, a) > spireAt(1, a)); for (let t = 0; t <= 1; t += .1) assert.ok(spireAt(t, a) > .05); } for (const h of S.hornitos) assert.ok(h.lat - h.wideM / 2 > 7, `${h.atM}`);
  for (const r of S.lavaFire.rivers.filter((r) => r.lamp && r.line[0][3] === undefined)) for (const q of r.line) assert.ok(q[2] < 5);
});
test('only Lanzarote asks for any of this (Teide for the frozen lava and its chimneys), and everything it places is in its kit', () => {
  for (const k of KEYS) { assert.ok(SCENE_FIELDS[k] && S[k], k); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'timanfaya.json' && !(f === 'teide.json' && (k === 'lavaSea' || k === 'hornitos')) && !(f === 'merzouga.json' && k === 'camelTrain')) assert.ok(!(k in read(`routes/scenes/${f}`)), `${f}: ${k}`); }
  const A = read(S.roadKit.kit).assets; for (const q of S.roadKit.items) { assert.ok(A[q.asset], q.asset); if (q.asset !== 'puente') assert.ok(q.lat > 3.5, `${q.asset} at ${q.atM}: ${q.lat} m`); }
});
test('the ride: 20 km, one way, about 340 m up, its last climb to the fire', () => {
  const D = read('routes/cities/timanfaya-segments.json').segments, up = D.find((s) => s.name === 'Into the fire'); assert.ok(up.gainM > 200 && up.route.toM > 19000); assert.equal(read('routes/catalog.json').find((r) => r.id === 'timanfaya').oneWay, true);
});
