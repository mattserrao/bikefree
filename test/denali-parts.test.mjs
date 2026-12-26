// Denali's parts for the toolbox: a braided river's layout (toolbox/landscape/braid-plan.js), its drawing in the ground (js/engine/braid.js), a herd that crosses the road ahead (toolbox/life/herd-crossing.js), the cloud that leaves a summit (js/engine/summit-cloud.js). [denali treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { planBraids, braidClearings, braidLine, MOST } from '../js/world/toolbox/landscape/braid-plan.js';
import { braidGround, braidUniforms } from '../js/engine/braid.js';
import { crossingPlan, clearAt, goneAt } from '../js/world/toolbox/life/herd-crossing.js';
import { closedAt } from '../js/engine/summit-cloud.js';
import { ANIMALS } from '../js/world/toolbox/life/figures/animals.js';

const S = JSON.parse(readFileSync(new URL('../routes/scenes/denali.json', import.meta.url))), flat = (la, lo) => ({ x: lo, z: la });
test('a braided river: gravel where its bed is, water inside the gravel, nothing outside; the same every time', () => {
  const q = { path: [[0, 0, 120, 120], [0, 600, 160, 140], [80, 1300, 150, 150]], channels: 6, seed: 3, pools: [[190, 700, 14]] }, B = planBraids([q], flat), L = braidLine([{ x: 0, z: 0, l: 120, r: 120 }, { x: 600, z: 0, l: 160, r: 140 }]);
  assert.ok(L.length > 60); assert.equal(B.at(600, 0) > .9 || B.water(600, 0) > 0, true); assert.equal(B.at(600, 400), 0); let wet = 0, gravel = 0; for (let x = 200; x < 1100; x += 7) for (let z = -90; z < 90; z += 7) { if (B.at(x, z) > .5) gravel++; if (B.water(x, z) > 0) { wet++; assert.ok(B.at(x, z) > .4, 'water lies in gravel'); } }
  assert.ok(gravel > 1500); assert.ok(wet / gravel > .04 && wet / gravel < .5, `${wet / gravel} of it is water`); assert.ok(B.water(700, 190) > 5, 'the pond'); assert.deepEqual(planBraids([q], flat).data, B.data); assert.ok(braidClearings(B).length > 50);
});
test('the ground of a route without braids is as before; the picture of Denali\'s fits a texture', () => {
  assert.deepEqual(braidUniforms(null), {}); assert.deepEqual(braidGround({}), { key: '', pars: '', late: '' }); assert.ok(S.braids.length <= MOST); const k = 111319, c = Math.cos(63.6 * Math.PI / 180), B = planBraids(S.braids, (la, lo) => ({ x: (lo + 149.7) * k * c, z: -(la - 63.6) * k })); assert.ok(Math.max(B.w, B.h) <= 4096);
});
test('the herd is off the road before the rider is there, at any speed', () => {
  for (const c of S.herdCrossing) { const P = crossingPlan(c, 1), len = clearAt(P); assert.equal(goneAt(c.leadM + 1, c.leadM, c.clearM, len), 0); const gone = goneAt(c.clearM, c.leadM, c.clearM, len); for (const p of P) assert.ok(p.a + Math.min(p.b - p.a, Math.max(0, gone - p.wait)) >= 5.9, 'still in the lane'); assert.ok(c.clearM >= 12); }
});
test('the cloud is shut, then open; every animal named in the scene has a model', () => {
  const q = S.summitCloud; assert.equal(closedAt(q, q.fromM - 1), 1); assert.equal(closedAt(q, q.toM + 1), 0); for (const h of [...S.herdSpots, ...S.herdCrossing]) for (const k of [].concat(h.kind)) assert.ok(ANIMALS[k], k);
});
test('the seated land, the road past the end and fur are off unless asked for', async () => {
<<<<<<< HEAD
  const HK = 'hardknott', { readFileSync } = await import('node:fs'), src = (f) => readFileSync(new URL('../js/' + f, import.meta.url), 'utf8'); for (const k of ['seat: true', 'roadPast: true', "softVerge: 'fine'"]) assert.deepEqual(src('engine/routes.js').split('\n').filter((l) => l.includes(k)).map((l) => l.match(/^\s*(?:\{ const o = )?ENGINE_ROUTES\.(\w+)/)?.[1] || l.trim().split(':')[0]), k === 'roadPast: true' ? ['haivan', 'dynjandi', 'jokulsarlon', 'rio', 'chapmans', 'denali', 'tichka', 'chalten', 'eriecanal', HK, 'giants', 'timanfaya', 'masca', 'teide'] : k.startsWith('soft') ? ['ninhbinh', 'vik', 'dynjandi', 'jokulsarlon', 'marrakech', 'haleakala', 'wuling', 'meteora', 'denali', 'roubaix', 'skaneateles', 'eriecanal', 'hellsgate', 'siena', 'mapileng', 'trecime', 'stelvio', 'goingtothesun', 'hetchhetchy', 'bigsur', HK, 'santorini', 'cairo', 'giants', 'timanfaya', 'masca', 'teide'] : ['ninhbinh', 'haivan', 'vik', 'dynjandi', 'jokulsarlon', 'rio', 'wuling', 'denali', 'roubaix', 'skaneateles', 'eriecanal', 'hellsgate', 'mapileng', 'trecime', 'stelvio', 'goingtothesun', 'hetchhetchy', HK, 'cairo', 'giants', 'timanfaya', 'masca', 'kyoto', 'teide'], k);      // (the fine verge: Haleakalā and Siena ask for it too)
  const { animalParts } = await import('../js/world/toolbox/life/figures/animals.js'), furry = Object.keys(ANIMALS).filter((k) => animalParts(k).some((q) => q.part >= 40 && q.part < 60)).sort(); assert.deepEqual(furry, ['caribouBull', 'caribouCow', 'dallRam', 'grizzly', 'grizzlyCub', 'moose', 'mooseCalf', 'ptarmigan', 'tolterBlack', 'tolterDun', 'tolterFlaxen', 'tolterGrey', 'tolterPinto', 'tolterSilver', 'wolf']);
=======
  const HK = 'hardknott', { readFileSync } = await import('node:fs'), src = (f) => readFileSync(new URL('../js/' + f, import.meta.url), 'utf8'); for (const k of ['seat: true', 'roadPast: true', "softVerge: 'fine'"]) assert.deepEqual(src('engine/routes.js').split('\n').filter((l) => l.includes(k)).map((l) => l.match(/^\s*(?:\{ const o = )?ENGINE_ROUTES\.(\w+)/)?.[1] || l.trim().split(':')[0]), k === 'roadPast: true' ? ['haivan', 'dynjandi', 'jokulsarlon', 'rio', 'chapmans', 'denali', 'tichka', 'chalten', 'eriecanal', 'transfagarasan', HK, 'giants', 'timanfaya', 'masca'] : k.startsWith('soft') ? ['ninhbinh', 'vik', 'dynjandi', 'jokulsarlon', 'marrakech', 'haleakala', 'wuling', 'meteora', 'denali', 'roubaix', 'skaneateles', 'eriecanal', 'hellsgate', 'siena', 'mapileng', 'trecime', 'stelvio', 'transfagarasan', 'goingtothesun', 'hetchhetchy', 'bigsur', HK, 'santorini', 'cairo', 'giants', 'timanfaya', 'masca'] : ['ninhbinh', 'haivan', 'vik', 'dynjandi', 'jokulsarlon', 'rio', 'wuling', 'denali', 'roubaix', 'skaneateles', 'eriecanal', 'hellsgate', 'mapileng', 'trecime', 'stelvio', 'transfagarasan', 'goingtothesun', 'hetchhetchy', HK, 'cairo', 'giants', 'timanfaya', 'masca', 'kyoto'], k);      // (the fine verge: Haleakalā and Siena ask for it too)
  const { animalParts } = await import('../js/world/toolbox/life/figures/animals.js'), furry = Object.keys(ANIMALS).filter((k) => animalParts(k).some((q) => q.part >= 40 && q.part < 60)).sort(); assert.deepEqual(furry, ['brownBear', 'brownBearCub', 'caribouBull', 'caribouCow', 'dallRam', 'grizzly', 'grizzlyCub', 'moose', 'mooseCalf', 'ptarmigan', 'tolterBlack', 'tolterDun', 'tolterFlaxen', 'tolterGrey', 'tolterPinto', 'tolterSilver', 'wolf']);
>>>>>>> origin/main
});
