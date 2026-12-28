// What the Dynjandi treatment added to the toolbox: a waterfall as a veil down a mountain wall; the route's own map. [dynjandi treatment, 25 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { along, ledges, VeilWall } from '../js/world/toolbox/landscape/veil-wall.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { ICELAND_KINDS } from '../js/engine/iceland-trees.js';
import * as THREE from '../vendor/three.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/dynjandi.json'), L = S.veilWall[0].line;

test('the veil widens on its way down and its ledges run from the lip to the foot', () => {
  const Y = ledges(L, 23, 5); assert.equal(Y[0], L[0][1]); assert.ok(Math.abs(Y.at(-1) - L.at(-1)[1]) < 1e-6); Y.slice(1).forEach((y, i) => assert.ok(y < Y[i]));
  assert.ok(along(L, L.at(-1)[1])[1] > 2 * along(L, L[0][1])[1]); const m = (L[0][1] + L.at(-1)[1]) / 2, [s, w] = along(L, m); assert.ok(s > L[0][0] && s < L.at(-1)[0] && w > L[0][2] && w < L.at(-1)[2]);
});
test('it is two draws, light on Light, and every corner is a number', () => {
  const make = (low) => new VeilWall(new THREE.Group(), S.veilWall, { toLocal: () => ({ x: 0, z: 0 }), heightAt: () => 0, low }).group; const n = (g) => g.children.reduce((a, m) => a + (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3, 0), hi = make(false), lo = make(true);
  assert.equal(hi.children.length, 2); assert.ok(n(hi) < 90000 && n(lo) < n(hi) / 4, `${n(hi)} ${n(lo)}`); for (const m of hi.children) assert.ok(m.geometry.attributes.position.array.every(Number.isFinite));
});
test('only the scene that asks has it, and the birch keeps its names', () => {
  assert.ok(SCENE_FIELDS.veilWall); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'dynjandi.json' && f !== 'hardknott.json' && f !== 'iten.json' && f !== 'nuwaraeliya.json' && f !== 'furka.json' && f !== 'transfagarasan.json') assert.ok(!('veilWall' in read(`routes/scenes/${f}`)), f); assert.deepEqual(Object.keys(ICELAND_KINDS), ['dalbirki', 'kjarrbirki']);
});
