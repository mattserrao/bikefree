// Tre Cime's own parts: the lake that mirrors the towers, the rose light at the top, the three towers. [trecime treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { stillAt } from '../js/engine/still-lake.js';
import { summitAt } from '../js/engine/summit-light.js';
import { makeLakeWaterMaterial } from '../js/world/toolbox/materials/surfaces.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/trecime.json'));

test('the lake mirrors only along its shore, and comes and goes softly', () => {
  const q = S.stillLake; assert.equal(stillAt(q, q.fromM - 1), 0); assert.equal(stillAt(q, q.toM + 1), 0); assert.equal(stillAt(q, (q.fromM + q.toM) / 2), 1); assert.ok(q.toM - q.fromM <= 700, 'the scene is drawn twice there: a short stretch'); let was = 0; for (let s = q.fromM; s < q.toM; s += 2) { const k = stillAt(q, s); assert.ok(Math.abs(k - was) < .08); was = k; }
});

test('the lake\'s own water still has the lines the mirror hooks on to', () => {
  const f = makeLakeWaterMaterial({}, '#2f8a8e', '#7fc0ae', '#1f3326').fragmentShader; for (const l of ['uniform float bfMirror;', 'refl = mix(refl, ssr.rgb, ssr.a);', '* bfMirror;']) assert.ok(f.includes(l), l);
});

test('stillLake is off unless a scene asks', () => {
  assert.ok(SCENE_FIELDS.stillLake); for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((n) => n.endsWith('.json') && !['aoraki.json', 'trecime.json', 'dynjandi.json', 'hetchhetchy.json', 'icefields.json', 'kigali.json', 'kyoto.json', 'lemmon.json', 'marrakech.json', 'merzouga.json', 'ninhbinh.json', 'sleepyhollow.json', 'transfagarasan.json', 'tremola.json'].includes(n))) assert.ok(!read(`routes/scenes/${n}`).includes('"stillLake"'), n);
});

test('the towers glow only near the top, and grow redder to the finish', () => {
  const k = S.summitLight.keys; assert.equal(summitAt(k, 4000)[1], 0); let was = 0; for (let s = 4600; s <= 7560; s += 100) { const [, g] = summitAt(k, s); assert.ok(g >= was, `${s}`); was = g; } assert.ok(was > 2);
});

test('one set of towers, the old one gone, within its weight', () => {
  const A = JSON.parse(read('models/trecime/trecime.json')).assets; assert.equal(S.place.filter((p) => p.asset === 'tc_cime').length, 1); assert.ok(!S.place.some((p) => p.asset === 'it_cime')); assert.ok(A.tc_cime.triangles > 9000 && A.tc_cime.triangles < 26000); for (const p of S.place) if (p.asset.startsWith('tc_')) assert.ok(A[p.asset], p.asset);
});
