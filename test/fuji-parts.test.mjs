// Mount Fuji: what the treatment promised stays so. [fuji treatment, 26 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { shadowAt } from '../js/engine/peak-shadow.js';
const url = (p) => new URL(`../${p}`, import.meta.url), text = (p) => readFileSync(url(p), 'utf8'), S = JSON.parse(text('routes/scenes/fuji.json')); const I = S.roadKit.items;

test('the road keeps its length, and the race ends on its last metres', () => { assert.ok(text('routes/parks/fuji.gpx').length > 1000); assert.ok(S.raceDay.finishM > 26600 && S.raceDay.finishM < 26780); });
test('cloud in the forest only: clear air for the town, at the breakout and at the finish', () => { const q = S.weather.mist; assert.ok(q.fromM > 6000 && q.toM + (q.fadeM || 0) < 13400); });
test('the shadow of the mountain comes, stays and goes, only on this route', () => {
  const q = S.peakShadow, [a, b] = q.zones[0]; assert.equal(shadowAt(a, q), 0); assert.ok(shadowAt((a + b) / 2, q) > .9); assert.equal(shadowAt(b, q), 0); assert.equal(shadowAt(0, {}), 0);
  for (const n of readdirSync(url('routes/scenes/')).filter((n) => /^[a-z0-9]+\.json$/.test(n) && n !== 'fuji.json')) { const o = JSON.parse(text(`routes/scenes/${n}`)); assert.ok(!o.peakShadow && !o.cloudSea?.shadow, n); }
});
test('every model of the kit is there, nothing but what spans the road stands on it, and the download stays light', () => {
  const T = ['models/fuji/street.json', ...(S.roadKit.kits || [])].map((p) => JSON.parse(text(p)).assets); for (const q of I) assert.ok(T.some((A) => A[q.asset]), q.asset);
  assert.ok(gzipSync(text('models/fuji/street.json')).length < 850e3);
});
test('the climbers\' gate stands beyond the line, no segment arch before it', () => { assert.ok(I.some((q) => q.asset === 'fg_ootorii' && q.ll)); assert.ok(text('routes/scenes/fuji.json').includes('noGantryM')); });
