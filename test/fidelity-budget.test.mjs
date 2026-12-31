// [fidelity budget, 30 Dec 2026] What light routes spend their spare time on: more pixels, a true mirror in Tokyo's wet road, hollows that spare what shines, a night glow, gardens and ponds where the ground was bare.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { SharpGuard, sharpRatio } from '../js/engine/sharp.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
const read = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), scene = (id) => JSON.parse(read(`routes/scenes/${id}.json`));

test('the sharper picture: so many times the pixels, never past the screen\'s own', () => {
  assert.ok(Math.abs(sharpRatio(1.2, 2, 1.44) - 1.44) < 1e-9); assert.equal(sharpRatio(1.2, 1.3, 1.44), 1.3); assert.equal(sharpRatio(1, 1, 1.44), 1); assert.equal(sharpRatio(1.2, 2, undefined), 1.2);
});
test('it is let go after some seconds of late frames, once, and a stall or a good ride does nothing', () => {
  const g = new SharpGuard(1.3); let let_go = 0; for (let i = 0; i < 1200; i++) let_go += g.step(1 / 60, true); assert.equal(let_go, 0); g.step(3, true); assert.equal(g.k, 1.3);
  for (let i = 0; i < 600; i++) let_go += g.step(1 / 45, true); assert.equal(let_go, 1); assert.equal(g.k, 1);
  const h = new SharpGuard(1.3); for (let i = 0; i < 600; i++) assert.equal(h.step(1 / 30, true, 1 / 30), false);      // (a cap of 30 the rider set is no lateness)
  const o = new SharpGuard(undefined); assert.equal(o.k, 1);
});
test('who has it, and the night glow', () => {
  assert.deepEqual(Object.keys(ENGINE_ROUTES).filter((k) => ENGINE_ROUTES[k].sharp).sort(), ['london', 'pghoakland', 'tokyo']);
  assert.deepEqual(Object.keys(ENGINE_ROUTES).filter((k) => ENGINE_ROUTES[k].nightGlow).sort(), ['chicago', 'guanajuato', 'lasvegas', 'monaco', 'philadelphia', 'tokyo']);
});
test('Tokyo: its wet road mirrors what stands in the street; two ponds, and nothing stands in them', () => {
  const S = scene('tokyo'), v = S.cityBlocks.mirror.view; assert.ok(v.damp && v.soft); for (const n of ['City blocks 3', 'City signs', 'rider-body', 'Barrier frames', 'Cherry 1, detail 0']) assert.match(n, new RegExp(v.keep));
  for (const [side, a, b] of [['right', 3312, 3420], ['left', 3704, 3980]]) for (const q of S.sakura.rows) if (q.side === side && q.lateralM > 14 && q.lateralM < 50) assert.ok(q.toM <= a || q.fromM >= b, `${q.fromM} ${q.lateralM}`);
});
test('London: the gardens below St Paul\'s', () => { const S = scene('london'); assert.equal(S.street.items.filter((q) => q.asset === 'lg_garden').length, 1); assert.ok(S.street.kits.includes('models/london/garden.json')); });
test('the velodrome\'s signs and great flags: enough of them, none within arm\'s reach of the next, all in the front half of the stands', async () => {
  const { planSupporters, SIGNS } = await import('../js/world/velodrome/supporters.js'), { seats } = await import('../js/world/velodrome/crowd.js'), L = planSupporters(seats()), flags = L.filter((q) => q.flag), signs = L.filter((q) => !q.flag);
  assert.ok(signs.length > 60 && signs.length < 420, `${signs.length} signs`); assert.ok(flags.length > 15 && flags.length < 90, `${flags.length} flags`); assert.equal(SIGNS.length, 16); assert.ok(L.every((q) => q.cell >= 0 && q.cell < 24 && (q.cell > 15) === !!q.flag));
  for (const a of signs) for (const b of signs) if (a !== b && Math.abs(a.y - b.y) < 3) assert.ok(Math.hypot(a.x - b.x, a.z - b.z) >= 1.9);
});
