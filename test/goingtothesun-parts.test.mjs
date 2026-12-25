// Going-to-the-Sun's parts (goingtothesun treatment, 24 Dec 2026): a wall in snowmelt, old snow on the ground, a course drawn together to 33 km; the parts are off unless a scene asks.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { falls, highAt, WeepWall } from '../js/world/toolbox/landscape/weep-wall.js';
import { rim, thick, SnowPatches } from '../js/world/toolbox/landscape/snow-patches.js';
const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/goingtothesun.json'), R = read('routes/parks/index.json').find((r) => r.id === 'goingtothesun');
const whole = (m) => { const a = m.geometry.attributes.position.array; for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) return false; return a.length > 0; }, frameAt = (s) => ({ x: 0, y: 100, z: -s, fx: 0, fz: -1 });

test('the wall weeps along its whole length, fullest where it is told to, and is low at both ends', () => {
  const q = { fromM: 100, toM: 300, highM: 26, everyM: 4, full: [{ atM: 180, wideM: 8, outM: 6 }], seed: 3 }, F = falls(q); assert.ok(F.length > 25); assert.ok(F.every((f) => f.s > 95 && f.s < 305)); assert.equal(F.filter((f) => f.out >= 6).length, 1); assert.equal(highAt(q, 100), 0); assert.ok(highAt(q, 200) > 22);
});
test('the wall and the snow build whole meshes, and go away again', () => {
  const parent = { add() {} }, W = new WeepWall(parent, [{ fromM: 100, toM: 260, side: 'left', full: [{ atM: 180, wideM: 8, outM: 6 }], bow: { sun: [12, 200], atM: 200 } }], { frameAt }); assert.equal(W.group.children.length, 3); for (const m of W.group.children) assert.ok(whole(m), m.name); W.tick(.1, { position: { x: 0, y: 102, z: -180 } }); W.dispose();
  const P = new SnowPatches(parent, [{ atM: 100, side: 'left', lat: 14 }, { atM: 900, side: 'right', lat: 20, turn: 20 }], { frameAt, heightAt: (x) => 100 + x * .2 }); assert.equal(P.group.children.length, 2);
  for (const m of P.group.children) { assert.ok(whole(m)); const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) assert.ok(Math.abs(p.getX(i)) >= 4.4, 'clear of the road'); const n = m.geometry.attributes.normal; let up = 0; for (let i = 0; i < n.count; i++) up += n.getY(i); assert.ok(up / n.count > .6, 'faces up'); } P.dispose();
  assert.ok(thick(0) === 1 && thick(1) === 0 && Math.abs(rim(1, 2) - 1) < .4);
});
test('the course: Apgar over the pass to St. Mary in 32 to 34 km one way, its sights in order', () => {
  assert.ok(R.oneWay && !R.outAndBack && R.km > 32 && R.km < 34 && R.climbM > 600 && R.climbM < 760); const at = Object.fromEntries(R.stops.map((s) => [s.name, s.atM])), order = ['Apgar', 'Lake McDonald Lodge', 'Avalanche Creek', 'The Loop', 'Weeping Wall', 'Logan Pass', 'Jackson Glacier Overlook', 'Wild Goose Island', 'St. Mary'].map((n) => at[n] ?? 0);
  for (let i = 1; i < order.length; i++) assert.ok(order[i] > order[i - 1]); const w = S.weepWall[0]; assert.ok(w.fromM < at['Weeping Wall'] && w.toM > at['Weeping Wall']); assert.ok(S.rockCuts.some((c) => c.fromM === w.fromM && c.toM === w.toM), 'the rock behind the water'); assert.equal(S.mountainRoad.tunnels.length, 2);
});
