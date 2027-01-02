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
test('off unless a route asks', () => { const dir = new URL('../routes/scenes/', import.meta.url); for (const f of readdirSync(dir)) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'chicago.json' && f !== 'philadelphia.json') { const m = json(`routes/scenes/${f}`).street?.movers || []; assert.ok(!m.some((q) => ['leaf', 'ridden'].includes(q.kind) || q.ys), f); } });
// [chicago polish, 29 Dec 2026] what lies in the road, what keeps the sky from it, the walls' skin
import { COLS, inlayBytes, inlayKey, inlayMap } from '../js/engine/road-inlay.js'; import { onePars, oneKey } from '../js/engine/one-road.js'; import { StreetLight } from '../js/world/toolbox/city/street-light.js'; import { places } from '../js/world/toolbox/life/bowl-crowd.js';
test('rails, bands and words lie where the scene says', () => {
  const lap = 16384, I = { spans: [{ fromM: 1000, toM: 2000, band: '#ff0000', bandM: .8, rails: 0 }, { fromM: 1500, toM: 1600, slabM: 6, tint: [2, 1, 1] }], words: [{ atM: 1800, text: 'HI', w: 8, h: 6 }] }, a = inlayMap(I, lap), at = (row, s) => [...a.slice((row * COLS + Math.floor(s / 2)) * 4, (row * COLS + Math.floor(s / 2)) * 4 + 4)];
  assert.ok(Math.abs(at(1, 1200)[3] - .8) < 1e-6 && at(1, 1200)[0] === 1); assert.equal(at(1, 900)[3], 0); assert.equal(at(3, 1200)[0], 0); assert.equal(at(3, 2100)[0], 99); assert.equal(at(2, 1550)[3], 6); assert.equal(at(2, 1550)[0], 2); assert.equal(at(2, 1700)[3], 0); assert.equal(at(0, 1800)[3], 6); assert.equal(at(0, 1850)[3], 0);
});
test('a road without them keeps its shader to the letter', () => { const plain = { road: { one: 1 } }; assert.equal(inlayKey(plain), ''); assert.ok(!onePars(plain).includes('uInl')); assert.ok(onePars(S).includes('uInlAt') && oneKey(S).startsWith('-inlay')); });
test('under the railway the sky is kept off, beside it not', () => {
  const L = new StreetLight({ x0: 0, z0: 0, x1: 100, z1: 100 }, { cellM: 2, y0: 0, highM: 40 }); L.bake(); L.roof([{ path: [[10, 50, 12], [90, 50, 12]], halfM: 5, softM: 6, dark: .5 }]); const o = L.w * L.h * 4, d = L.twoT.image.data, at = (x, z) => d[o + (Math.floor(z / 2) * L.w + Math.floor(x / 2)) * 4] / 255; assert.ok(Math.abs(at(50, 50) - .5) < .01); assert.ok(at(50, 58) > 0 && at(50, 58) < .5); assert.equal(at(50, 70), 0); assert.ok(Math.abs(d[o + (25 * L.w + 25) * 4 + 1] / 255 * 40 - 12) < .3);
});
test('nobody on a grandstand sits in the road', () => { let n = 0; for (const q of [S.bowlCrowd, ...S.bowlCrowd.more]) { const P = places(json(q.file)); n += P.length; assert.ok(P.every((p) => [p.x, p.y, p.z, p.yaw].every(Number.isFinite))); } assert.ok(n > 3000, String(n)); });
test('no other route asks for the skin, the inlay or the roof', () => { const dir = new URL('../routes/scenes/', import.meta.url); for (const f of readdirSync(dir)) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'chicago.json' && f !== 'philadelphia.json') { const s = json(`routes/scenes/${f}`); assert.ok((f === 'monaco.json' || !s.street?.skin && !s.street?.seen) && !s.street?.near && !s.street?.order && (f === 'monaco.json' || !s.road?.inlay) && !s.cityBlocks?.roof && (f === 'tokyo.json' || !s.cityBlocks?.mirror?.view?.damp), f); } });
test('the road asks for one picture more for all that is laid in it, the shade under the railway for none (an Apple GPU gives a shader 16)', () => {
  assert.equal((onePars(S).match(/uniform[^;]*sampler/g) || []).length - (onePars({ ...S, road: { ...S.road, inlay: null } }).match(/uniform[^;]*sampler/g) || []).length, 1); assert.ok(!readFileSync(new URL('../js/world/toolbox/city/street-light.js', import.meta.url), 'utf8').includes('uSlRoof'));
  const m = inlayMap({ spans: [{ fromM: 0, toM: 100, tint: [.5, 1, 1.5], slabM: 5, rails: -1.6, bandM: .8, band: '#ffffff' }] }, 16384), b = inlayBytes(m), at = (r) => [...b.slice((r * COLS + 10) * 4, (r * COLS + 10) * 4 + 4)].map((v) => v / 255);
  assert.ok(Math.abs(at(2)[0] ** 2 * 2 - .5) < .01 && Math.abs(at(2)[2] ** 2 * 2 - 1.5) < .02 && Math.abs(at(2)[3] * 8 - 5) < .03); assert.ok(Math.abs((at(3)[0] * 255 - 120) / 20 + 1.6) < .03); assert.ok(Math.abs(at(1)[3] * 4 - .8) < .01); assert.equal(b[(3 * COLS + 4000) * 4], 255);
});
test('the list of houses hidden from the road belongs to the houses the scene has (tools/seen.mjs again when they change)', () => {
  const D = json('models/chicago/seen.json'), R = { ...json('models/chicago/ways.json').reach, ...json('models/chicago/city.json').reach }, n = S.street.items.filter((q) => (R[q.asset] ?? 0) >= D.minReach).length, b = Buffer.from(D.bits, 'base64'), row = Math.ceil(D.n / 8);
  assert.equal(D.n, n); assert.equal(b.length % row, 0); assert.ok(D.fromM + b.length / row * D.stepM >= 16760); assert.ok(D.mean > .03 && D.mean < .4);
});
test('its shadows rest once the sun is down, on this route alone', async () => { const { ENGINE_ROUTES } = await import('../js/engine/routes.js'); assert.deepEqual(Object.keys(ENGINE_ROUTES).filter((k) => ENGINE_ROUTES[k].shade?.rest), ['chicago']); });
