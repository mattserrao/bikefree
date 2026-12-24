import test from 'node:test';
import assert from 'node:assert/strict';
import { planCity, inset, KINDS } from '../js/world/toolbox/city/city-blocks.js';
import { avenueProfile } from '../js/world/toolbox/roadside/avenue.js';
import { readFileSync } from 'node:fs';

// a straight road north along x = 0, points every 10 m
const index = { xs: Array.from({ length: 41 }, () => 0), zs: Array.from({ length: 41 }, (_, i) => -i * 10), nearest(x, z, r) { let b = null; for (let i = 0; i < 41; i++) { const d = Math.hypot(x, z + i * 10); if (d <= r && (!b || d < b.d)) b = { d, i }; } return b; } };
const sq = (x, z, w, o = {}) => ({ x, z, r: w, pts: [[x - w / 2, z - w / 2], [x + w / 2, z - w / 2], [x + w / 2, z + w / 2], [x - w / 2, z + w / 2]], levels: 0, height: 0, kind: 'house', name: '', ...o });
const cfg = { zones: [{ fromM: 0, toM: 400, kind: 'ginza' }] };

test('a building keeps the height the map gives it, else its street\'s', () => {
  const [a, b] = planCity([sq(25, -100, 20, { height: 41 }), sq(25, -200, 20)], index, cfg);
  assert.equal(a.H, 41); assert.ok(b.H >= KINDS.ginza.minM * .9 && b.H <= KINDS.ginza.maxM, `${b.H}`);
});
test('walls turn outward; the one to the road is its front, the one against a neighbour a party wall', () => {
  const [a] = planCity([sq(25, -100, 20), sq(25, -120, 20)], index, cfg), front = a.walls.filter((w) => w.front), party = a.walls.filter((w) => w.party);
  assert.equal(front.length, 1); assert.ok(front[0].nx < -.9); assert.equal(party.length, 1); assert.ok(Math.abs(party[0].nz) > .9);
});
test('no building has a blank wall to the road', () => { for (const b of planCity([sq(25, -100, 20), sq(-22, -160, 12), sq(24, -240, 9)], index, cfg)) for (const w of b.walls) if (w.front) assert.ok(!w.party && b.type > 0); });
test('a tower stands back over its podium, inside it', () => { const p = [[0, 0], [60, 0], [60, 40], [0, 40]], q = inset(p, 5); assert.deepEqual(q.map((v) => v.map(Math.round)), [[5, 5], [55, 5], [55, 35], [5, 35]]); assert.equal(inset([[0, 0], [12, 0], [12, 9], [0, 9]], 5), null); });
test('the avenue eases from one width to the next', () => { const f = avenueProfile({ stretches: [{ fromM: 0, toM: 100, left: 7, right: 7 }, { fromM: 100, toM: 200, left: 7, right: 11 }] }, 400); assert.equal(f(50).right, 7); assert.ok(f(100).right > 8 && f(100).right < 10); assert.equal(f(150).right, 11); });
test('Tokyo: no people, trees or pavements built into its placed models', () => {
  const s = JSON.parse(readFileSync(new URL('../routes/scenes/tokyo.json', import.meta.url))); const names = new Set(s.place.map((p) => p.asset)); for (const n of ['jp_sakura', 'jp_sakurab', 'jp_hodo', 'jp_hodob', 'jp_hodoc', 'jp_matsu', 'jp_neon', 'jp_ofisu', 'jp_hanami']) assert.ok(!names.has(n), n); assert.ok(s.cityBlocks && s.avenue && s.streetPeople && s.sakura.rows.length > 7); assert.ok(!s.treeRows.some((r) => r.species.some((q) => /^(sakura|shidare)/.test(q))));      // (its cherries are the grove's own: the street's kind went purple in the evening [tokyo treatment])
});
