// [snaefell treatment, 26 Dec 2026] the moor's plants, the four-horned sheep, the tram without smoke, the coast drawn in, the names painted only at their place
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { MORE_MOOR } from '../js/engine/moor-plants.js';
import { ANIMALS } from '../js/world/toolbox/life/figures/animals.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';

const text = (p) => readFileSync(new URL('../' + p, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/snaefell.json'));
test('gorse and ling: near and far kinds, light enough, only on this route', () => {
  const x = { place: ENGINE_ROUTES.snaefell.ground }; for (const [k, most] of [['whin', 3200], ['ling', 400]]) { const L = MORE_MOOR[k](x); assert.equal(L.length, 2); for (const q of L) { const t = q.build.i.length / 3; assert.ok(t > 10 && t < most, `${q.name} ${t}`); assert.ok(!q.shadow); } assert.ok(L[0].far.build.i.length < L[0].build.i.length); }
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.under?.more?.includes('whin') || r.ground?.moor).map(([id]) => id), ['snaefell']);
});
test('the Loaghtan stands in the scene, the tram has no smoke, the flags are the race’s own', () => {
  assert.ok(ANIMALS.loaghtan.build); assert.ok(S.herdSpots.some((h) => h.kind === 'loaghtan')); assert.equal(S.linesideTrain.smoke, false); assert.ok(SCENE_FIELDS.raceDay.keys.includes('poleFlag') && S.raceDay.poleFlag);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'snaefell.json')) { const q = JSON.parse(text(`routes/scenes/${f}`)); assert.ok(!q.raceDay?.poleFlag && (f === 'nuwaraeliya.json' || q.linesideTrain?.smoke !== false), f); }
});
test('the inn’s name is on no road but its own', () => assert.ok(!S.raceDay.paintWords.some((w) => /CREG/i.test(w))));
