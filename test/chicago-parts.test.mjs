// [chicago, 28 Dec 2026] the drawbridges, the boats told by the ride's metre, the railway over the street; and that the scene is whole
import test from 'node:test'; import assert from 'node:assert/strict'; import { readdirSync, readFileSync } from 'node:fs';
import { latAt, track } from '../js/world/toolbox/city/street-movers.js'; import { boatOn } from '../js/world/toolbox/effects/ride-boats.js';
const json = (p) => JSON.parse(readFileSync(new URL('../' + p, import.meta.url), 'utf8')), S = json('routes/scenes/chicago.json'), M = S.street.movers;
test('the bridge he needs is down before he comes and stays down, the others are up as he rides beside the river', () => {
  const L = M.filter((m) => m.kind === 'leaf'), own = L.filter((m) => m.asset === 'br_home'), rest = L.filter((m) => m.asset !== 'br_home'), on = S.road.floorM; assert.equal(own.length, 2); assert.equal(rest.length, 6);
  for (const m of own) { assert.ok(latAt(m.keys, 12300) > 60); for (let s = on[0] - 20; s < on[1] + 4000; s += 10) assert.equal(latAt(m.keys, s), 0, `down at ${s}`); } for (const m of rest) assert.ok(latAt(m.keys, 12300) > 60);
});
test('a boat is where the ride\u2019s metre says, and none is under his bridge while he is on it', () => {
  const p = boatOn([[100, 0, 0], [200, 50, 0]], 150); assert.ok(p.x > 10 && p.x < 40); const home = M.find((m) => m.asset === 'br_home');
  for (const m of M.filter((q) => q.kind === 'ridden')) for (let s = 12560; s < 12760; s += 10) { if (s < m.path[0][0] || s > m.path.at(-1)[0]) continue; const q = boatOn(m.path.map(([a, la, lo]) => [a, lo * 82800, la * 111200]), s); assert.ok(Math.hypot(q.x - home.at[1] * 82800, q.z - home.at[0] * 111200) > 60, `${m.asset} at ${s}`); }
});
test('a railway has a height for each point of its line', () => { const T = track([{ x: 0, y: 12, z: 0 }, { x: 10, y: 14, z: 0 }]); assert.equal(T.at(5).y, 13); for (const m of M.filter((q) => q.ys)) assert.equal(m.ys.length, m.path.length); });
test('everything in the street has its model', () => { const have = new Set([S.street.kit, ...S.street.kits].flatMap((f) => Object.keys(json(f).assets))); for (const q of S.street.items) assert.ok(have.has(q.asset), q.asset); for (const m of M) for (const a of m.cars || [m.asset]) assert.ok(have.has(a), a); });
test('off unless a route asks', () => { const dir = new URL('../routes/scenes/', import.meta.url); for (const f of readdirSync(dir)) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'chicago.json') { const m = json(`routes/scenes/${f}`).street?.movers || []; assert.ok(!m.some((q) => ['leaf', 'ridden'].includes(q.kind) || q.ys), f); } });
