// The parts made for Santorini (25 Dec 2026): off unless a scene or a route asks, and what they promise.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { planRoadKit } from '../js/world/toolbox/roadside/road-kit.js';
import { onePars, oneKey, ONE_PARS } from '../js/engine/one-road.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { RideLight } from '../js/engine/ride-light.js';
const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/santorini.json'));

test('only Santorini has them', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'santorini.json' && f !== 'snaefell.json' && f !== 'olympus.json' && f !== 'monza.json')) { const s = JSON.parse(text(`routes/scenes/${f}`)); assert.ok(!s.road?.marble && (f === 'rastro.json' || f === 'sleepyhollow.json' || !s.roadKit?.live || f === 'fuji.json' || f === 'aoraki.json') && (f === 'rastro.json' || f === 'sleepyhollow.json' || !s.roadKit?.fade || f === 'fuji.json' || f === 'teide.json' || f === 'masca.json' || f === 'sacalobra.json' || f === 'merzouga.json') && !(s.rockCuts || []).some((q) => q.bands && f !== 'iten.json'), f); }
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.rideLight?.linger).map(([id]) => id).sort(), ['merzouga', 'santorini']);
});
test('a road kit thing may lean along its length; without the word nothing is added', () => {
  const at = { frameAt: () => ({ x: 0, z: 0, fx: 0, fz: -1 }), heightAt: () => 5, toLocal: () => ({ x: 0, z: 0 }) }, [a, b] = planRoadKit([{ asset: 'x', atM: 1, y: 5, lean: .05 }, { asset: 'x', atM: 1 }], at);
  assert.equal(a.lean, .05); assert.ok(!('lean' in b));
});
test('marble takes the place of the setts, with a program of its own', () => {
  const m = onePars({ road: { marble: 1 } }); assert.ok(m.includes('mN = n;') && m.includes('n = mN;')); assert.equal(onePars({ road: {} }), ONE_PARS); assert.notEqual(oneKey({ road: { marble: 1 } }), oneKey({ road: {} }));
});
test('the clock runs on past the end only once the finish view is on, and only so far', () => {
  const w = { s: 19560, route: { turnS: 19570 }, _fin: null, lingerT: 0 }, L = Object.assign(Object.create(RideLight.prototype), { w, cfg: { linger: { seconds: 20, waitS: 2, toM: 20400 } }, keys: [{ atM: 0 }, { atM: 20400 }], lap: 0 });
  assert.equal(L._at(), 19560); w._fin = {}; assert.equal(L._at(), 19560); w.lingerT = 12; assert.ok(Math.abs(L._at() - 19980) < 1); w.lingerT = 99; assert.equal(L._at(), 20400); w._fin = null; w.s = 100; assert.equal(L._at(), 100);
});
test('the scene: every model exists, the lane is stone to its end, the sun ends below the sea', () => {
  const kits = Object.assign({}, ...[S.roadKit.kit, ...S.roadKit.kits].map((k) => JSON.parse(text(k)).assets)); for (const q of S.roadKit.items) assert.ok(kits[q.asset], q.asset);
  assert.equal(S.road.zones.at(-1).surface, 'cobble'); assert.equal(S.road.zones.at(-1).fromM, S.road.oneFromM); assert.ok(ENGINE_ROUTES.santorini.rideLight.keys.at(-1).look.sun[0] < 0);
});
test('a thing may be drawn only from afar; shadows come from the simple models and are put back; ground beside a road may be dug away', async () => {
  const at = { frameAt: () => ({ x: 0, z: 0, fx: 0, fz: -1 }), heightAt: () => 5, toLocal: () => ({ x: 0, z: 0 }) }, [a, b] = planRoadKit([{ asset: 'x', atM: 1, beyondM: 900 }, { asset: 'x', atM: 1 }], at); assert.equal(a.beyondM, 900); assert.ok(!('beyondM' in b));
  const { farShadows } = await import('../js/world/toolbox/roadside/road-kit.js'), geo = [], vis = []; let seen; const mesh = { onBeforeShadow() { seen = [[...geo], [...vis]]; }, setGeometryIdAt: (i, g) => { geo[i] = g; }, setVisibleAt: (i, v) => { vis[i] = v; } };
  farShadows({ mesh, items: [{ asset: 'house', on: true, i: 0, lod: 0, ids: [7, 8] }, { asset: 'floor', on: true, i: 1, lod: 0, ids: [3, 4] }, { asset: 'house', on: false, i: 2, lod: 0, ids: [7, 8] }] }, { none: ['floor'] }); mesh.onBeforeShadow(); assert.equal(seen[0][0], 8); assert.equal(seen[1][1], false); assert.deepEqual([geo[0], geo[1], vis[0], vis[1], vis[2]], [7, 3, true, true, undefined]);
  const { sunkLanes } = await import('../js/world/toolbox/landscape/sunk-lane.js'), dig = sunkLanes([{ fromM: 100, toM: 200, side: 'right', startM: 7, pitM: 3 }]); assert.ok(Math.abs(dig(150, 1, 12, 9.35, 10) - 7) < 1e-9); assert.equal(dig(150, -1, 12, 9.35, 10), 10); assert.equal(dig(150, 1, 6, 9.35, 10), 10); assert.equal(dig(250, 1, 12, 9.35, 10), 10);
});
