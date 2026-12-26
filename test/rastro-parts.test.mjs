// [rastro treatment, 26 Dec 2026] The Serra do Rio do Rastro: its folded road stands on coped walls, lamplit, and what the engine does for it is asked for by this route alone.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js'; import { castSkin } from '../js/engine/cast-wall.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/rastro.json', import.meta.url), 'utf8'));
test('the wall: coped on both sides, a lamp at least every 110 m (two are left out before the raised camera), nothing in the road', () => {
  assert.equal(S.terraceWalls.length, 2); const L = S.roadKit.items.filter((q) => q.asset === 'poste').map((q) => q.atM).sort((a, b) => a - b), gap = Math.max(...L.slice(1).map((m, i) => m - L[i]));
  assert.ok(L.length > 180 && gap <= 110, `${L.length} lamps, widest gap ${gap} m`); for (const q of S.roadKit.items) assert.ok(q.asset === 'mirante' || Math.abs(q.lat) >= 4, `${q.asset} at ${q.atM}`);
});
test('poured road and cast walls: this route only', () => {
  for (const [id, q] of Object.entries(ENGINE_ROUTES)) assert.equal(!!(q.castWalls || q.road?.poured), id === 'rastro', id);
  assert.ok(!/BF_/.test(castSkin({}, '', [.24, 1150]).after));
});
test('phones have the same evening', () => { assert.ok(!S.lighting.baked && S.rideLight.length === 4); assert.ok(S.rideLight.every((q, i, a) => q.toM > q.fromM && (!i || q.fromM >= a[i - 1].toM))); });
