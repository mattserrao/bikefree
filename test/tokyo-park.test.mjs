// Tokyo's cherry park: the grove's plan, its trees, its petals. [19 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { planGrove, PetalFall } from '../js/world/toolbox/vegetation/sakura-grove.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url))), scene = read('routes/scenes/tokyo.json'), kit = read('models/nippon/sakura.json'), src = readFileSync(new URL('../js/world/toolbox/vegetation/sakura-grove.js', import.meta.url), 'utf8');
const N = Array.from({ length: 41 }, (_, i) => i), route = { total: 400, dist: N.map((i) => i * 10), ele: N.map(() => 0) }, index = { xs: N.map(() => 0), zs: N.map((i) => -i * 10), ys: N.map(() => 0), nearest: () => null };

test('three trees, three levels each, and nothing hangs where a rider or a walker goes', () => {
  assert.equal(Object.keys(kit.trees).length, 3);
  for (const [n, ls] of Object.entries(kit.trees)) { assert.equal(ls.length, 3); assert.ok(ls[0].n > ls[1].n * 3 && ls[1].n > ls[2].n * 3, n);
    const L = ls[0], b = Buffer.from(L.p, 'base64'), c = Buffer.from(L.c, 'base64'); let low = 99, over = 99, flowers = 0;
    for (let i = 0; i < L.n; i++) { if (!c[i * 4 + 3]) continue; flowers++; const x = b.readInt16LE(i * 8) / L.s, y = b.readInt16LE(i * 8 + 2) / L.s; low = Math.min(low, y); if (x > 4.4) over = Math.min(over, y); }
    assert.ok(flowers > 5000, n); assert.ok(low > .8, `${n} lowest flower ${low}`); assert.ok(over > 4.2, `${n} over the road ${over}`); }
});
test('the flower mark is a byte: the wind must not multiply by 255', () => { assert.ok(!/[^(]aC\.a\s*\*/.test(src)); assert.match(src, /min\(1\., aC\.a\) \* \.035/); });
test('the moat side keeps its gaps, the lanterns, boats and boathouse are there', () => {
  const s = scene.sakura.rows, water = s.find((r) => r.side === 'right' && r.fromM > 3540); assert.ok(water.everyM >= 14); assert.ok(scene.street.items.filter((q) => /^kobune/.test(q.asset)).length >= 10); assert.ok(scene.street.items.some((q) => q.asset === 'boathouse'));
  assert.ok(!scene.paving.some((p) => p.pattern === 'lawn' && p.reachM > 48)); assert.ok(scene.avenue.banks.length);
});
test('dry ground is never taken for water: no petals means none', () => assert.match(src, /water = vPk < -\.02 \? 1\. : 0\./));
test('petals lie on road, path and grass, and rafts only over water', () => {
  const parent = { add() {} }, make = (heightAt) => new PetalFall(parent, { carpet: [{ fromM: 0, toM: 100 }], rafts: [{ fromM: 0, toM: 50, side: 'right', lat: [10, 30], y: 0 }] }, { frameAt: (s) => ({ x: 0, y: 1, z: -s, fx: 0, fz: -1 }), groundAt: () => 1, heightAt });
  assert.ok(make(() => -3).count > make(() => 2).count);
});
test('trees of a row stand apart, reach over the road, and keep out of houses', () => {
  const cfg = { rows: [{ fromM: 20, toM: 380, side: 'both', lateralM: 9, everyM: 11 }] }, o = { route, index, groundAt: () => 2 }, plan = planGrove(cfg, o); assert.ok(plan.length > 50);
  for (const t of plan) { assert.ok(Math.abs(Math.abs(t.x) - 9) < .6); assert.ok(Math.cos(t.rot) * -Math.sign(t.x) > .85); for (const q of plan) if (q !== t) assert.ok(Math.hypot(q.x - t.x, q.z - t.z) > 5.4); }
  assert.ok(planGrove(cfg, { ...o, buildings: [{ x: 10, z: -100, r: 30, pts: [[5, -130], [20, -130], [20, -70], [5, -70]] }] }).length < plan.length);
});
