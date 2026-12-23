// The great tree and its moment, the fireworks, the garden railway's line (js/world/toolbox/city/great-tree.js, effects/fireworks.js, structures/glasshouse-railway.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { GreatTrees, buildGreatTree } from '../js/world/toolbox/city/great-tree.js';
import { Fireworks, programme } from '../js/world/toolbox/effects/fireworks.js';
import { SkySleigh } from '../js/world/toolbox/effects/sky-sleigh.js';
import { gardenRailway } from '../js/world/toolbox/structures/glasshouse-railway.js';

const cam = new THREE.PerspectiveCamera(60, 1.7, .1, 5000); cam.position.set(0, 2, 40); cam.lookAt(0, 20, 0); cam.updateMatrixWorld();
test('great tree: full, within its outline, no broken numbers', () => { const g = buildGreatTree(36, 9.4), p = g.tree.attributes.position.array; assert.ok(g.tris > 4e4 && g.tris < 1.6e5, `${g.tris}`); let r = 0; for (let i = 0; i < p.length; i += 3) { assert.ok(Number.isFinite(p[i] + p[i + 1] + p[i + 2])); r = Math.max(r, Math.hypot(p[i], p[i + 2])); } assert.ok(r < 9.4 * 1.25, `${r}`); });
test('great tree: dim till the rider comes, lit by the line, held, dim again out of sight', () => {
  const pools = [], G = new GreatTrees(new THREE.Group(), [{ x: 0, y: 0, z: 0, h: 12, r: 3, moment: { wakeM: 900, topM: 960, holdM: 200, seconds: 5 } }], { light: { pool: (...a) => pools.push(a) } }), go = (s, n = 1) => { for (let k = 0; k < n; k++) G.tick(.05, cam, 900, s); return G.level; };
  assert.equal(go(10), 1); assert.ok(go(400) < .2); assert.ok(go(899) < .2); const a = go(910, 10); assert.ok(a > .15 && a < .6, `${a}`); assert.ok(go(955, 100) > .99); assert.ok(go(30, 5) > .99); assert.ok(go(260) < .2); assert.ok(pools.length > 0); G.dispose();
});
test('fireworks: several kinds, quiet until asked, over by themselves, nothing left alight', () => {
  const L = programme(26); assert.ok(L.length > 24 && new Set(L.map((q) => q[1])).size === 6); let sky = null; const F = new Fireworks(new THREE.Group(), [{ x: 30, z: -60, y: 40, r: 12, pts: [[22, -68], [38, -68], [38, -52], [22, -52]] }], { light: { flash: (...c) => { sky = c; } } });
  F.tick(.05, cam); assert.equal(F.group.visible, false); F.start(); let t = 0, lit = 0; while (F.busy && t < 60) { F.tick(.05, cam); t += .05; lit = Math.max(lit, ...sky); } assert.ok(t > 24 && t < 36, `${t}`); assert.ok(lit > .3); assert.deepEqual(sky, [0, 0, 0]); assert.equal(F.group.visible, false); F.dispose();
});
test('sky sleigh: once a lap', () => { const Y = new SkySleigh(new THREE.Group(), { fromM: 500, atM: 560, seconds: 2 }, { frameAt: () => ({ x: 0, y: 0, z: 0, fx: 1, fz: 0 }) }); let n = 0, was = false; for (let s = 400; s < 1300; s += 2) { Y.tick(.1, cam, 900, s); if (Y.points.visible && !was) n++; was = Y.points.visible; } assert.equal(n, 1); Y.dispose(); });
test('garden railway: the line closes and knows how near a spot is', () => { const R = gardenRailway({ loop: [-135, -29, 99.4, 121.4], r: 6 }); let L = 0, a = R.at(0, {}); const first = { ...a }; for (let m = .5; m <= R.length; m += .5) { const b = R.at(m, {}); L += Math.hypot(b.u - a.u, b.v - a.v); assert.ok(R.near(b.u, b.v) < .02); assert.ok(Math.abs(Math.hypot(b.tu, b.tv) - 1) < 1e-6); a = b; } assert.ok(Math.abs(L - R.length) < 1); assert.ok(Math.hypot(a.u - first.u, a.v - first.v) < .6); assert.ok(R.near(-80, 110) > 10); });
