// The Butte Valley route, the second on the old Out West map's country. [grid replacements, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { TOUR_BY_ID } from '../js/race/tours.js';
import { RedRock } from '../js/world/toolbox/landscape/red-rock.js';
import * as THREE from '../vendor/three.js';

const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/buttevalley.json')), D = JSON.parse(text(S.redRock.file)), of = (m) => D.landmarks.find((l) => l.model === m);
const toLocal = (la, lo) => ({ x: (lo + 112.46) * 88800, z: -(la - 37.04) * 111320 }), P = [...text('routes/parks/buttevalley.gpx').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"/g)].map((m) => toLocal(+m[1], +m[2]));

test('no butte or its rubble slope reaches the road', () => {
  assert.equal(of('ow_buttes').buttes.length, 6);
  for (const b of of('ow_buttes').buttes) {
    const g = new THREE.Group(), R = new RedRock(g, { heightAt: () => 0, toLocal, wayDist: (x, z, r) => r }); R.build([{ model: 'ow_buttes', buttes: [b] }]); let near = 1e9;
    g.traverse((o) => { if (!o.isMesh) return; const a = o.geometry.attributes.position; for (let i = 0; i < a.count; i += 2) for (let k = 0; k < P.length; k += 4) near = Math.min(near, Math.hypot(P[k].x - a.getX(i), P[k].z - a.getZ(i))); }); R.dispose();
    assert.ok(near > 20, `${b.name}: ${near.toFixed(0)} m`);
  }
});
test('the canyon walls end well off the road', () => {
  for (const c of of('ow_landforms').cliffs) { assert.equal(c.path.length, c.back.length); assert.equal(c.path.length, c.base.length); for (const p of c.path) { const q = toLocal(...p); assert.ok(Math.min(...P.map((r) => Math.hypot(r.x - q.x, r.z - q.z))) > 120); } }
});
test('the movie street stands on both sides of the last stretch; its church, tower and wagon keep off the road', () => {
  const st = S.oldTown.stretches.at(-1), end = (P.length - 1) * 10, F = of('ow_frontier'); assert.ok(st.fromM > end - 260 && st.toM < end - 20); assert.ok(F.drive); for (const k of ['church', 'tower', 'wagon']) assert.ok(Math.abs(F[k][1]) >= 9, k);
});
test('gravel in the valley, tarmac before and after', () => {
  const at = (m) => S.road.zones.find((z) => m >= z.fromM && m < z.toM)?.surface; assert.notEqual(at(5000), 'gravel'); for (const m of [7500, 9700, 12500, 16000]) assert.equal(at(m), 'gravel'); assert.notEqual(at(18000), 'gravel');
});
test('its segments, tour and picture are there', () => {
  assert.equal(S.terrainBuild.given, true); assert.ok(existsSync(new URL('../routes/places/buttevalley.webp', import.meta.url)));
  assert.deepEqual(JSON.parse(text('routes/cities/buttevalley-segments.json')).segments.map((s) => s.name).sort(), ['Movie street', 'Totem Spire']);
  assert.ok(TOUR_BY_ID['canyon-country'].stages.some((s) => s.item === 'builtin-park-buttevalley'));
});
