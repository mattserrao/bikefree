import test from 'node:test';
import assert from 'node:assert/strict';
import { ShaderLib } from '../vendor/three.js';
import { EASE, SWAP_M, LIFT, PERSON_GLSL, easeToCard } from '../js/world/toolbox/life/figures/person-light.js';
import { impostorMaterial } from '../js/world/toolbox/life/figures/impostors.js';
import { figureMaterial } from '../js/world/toolbox/life/figures/people.js';

const compile = (m) => { const s = { uniforms: {}, vertexShader: ShaderLib.physical.vertexShader, fragmentShader: ShaderLib.physical.fragmentShader }; m.onBeforeCompile(s); return s; };
const near = { value: null }, ease = { value: null }, card = { near, ease };

test('a spectator has its card\'s light before it is handed over, and its own by arm\'s length', () => {
  assert.ok(EASE[0] < EASE[1] && EASE[1] <= 12 - SWAP_M, 'the easing ends inside the dissolve (front row: 12 m)');
});

test('card and figure take their light from the same code', () => {
  const a = compile(impostorMaterial({}, { uTime: {}, near, wear: true })), b = compile(figureMaterial({}, { cloth: true, card }));
  for (const s of [a, b]) { assert.ok(s.vertexShader.includes(PERSON_GLSL) && s.vertexShader.includes('bfPersonNormal(bfTo')); assert.ok(s.fragmentShader.includes(String(LIFT))); }
  assert.ok(b.fragmentShader.includes('bfShirtFar(vWp') && b.fragmentShader.includes('bfRaw = wardRaw') && a.vertexShader.includes('bfShirtFar(vShirt'), 'the same plain shirt');
  assert.ok(b.vertexShader.includes('bfFigN = figN'));
});

test('the dissolve leaves no pixel to both or to neither', () => {
  const a = compile(impostorMaterial({}, { uTime: {}, near })), b = compile(figureMaterial({}, { card }));
  assert.ok(a.fragmentShader.includes('bfDoor(gl_FragCoord.xy) >= vShare') && b.fragmentShader.includes('bfDoor(gl_FragCoord.xy) < vPerson.y'));
});

test('figures without cards are left as they were', () => {
  const s = compile(figureMaterial({}, { cloth: true })); assert.ok(!s.fragmentShader.includes('vPerson') && !s.vertexShader.includes('bfFigN'));
  assert.notEqual(figureMaterial({}, { card }).customProgramCacheKey(), figureMaterial({}).customProgramCacheKey());
});
