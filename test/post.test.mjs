// The post stack's shaders (js/world/toolbox/atmosphere/post.js, visual rework 6 Dec 2026): every function and uniform a
// pass calls is declared in that pass, the tiers' defines are set, and the grade's LUT keeps black, white and grey.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PostFX, POST_TIERS, buildGradeLUT, gradeFor, GRADES } from '../js/world/toolbox/atmosphere/post.js';

test('each post pass declares what it calls (GTAO, contact shadows, the air, the TAA, the finish)', () => {
  const P = new PostFX({ getPixelRatio: () => 1 }, { tier: 'high' });
  const checks = [['viewZ(', 'float viewZ('], ['viewPos(', 'vec3 viewPos('], ['applyAtmo(', 'vec3 applyAtmo('], ['aoUp(', 'vec3 aoUp('], ['cas(', 'vec3 cas('], ['flare(', 'vec3 flare('], ['histAt(', 'vec3 histAt('], ['normalAt(', 'vec3 normalAt(']];
  for (const [name, m] of [['ao', P.aoMat], ['resolve', P.resolveMat], ['taa', P.taaMat], ['finish', P.finishMat]]) {
    const fs = m.fragmentShader;
    for (const [use, decl] of checks) if (fs.includes(use)) assert.ok(fs.includes(decl), `${name} uses ${use} without ${decl}`);
    for (const u of fs.matchAll(/uniform [a-z0-9 ]+ (u[A-Z]\w+|t[A-Z]\w+)/g)) assert.ok(u[1] in m.uniforms || ['tDepth'].includes(u[1]) && 'tDepth' in m.uniforms, `${name}: uniform ${u[1]} has no value`);
  }
  assert.equal(P.aoMat.defines.AO_SLICES, POST_TIERS.high.aoSlices);
  assert.equal(P.shaftMat.defines.SHAFT_TAPS, POST_TIERS.high.shaftTaps);
  P.dispose();
});

test('the grade LUT: a neutral grade is the identity; every preset keeps black black and white white', () => {
  const id = { ...GRADES.midday, temperature: 0, tint: 0, contrast: 1, saturation: 1, lift: [0, 0, 0], gamma: 1, gain: [1, 1, 1], split: 0 };
  const t = buildGradeLUT(id, 8), d = t.image.data, at = (r, g, b) => d.subarray(((b * 8 + g) * 8 + r) * 4, ((b * 8 + g) * 8 + r) * 4 + 3);
  for (const [r, g, b] of [[0, 0, 0], [7, 7, 7], [3, 5, 1], [7, 0, 2]]) {
    const v = at(r, g, b), want = [r, g, b].map((x) => Math.round(x / 7 * 255));
    v.forEach((x, k) => assert.ok(Math.abs(x - want[k]) <= 1, `identity at ${[r, g, b]}: ${[...v]} vs ${want}`));
  }
  for (const time of Object.keys(GRADES)) {
    const L = buildGradeLUT(gradeFor(time), 8).image.data;
    assert.ok(Math.max(L[0], L[1], L[2]) <= 12, `${time}: black stays near black`);
    const w = (7 * 64 + 7 * 8 + 7) * 4; assert.ok(Math.min(L[w], L[w + 1], L[w + 2]) >= 225, `${time}: white stays near white`);
  }
});

test('a map\'s grade block lays over its time\'s preset', () => {
  const g = gradeFor('golden', { saturation: 1.2 });
  assert.equal(g.saturation, 1.2); assert.equal(g.temperature, GRADES.golden.temperature);
});

test('no shader reads the removed screen-space reflection uniforms (bfPrev*): the cube capture replaced them', async () => {
  const { readdirSync, readFileSync, statSync } = await import('node:fs');
  const walk = (d) => readdirSync(d).flatMap((f) => { const p = `${d}/${f}`; return statSync(p).isDirectory() ? walk(p) : p.endsWith('.js') ? [p] : []; });
  for (const p of walk(new URL('../js', import.meta.url).pathname)) assert.doesNotMatch(readFileSync(p, 'utf8'), /bfPrev(On|Tex|VP|V)\b/, p);
});
