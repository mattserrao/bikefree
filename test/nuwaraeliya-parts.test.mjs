// Tea Country: closed tea bushes (js/engine/tea-hedge.js), the pickers (toolbox/life/tea-pickers.js), a train on a line of its own over a viaduct (lineside-train.js "path"). [nuwaraeliya treatment, 26 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { skin, HEDGE } from '../js/engine/tea-hedge.js';
import { spotsOf } from '../js/world/toolbox/life/tea-pickers.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { kindOf } from '../js/engine/species.js';
const url = (p) => new URL(`../${p}`, import.meta.url), text = (p) => readFileSync(url(p), 'utf8'), S = JSON.parse(text('routes/scenes/nuwaraeliya.json')), kits = Object.assign({}, ...S.kits.map((k) => JSON.parse(text(k)).assets));

test('a tea bush is solid: it closes over its back, rounds off at its ends and stands well down in the ground', () => {
  assert.ok(HEDGE.footM < -1); for (let u = -1; u <= 1; u += .1) for (let a = 0; a <= Math.PI; a += .1) { const p = skin(u, a); assert.ok(p.every(Number.isFinite) && p[1] >= 0 && p[1] < HEDGE.highM * 1.1 && Math.abs(p[2]) < HEDGE.wideM * .56, `${u} ${a} ${p}`); }
  assert.ok(skin(0, Math.PI / 2)[1] > 1.5 * skin(1, Math.PI / 2)[1]); assert.ok(skin(0, 0)[1] < .01 && skin(0, Math.PI)[1] < .02);
});
test('nobody picks tea in the road, nor inside her neighbour', () => {
  for (const c of S.teaPickers.spots) { const P = spotsOf(c, { x: 0, z: 0, fx: 1, fz: 0 }, 3); assert.ok(P.length > 3); for (const p of P) assert.ok(Math.abs(p.z) >= 9 && Math.sign(p.z) === (c.side === 'left' ? -1 : 1)); P.forEach((p, i) => P.slice(i + 1).forEach((q) => assert.ok(Math.hypot(p.x - q.x, p.z - q.z) >= 1.7))); }
  for (const a of S.teaPickers.assets) assert.ok(kits[a] && kits[`${a}-lod1`], a);
});
test('the railway climbs gently, its arches stand under it, the train stays with the rider', () => {
  const T = S.linesideTrain, P = T.path; for (let i = 1; i < P.length; i++) assert.ok(Math.abs(P[i][2] - P[i - 1][2]) < .6, String(i)); T.keep.slice(1).forEach((k, i) => assert.ok(k[0] > T.keep[i][0] && k[1] > T.keep[i][1])); assert.ok(T.bridge[1] - T.bridge[0] > 250 && T.bridge[1] < P.length * 6); assert.ok(S.place.some((p) => p.asset === 'nu_viaduct_ashlar'));
});
test('the falls, the factory, the hill club; no block of flats; every model and every tree is known; light to download', () => {
  for (const n of ['Ramboda falls', 'The viaduct', 'The tea factory at Labookellie', 'The hill club']) assert.ok(S.sights.some((q) => q.name === n), n); assert.ok(!S.homes.place.some((h) => h.asset === 'sl_flat'));
  for (const p of S.place) if (p.asset.startsWith('nu_')) assert.ok(kits[p.asset], p.asset); for (const k of Object.values(ENGINE_ROUTES.nuwaraeliya.trees)) assert.equal(kindOf(k)[0], k);
  assert.ok(readdirSync(url('models/nuwaraeliya/')).reduce((a, f) => a + gzipSync(readFileSync(url(`models/nuwaraeliya/${f}`))).length, 0) < 2 * 1048576);
});
test('no other route has them unless it asks', () => {
  assert.ok(SCENE_FIELDS.teaPickers && ['path', 'keep', 'bridge'].every((k) => SCENE_FIELDS.linesideTrain.keys.includes(k)));
  for (const f of readdirSync(url('routes/scenes/'))) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'nuwaraeliya.json') { const q = JSON.parse(text(`routes/scenes/${f}`)); assert.ok(!q.teaPickers && !(f !== 'hardknott.json' && f !== 'sleepyhollow.json' && q.linesideTrain?.path), f); }
  for (const [id, r] of Object.entries(ENGINE_ROUTES)) if (id !== 'nuwaraeliya') assert.ok(!r.under?.more?.includes('cliptea') && !Object.values(r.trees || {}).includes('kudaella'), id);
});
