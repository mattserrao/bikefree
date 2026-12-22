// [mobile quality, 21 Dec 2026] A phone's picture: 2× within its pixel budget, 30 fps, auto resolution with a floor; the light
// rider model; the haze compiled in on phones only. (Run as a phone: the user agent set before the modules load.)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
Object.defineProperty(globalThis, 'navigator', { configurable: true, value: { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Mobile/15E148 Safari/604.1', maxTouchPoints: 5 } });
globalThis.window = { devicePixelRatio: 3, innerWidth: 393, innerHeight: 793 };
const { pixelRatioFor, QualityGovernor, PHONE_PX, PHONE_FLOOR } = await import('../js/world/render-core.js');

test('a phone draws at 2× on every tier, within its pixel budget; a tablet is not capped to a phone\'s', () => {
  for (const q of ['low', 'balanced', 'high']) assert.equal(pixelRatioFor(q, 1, 393, 793), 2);
  assert.ok(Math.abs(pixelRatioFor('low', 1, 440, 900) ** 2 * 440 * 900 - PHONE_PX) < 1);
  assert.ok(pixelRatioFor('low', 1, 1024, 1366) > 1);
});

test('auto resolution on a phone holds at its floor however slow the frames, and leaves a steady 30 fps alone', () => {
  const g = new QualityGovernor({ quality: 'low', enabled: true }); g.setTarget(30);
  for (let i = 0; i < 900; i++) g.sample(33.4, .033, true);
  assert.equal(g.scale, 1);
  for (let i = 0; i < 3000; i++) g.sample(60, .06, true);
  assert.equal(g.scale, PHONE_FLOOR);
});

test('a phone\'s saved settings move once to 30 fps with auto resolution; a choice after that is kept', async () => {
  const store = new Map([['bikefree.settings.v1', JSON.stringify({ resFixed: true, gfx: { fps: 0, autoRes: false, res: 2 } })]]);
  globalThis.localStorage = { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, String(v)), removeItem: (k) => store.delete(k) };
  const { loadSettings, saveSettings } = await import('../js/settings.js');
  const s = loadSettings();
  assert.deepEqual([s.gfx.fps, s.gfx.autoRes, s.gfx.res], [30, true, 1]);
  s.gfx = { ...s.gfx, fps: 60 }; saveSettings(s);
  assert.equal(loadSettings().gfx.fps, 60);
});

test('the light rider: a quarter of the triangles, over the model\'s own corners, every part kept', () => {
  const read = (f) => JSON.parse(readFileSync(new URL(`../models/${f}`, import.meta.url)));
  const full = read('rider.json'), lod = read('rider-lod.json');
  assert.equal(lod.verts, full.mesh.verts); assert.ok(lod.tris < 17000);
  assert.deepEqual(Object.keys(lod.parts), Object.keys(full.parts));
  const b = Buffer.from(lod.idx, 'base64'), idx = new Uint16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
  assert.equal(idx.length, lod.tris * 3); assert.ok(idx.every((v) => v < lod.verts));
});

test('the phone\'s haze is compiled in on phones only', () => {
  assert.match(readFileSync(new URL('../js/world/world.js', import.meta.url), 'utf8'), /installHaze\(\{ phone: MOBILE \}\)/);
});
