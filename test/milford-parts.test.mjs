// [milford treatment, 23 Dec 2026] The parts made for Milford Road, by what they promise: rainforest trees, boulder fields, falls down a wall, a bare-rock tunnel and the dark in it.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
globalThis.document ||= { createElement: () => ({ getContext: () => null }) };
const { RAIN_KINDS, RAIN_CROWNS, RAIN_BARK } = await import('../js/engine/rain-trees.js'), { SPECIES, kindOf } = await import('../js/engine/species.js'), { ENGINE_ROUTES } = await import('../js/engine/routes.js');
const { course, spread } = await import('../js/engine/wall-falls.js'), { dayIn } = await import('../js/engine/bore-light.js'), { talusAt, block } = await import('../js/engine/talus.js'), { hewnBack } = await import('../js/world/toolbox/structures/hewn-tunnel.js');
const scene = (id) => JSON.parse(fs.readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url)));

test('rainforest trees: joined by name, each with a form that can be grown', () => {
  for (const k of Object.keys(RAIN_KINDS)) { assert.ok(SPECIES[k], k); assert.ok(RAIN_CROWNS[RAIN_KINDS[k][0]] || RAIN_KINDS[k][0] === 'softfern', k); }
  for (const f of Object.keys(RAIN_CROWNS)) assert.equal(RAIN_BARK[f].length, 2);
  for (const k of Object.values(ENGINE_ROUTES.milford.trees)) assert.ok(kindOf(k), k);
});
test('a fall runs downhill all the way, narrow at the lip', () => {
  const h = (x, z) => 400 / (1 + Math.exp(-(x - 100) / 20)) + z * z * .002, P = course(h, 60, 5, 150, 200); assert.ok(P.length > 6);
  for (let i = 1; i < P.length; i++) assert.ok(P[i][1] < P[i - 1][1]); assert.ok(spread(0) < .5 && Math.abs(spread(1) - 1) < 1e-9);
});
test('dark in the middle of the bore, day at both ends', () => { const B = ENGINE_ROUTES.milford.bore; assert.equal(dayIn(B.fromM - 5, B), 1); assert.equal(dayIn(B.toM + 5, B), 1); assert.ok(Math.abs(dayIn((B.fromM + B.toM) / 2, B) - B.dark) < 1e-9); });
test('the engine’s tunnel is the scene’s', () => { const t = scene('milford').mountainRoad.tunnels[0], B = ENGINE_ROUTES.milford.bore; assert.deepEqual([t.fromM, t.toM], [B.fromM, B.toM]); assert.ok(t.hewn); });
test('hewn rock never comes into the road', () => { for (let s = 0; s < 1300; s += .7) for (let k = 0; k < 17; k++) { const b = hewnBack(s, k); assert.ok(b >= -.1 && b < .95, `${s} ${k} ${b}`); } });
test('no boulders below their height, some above', () => { const T = { m: [455, 520], share: .9 }; assert.equal(talusAt(T, 300, .9, .9), 0); assert.ok(talusAt(T, 700, .8, .8) > .9); assert.equal(talusAt(undefined, 700, 1, 1), 0); let q = 3; const B = block(() => ((q = (q * 16807) % 2147483647) - 1) / 2147483646, 1); assert.ok(B.i.length > 60); });
test('off unless a route asks', () => { for (const [id, o] of Object.entries(ENGINE_ROUTES)) if (id !== 'milford') for (const k of ['wallFalls', 'bore', 'seaToM']) if (!(id === 'kanab' && k === 'bore') && !(['castillo', 'glockner', 'stelvio'].includes(id) && k === 'wallFalls') && !(['timanfaya', 'amalfi', 'goingtothesun', 'hetchhetchy', 'ninhbinh', 'transfagarasan'].includes(id) && k === 'bore') && !(id === 'wuling' && k !== 'seaToM') && !(id === 'trollstigen' && k !== 'seaToM')) assert.ok(!o[k], `${id} ${k}`); });
test('wild streams and long rails only where a scene asks, and no stream hidden by its name', () => {
<<<<<<< HEAD
  for (const f of fs.readdirSync(new URL('../routes/scenes/', import.meta.url))) { if (f === 'milford.json' || f === 'teide.json' || f === 'stelvio.json' || f === 'glockner.json' || f === 'castillo.json' || f === 'amalfi.json' || f === 'chalten.json' || f === 'wuling.json' || f === 'trollstigen.json' || f === 'kotor.json' || f === 'bigsur.json' || f === 'tichka.json' || !f.endsWith('.json')) continue; const S = JSON.parse(fs.readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url))); assert.ok(!(S.streams || []).some((q) => q.wild), f); if (f !== 'lofoten.json' && f !== 'haleakala.json' && f !== 'machupicchu.json' && f !== 'rio.json' && f !== 'masca.json') assert.ok(![].concat(S.mountainRoad?.guardwalls || []).some((q) => q.minRunM), f); }
=======
  for (const f of fs.readdirSync(new URL('../routes/scenes/', import.meta.url))) { if (f === 'milford.json' || f === 'stelvio.json' || f === 'glockner.json' || f === 'castillo.json' || f === 'amalfi.json' || f === 'chalten.json' || f === 'wuling.json' || f === 'trollstigen.json' || f === 'kotor.json' || f === 'bigsur.json' || f === 'tichka.json' || !f.endsWith('.json')) continue; const S = JSON.parse(fs.readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url))); assert.ok(!(S.streams || []).some((q) => q.wild), f); if (f !== 'lofoten.json' && f !== 'haleakala.json' && f !== 'machupicchu.json' && f !== 'rio.json' && f !== 'masca.json' && f !== 'transfagarasan.json') assert.ok(![].concat(S.mountainRoad?.guardwalls || []).some((q) => q.minRunM), f); }
>>>>>>> origin/main
  assert.ok(!scene('milford').streams.some((q) => /forest|tree|grass/i.test(q.name)));
});
