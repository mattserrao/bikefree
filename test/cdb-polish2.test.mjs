// [cdb polish 2, 12 Dec] Côte des Brumes, the polish review's open items (PLAN.md "Côte des Brumes · polish 2"): the houses'
// aprons and no drive up to a deck (homesteads.js), the masonry's flag tops, the crown undersides' knob, High's near
// shadows, the built map's Môle entry once and no house under the gorge bridge.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { driveStrips, planHomestead } from '../js/world/toolbox/city/homesteads.js';
import { makeMasonryMaterial } from '../js/world/toolbox/materials/stonework.js';
import { LEAF_UNDER } from '../js/world/toolbox/vegetation/tree-engine.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const rect = { cx: 0, cz: 0, ux: 1, uz: 0, vx: 0, vz: 1, hu: 5, hv: 4 };

test('the Breton aprons: a strip round the main block, each piece on the ground under it', () => {
  const g = driveStrips([], (x, z) => .01 * x, [{ r: rect, w: 1 }]);
  assert.ok(g, 'an apron makes geometry without any drive');
  const p = g.attributes.position.array;
  let out = 0;
  for (let i = 0; i < p.length; i += 3) {
    assert.ok(Math.abs(p[i + 1] - (.01 * p[i] + .06)) < 1e-5, 'on the ground + 6 cm');
    assert.ok(Math.abs(p[i]) <= 6.001 && Math.abs(p[i + 2]) <= 5.001, 'within w of the walls');
    if (Math.abs(p[i]) > 5.5 || Math.abs(p[i + 2]) > 4.5) out++;
  }
  assert.ok(out > 0, 'reaches out from the walls');
  const n = g.attributes.normal.array;
  for (let i = 1; i < n.length; i += 3) assert.ok(n[i] > 0, 'faces up');
});

test('no drive up to a road far over the house (a bridge deck)', () => {
  const R = { rects: [rect], front: 0, key: 7, kind: 'house', parts: {} };
  const ctx = (y) => ({ roadNear: () => ({ px: 0, pz: -20, half: 3, y, dx: 1, dz: 0 }), free: () => true, breton: true, groundH: () => 0 });
  assert.ok(planHomestead(R, ctx(.5)), 'a road at the ground: a cour');
  assert.equal(planHomestead(R, ctx(40)), null, 'a deck 40 m up: none');
});

test('the masonry: flag tops only where a map asks', () => {
  assert.equal(makeMasonryMaterial({}).onBeforeCompile && true, true);
  const m0 = makeMasonryMaterial({}), m1 = makeMasonryMaterial({ flagTops: true });
  const sh = (m) => { const s = { uniforms: {}, vertexShader: '#include <common>\n#include <worldpos_vertex>', fragmentShader: '#include <common>\n#include <color_fragment>' }; m.onBeforeCompile(s); return s; };
  assert.equal(sh(m0).uniforms.msFlags.value, 0);
  assert.equal(sh(m1).uniforms.msFlags.value, 1);
  assert.match(sh(m1).fragmentShader, /float flg = top \? msFlags : 0\.;/);
  assert.match(read('js/world/graph-world.js'), /flagTops: this\.profile\.kit === 'breton'/);
});

test('the crowns\' undersides: off unless a map asks; Côte des Brumes asks', () => {
  assert.equal(LEAF_UNDER.value, 0);
  assert.match(read('js/world/graph-city.js'), /LEAF_UNDER\.value = this\.profile\.leafUnder \?\? 0;/);
  assert.equal(JSON.parse(read('routes/cities/longvalley.json')).profile.leafUnder, .35);
});

test('High: the near buildings cast into the live map, the bake eroded under them; the other levels as before', () => {
  const gw = read('js/world/graph-world.js');
  assert.match(gw, /this\.baked\.nearCast = on \? NEAR_CAST : null;/);
  assert.match(gw, /const on = this\.qualityKey === 'high' && !MOBILE/);
  assert.match(read('js/world/toolbox/atmosphere/baked-light.js'), /if \(this\.nearCast && o\.userData\.bakeCast && o\.userData\.bakeOcc && this\.nearCast\.test\(o\.name \|\| ''\)\) o\.castShadow = this\.ready;/);
});

test('the built map: the Môle\'s model-bridge entry once; no house beside the gorge bridge', () => {
  const g = JSON.parse(read('routes/cities/longvalley.json'));
  const mole = g.profile.modelBridges.filter(([a, o]) => Math.abs(a - 44.315559) < 2e-5 && Math.abs(o + 3.496159) < 2e-5);
  assert.equal(mole.length, 1);
  assert.match(read('tools/longvalley/mole_spur.mjs'), /if \(!MB\.some\(/);
  assert.match(read('tools/longvalley/world.py'), /if not on_span\(i\): out\.append/);
});
