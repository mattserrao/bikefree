// [glockner treatment, 24 Dec 2026] The snow walls (js/world/toolbox/roadside/snow-walls.js) and what a blower throws.
import test from 'node:test';
import assert from 'node:assert/strict';
import { listAt, section, snowWalls, otherLegs } from '../js/world/toolbox/roadside/snow-walls.js';

const straight = { F: (s) => ({ x: 0, y: 100, z: -s, fx: 0, fz: -1 }), L: { heightAt: () => 100 } };
// a hairpin: 100 m up, round a bend of 10 m, 100 m back
const hairpin = { F: (s) => (s < 100 ? { x: 0, y: 100, z: -s, fx: 0, fz: -1 } : s < 131.4 ? { x: 10 - 10 * Math.cos((s - 100) / 10), y: 100, z: -100 - 10 * Math.sin((s - 100) / 10), fx: Math.sin((s - 100) / 10), fz: -Math.cos((s - 100) / 10) } : { x: 20, y: 100, z: -100 + (s - 131.4), fx: 0, fz: 1 }), L: { heightAt: () => 100 } };

test('a list of decimetres reads as metres, nothing outside it', () => { assert.equal(listAt([0, 20, 40], 100, 10, 110), 2); assert.equal(listAt([0, 20, 40], 100, 10, 99), 0); assert.equal(listAt([0, 20, 40], 100, 10, 121), 0); assert.ok(Math.abs(listAt([0, 20, 40], 100, 10, 115) - 3) < 1e-9); });
test('a high wall stands nearly upright, a low one is a heap', () => { const w = section(6, 50, 5), h = section(.6, 50, 5), out = (S) => Math.max(...S.slice(3, 11).map((q) => q[0])); assert.ok(out(w) < .9); assert.ok(out(h) > .5); assert.ok(w.at(-1)[1] > 6); });
test('walls on a straight road: both sides, no nearer than the verge, as high as asked', () => {
  const n = 31, B = snowWalls(straight, { fromM: 0, stepM: 10, left: Array(n).fill(50), right: Array(n).fill(20) }, 299); assert.equal(B.meshes.length, 2);
  let lo = 0, hi = 0, near = 9; for (const m of B.meshes) { const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) { near = Math.min(near, Math.abs(p.getX(i))); if (p.getX(i) < 0) lo = Math.max(lo, p.getY(i) - 100); else hi = Math.max(hi, p.getY(i) - 100); } } assert.ok(near > 3.5, `${near}`); assert.ok(lo > 4.4 && lo < 6.2, `${lo}`); assert.ok(hi > 1.6 && hi < 3, `${hi}`);
});
test('no snow on the road inside a hairpin', () => {
  const end = 231, B = snowWalls(hairpin, { fromM: 0, stepM: 10, left: Array(24).fill(60), right: Array(24).fill(60) }, end, otherLegs(hairpin, 0, end)), road = Array.from({ length: 460 }, (_, i) => hairpin.F(i / 2)); let worst = 99;
  for (const m of B.meshes) { const p = m.geometry.attributes.position, on = new Set(m.geometry.index.array); for (const i of on) if (p.getY(i) > 100.1) for (const q of road) worst = Math.min(worst, Math.hypot(q.x - p.getX(i), q.z - p.getZ(i))); } assert.ok(worst > 3.4, `${worst}`);
});
