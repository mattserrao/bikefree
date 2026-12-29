// Iten: the runners' places, the drops' rails and the farms [iten treatment, 26 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { runAt, ringAt, pathLat } from '../js/world/toolbox/life/run-group.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/iten.json', import.meta.url)));
test('runners beside the rider wait, keep his pace and let him go', () => {
  const c = { way: 'beside', fromM: 1000, toM: 2000, leadM: 8 }; assert.equal(runAt(c, 900).run, false); assert.equal(runAt(c, 900).m, 1034);
  let was = runAt(c, 1000).m; for (let s = 1005; s <= 2000; s += 5) { const q = runAt(c, s); assert.ok(q.run && q.m >= was - .01 && q.m > s && q.m < s + 40, String(s)); was = q.m; } assert.ok(runAt(c, 2300).m < 2300 && !runAt(c, 2300).run);
});
test('those who come towards him pass him where the scene says; those he catches up are there too', () => {
  assert.equal(runAt({ way: 'meet', atM: 500 }, 500).m, 500); assert.ok(runAt({ way: 'meet', atM: 500 }, 400).m > 500 && runAt({ way: 'meet', atM: 500 }, 400).back); assert.ok(runAt({ way: 'pass', atM: 500 }, 400).m > 400 && runAt({ way: 'pass', atM: 500 }, 600).m < 600);
});
test('a track is closed: one lap on, the same place, and no jump on the way', () => {
  const L = 2 * (78 + Math.PI * 30); assert.ok(Math.hypot(ringAt(3, 78, 30)[0] - ringAt(3 + L, 78, 30)[0], ringAt(3, 78, 30)[1] - ringAt(3 + L, 78, 30)[1]) < 1e-6); for (let u = 0; u < L; u++) { const a = ringAt(u, 78, 30), b = ringAt(u + 1, 78, 30); assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) < 1.001); }
});
test('only this route has runners, and none of them runs in the lane', () => {
  assert.ok(SCENE_FIELDS.runGroups); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'iten.json' && f !== 'monza.json')) assert.ok(!/"runGroups"/.test(readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8')), f);
  for (const g of S.runGroups.groups) if (g.lat) assert.ok(g.lat[0] >= 4.8, JSON.stringify(g.lat)); for (const p of S.runGroups.paths) for (let m = p.fromM; m < p.toM; m += 7) assert.ok(pathLat(p, m) - p.wideM / 2 > 4.8);
  const kit = JSON.parse(readFileSync(new URL('../models/iten/street.json', import.meta.url))).assets; for (const q of S.roadKit.items) assert.ok(kit[q.asset], q.asset);
});
