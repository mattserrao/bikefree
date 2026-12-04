// [tree-depth 3 Dec 2026] (user: "try 1–4 on a test branch … only in the CNY map", from the SmartImposter-WebGPU review,
// Project doc claude/smartimposter-review.md): depth on the tree cards, more photos a tree, the blue-noise swap and the
// canopy sky light — CNY turns them on, every other map keeps its cards and lighting exactly (shader-sources.test.mjs).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { impostorMaterial, ANGLES } from '../js/world/toolbox/vegetation/impostor-material.js';
import { blueNoiseTexture, BLUE_GLSL } from '../js/world/toolbox/vegetation/blue-noise.js';
import { CanopyLight, SKY_GAP, N as GAP_N, CELL as GAP_CELL } from '../js/world/toolbox/atmosphere/canopy-light.js';
import { EFFECTS } from '../js/world/toolbox/effects/index.js';

const card = (o) => impostorMaterial(new THREE.Texture(), 5, 1536, 640, { ft: .6, tileIn: 1.5, msaa: true, normAtlas: null, ...o });

test('the cards: off by default; CNY\'s options each add their own shader and program key', () => {
  const plain = card({}), cny = card({ angles: 16, depthAtlas: { texture: new THREE.Texture() }, blue: true });
  assert.equal(ANGLES, 12);
  assert.ok(!/gl_FragDepth|uDepth|teBN/.test(plain.fragmentShader), 'default cards write no depth and keep the hash dissolve');
  assert.ok(/gl_FragDepth/.test(cny.fragmentShader) && /USE_LOGARITHMIC_DEPTH_BUFFER/.test(cny.fragmentShader), 'depth written (not under a log depth buffer)');
  assert.ok(/\* 16\./.test(cny.vertexShader), '16 photos a tree');
  assert.ok(/teBN\(vTJ\)/.test(cny.fragmentShader) && /vTJ = teJ\(o\.xz\)/.test(cny.vertexShader), 'blue noise keyed by the tree');
  assert.notEqual(plain.customProgramCacheKey(), cny.customProgramCacheKey());
  assert.ok(cny.uniforms.uDepth?.value && cny.uniforms.uBlue?.value, 'its textures bound');
});

test('the blue-noise tile: 64 × 64, an even ramp, points spread wider than white noise', () => {
  const t = blueNoiseTexture(), d = t.image.data, N = 64;
  assert.equal(d.length, N * N);
  const q = [0, 0, 0, 0]; for (const v of d) q[v >> 6]++;
  assert.deepEqual(q, [1024, 1024, 1024, 1024]);
  const pts = []; for (let i = 0; i < N * N; i++) if (d[i] < 26) pts.push([i % N, (i / N) | 0]);
  let mean = 0;
  for (const p of pts) { let m = 1e9; for (const r of pts) { if (r === p) continue; let dx = Math.abs(p[0] - r[0]), dy = Math.abs(p[1] - r[1]); dx = Math.min(dx, N - dx); dy = Math.min(dy, N - dy); m = Math.min(m, Math.hypot(dx, dy)); } mean += m; }
  mean /= pts.length;
  assert.ok(mean > 1.3 * .5 / Math.sqrt(pts.length / (N * N)), `mean nearest neighbour ${mean.toFixed(2)}`);
  assert.ok(/texelFetch\(uBlue/.test(BLUE_GLSL));
});

test('the canopy sky light: a closed stand goes dim, a lone tree barely changes the ground, open ground stays lit', () => {
  const L = new CanopyLight();
  const stand = [], lone = [[600, 0, 5, .92]];
  for (let x = -100; x <= 100; x += 7) for (let z = -100; z <= 100; z += 7) stand.push([x, z, 4.5, .92]);
  const crowns = function* () { yield* stand; yield* lone; };
  L.flush({ position: new THREE.Vector3(0, 0, 0) }, crowns);
  const box = SKY_GAP.bfSkyBox.value, at = (x, z) => { const i = Math.floor((x - box.x) / GAP_CELL), j = Math.floor((z - box.y) / GAP_CELL); return L.data[(j * GAP_N + i) * 4] / 255; };
  assert.ok(at(0, 0) < .55 && at(0, 0) >= .32 - 1e-3, `under the stand ${at(0, 0)}`);
  assert.ok(at(600, 0) > .8, `the lone tree ${at(600, 0)}`);
  assert.ok(at(-600, -600) > .99, `open ground ${at(-600, -600)}`);
  assert.ok(EFFECTS.canopyLight, 'registered as an effect');
});

test('CNY turns on depth, the blue-noise swap and the sky light (12 photos a tree, as before: user, 3 Dec); SKAN, NYC and PGH stay as they were', () => {
  const cny = JSON.parse(readFileSync(new URL('../routes/cities/cny.json', import.meta.url)));
  assert.deepEqual(cny.profile.trees, { nearM: 55, depthCards: true, blueDissolve: true, fitCells: true, evenSpecies: true, standShade: .8, thinFar: [900, 1800, .5], sizeBands: true });
  assert.ok(cny.effects.canopyLight);
  for (const id of ['skan', 'nyc', 'pgh']) {
    const j = JSON.parse(readFileSync(new URL(`../routes/cities/${id}.json`, import.meta.url)));
    const t = j.profile?.trees || {};
    assert.ok(!t.depthCards && !t.angles && !t.blueDissolve && !j.effects?.canopyLight, id);
  }
});
