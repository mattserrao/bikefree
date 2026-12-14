// [res, 4 Dec 2026] (user: "auto resolution drop to 50%" and "allow forced resolution selection (drop down menu, toggle
// to disable auto-resolution)")
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { QualityGovernor, RES_LADDER, HORIZON_LEVEL, RES_CHOICES } from '../js/world/render-core.js';

test('auto resolution steps down to 50% before the horizon comes in', () => {
  assert.deepEqual(RES_LADDER.slice(0, 6), [1, .9, .8, .7, .6, .5]);
  assert.equal(RES_LADDER[HORIZON_LEVEL], .5);
  const seen = [];
  const g = new QualityGovernor({ quality: 'balanced', enabled: true, onScale: (s) => seen.push(s) });
  for (let i = 0; i < 2000; i++) g.sample(40, .1);   // a GPU far over budget, for long enough to walk the whole ladder
  assert.equal(g.scale, .5);
  assert.ok(seen.includes(.6) && seen.includes(.5));
  assert.equal(g.level, RES_LADDER.length - 1);
});

test('a forced resolution holds whatever the frame times, and auto gives it back', () => {
  const seen = [];
  const g = new QualityGovernor({ quality: 'balanced', enabled: true, onScale: (s) => seen.push(s) });
  g.setForced(.7);
  assert.equal(g.scale, .7); assert.deepEqual(seen, [.7]);
  for (let i = 0; i < 2000; i++) g.sample(40, .1);
  assert.equal(g.scale, .7); assert.equal(g.level, 0);
  g.setForced(.2); assert.equal(g.scale, .5);   // (clamped to the menu's range)
  g.setForced(null); assert.equal(g.scale, 1);
  assert.deepEqual(RES_CHOICES, [2, 1.75, 1.5, 1.25, 1, .9, .8, .7, .6, .5]);
});

test('More graphics: an Auto resolution toggle and a Resolution menu, saved with the other settings; the worlds apply it', () => {
  const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
  assert.match(html, /id="pAutoRes"/);
  assert.match(html, /<select id="pRes">(<option value="[\d.]+">\d+%<\/option>){10}<\/select>/);   // ([res, 14 Dec] 200 % to 50 %)
  assert.match(readFileSync(new URL('../js/settings.js', import.meta.url), 'utf8'), /autoRes: false, res: 1/);
  for (const f of ['graph-world', 'world', 'endless-world']) assert.match(readFileSync(new URL(`../js/world/${f}.js`, import.meta.url), 'utf8'), /setForced\(this\.gfx\.autoRes === false \? this\.gfx\.res : null\)/, f);
});

test('[taa shake] the TAA reprojection uses the unjittered projection (the jitter is the scene draw\'s only)', () => {
  const s = readFileSync(new URL('../js/world/toolbox/atmosphere/post.js', import.meta.url), 'utf8');
  // [visual rework] the projection is put back right after the scene draw, before any pass reads it
  const draw = s.indexOf('r.setRenderTarget(target); r.render(scene, camera);'), restore = s.indexOf('e[8] = e8; e[9] = e9; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();');
  const taa = s.indexOf('const T = this.taaMat.uniforms; this._depthU(T, target, camera, W, H);');
  assert.ok(draw > 0 && restore > draw && taa > restore);
});

test('small things take and cast no live shadow on every map (a map can opt out with profile.lean.smallThings false)', () => {
  const g = readFileSync(new URL('../js/world/graph-world.js', import.meta.url), 'utf8');
  assert.equal((g.match(/this\.profile\.lean\?\.smallThings !== false \? THIN_THINGS : null/g) || []).length, 2);
});

test('[11 Dec, user: auto resolution off by default, 100 %] a saved auto resolution goes off at 100 % once; turning it on after is kept', async () => {
  const store = new Map();
  globalThis.localStorage = { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, String(v)), removeItem: (k) => store.delete(k) };
  const { loadSettings, saveSettings, DEFAULT_SETTINGS } = await import('../js/settings.js');
  assert.equal(DEFAULT_SETTINGS.gfx.autoRes, false);
  assert.equal(DEFAULT_SETTINGS.gfx.res, 1);
  store.set('bikefree.settings.v1', JSON.stringify({ gfx: { autoRes: true, res: 0.7 } }));   // (saved before: auto on, 70 %)
  let s = loadSettings();
  assert.equal(s.gfx.autoRes, false); assert.equal(s.gfx.res, 1);
  s.gfx = { ...s.gfx, autoRes: true }; saveSettings(s);
  assert.equal(loadSettings().gfx.autoRes, true);
});

// [res, 14 Dec 2026] (user: "ensure max starting resolution is 1920x1080. Allow users to go above 100% if their monitor supports it")
test('100 % draws at most 1920 × 1080 (by area); above 100 % goes to the screen\'s own pixels and no further', async () => {
  const { basePixelRatio, pixelRatioFor, maxResScale } = await import('../js/world/render-core.js');
  const px = (q, w, h, s = 1) => Math.round(w * pixelRatioFor(q, s, w, h)) * Math.round(h * pixelRatioFor(q, s, w, h));
  globalThis.window = { devicePixelRatio: 1 };
  assert.equal(px('balanced', 1920, 1080), 1920 * 1080); assert.equal(maxResScale('balanced', 1920, 1080), 1);   // a 1080p monitor: nothing above 100 %
  assert.equal(pixelRatioFor('balanced', 1.5, 1920, 1080), 1);                                                      // (asked for 150 %: its own pixels)
  assert.equal(px('balanced', 2560, 1440), 1920 * 1080); assert.ok(Math.abs(maxResScale('balanced', 2560, 1440) - 4 / 3) < 1e-9);
  assert.equal(px('balanced', 1366, 768), 1366 * 768);                                                               // a smaller screen: its own
  globalThis.window = { devicePixelRatio: 2 };
  assert.ok(px('high', 1512, 982) <= 1920 * 1080 + 4000); assert.ok(maxResScale('high', 1512, 982) > 1.6);         // a Retina laptop
  assert.equal(pixelRatioFor('high', 4, 1512, 982), 2);                                                              // never past the screen
  assert.ok(basePixelRatio('low', 390, 844) === 1);                                                                  // a phone on Light: as before
  delete globalThis.window;
  const g = new QualityGovernor({ quality: 'balanced', enabled: true, onScale: () => {} });
  g.setForced(1.5); assert.equal(g.scale, 1.5);                                                                      // the menu's 150 % holds
});
