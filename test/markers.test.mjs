// Climb km markers (js/markers.js, 11 Dec 2026, owner: "both" — the message as you pass a climb's km post): Long Valley's
// bornes read from its heroes file, the message's words, and the trigger — once per pass, at the closest point, only on
// the way up (toward the next marker up the climb; a lone marker by the road's height) — plus the setting's default.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { collectClimbMarkers, parseBorne, markerMessage, MarkerTracker } from '../js/markers.js';
import { DEFAULT_SETTINGS } from '../js/settings.js';

const R = 6371000, toRad = Math.PI / 180, LAT0 = 44.3, LON0 = -3.5;
const kx = R * toRad * Math.cos(LAT0 * toRad), ky = R * toRad;
const ll = (x, y) => ({ lat: LAT0 + y / ky, lon: LON0 + x / kx });
/** Markers every 1000 m along x (kmToTop from n down to 1: the top is toward +x). */
const climb = (n, title = 'PIC DES BRUMES') => Array.from({ length: n }, (_, i) => ({ id: `${title}|${n - i}`, ...ll(i * 1000, 0), title, kmToTop: n - i, gradePct: 8.2, altM: 1200 }));
/** Ride along x from x0 to x1 (y off the line), 2 m a tick; the markers passed. */
function ride(tr, x0, x1, { y = 4, ele = null } = {}) {
  const out = [], step = x1 > x0 ? 2 : -2;
  for (let x = x0; step > 0 ? x <= x1 : x >= x1; x += step) out.push(...tr.update({ ...ll(x, y), ele: ele ? ele(x) : null }));
  return out;
}

test('Long Valley\'s bornes: every climb\'s km markers from its heroes file, with their numbers', () => {
  const doc = JSON.parse(readFileSync(new URL('../routes/cities/longvalley-heroes.json', import.meta.url), 'utf8'));
  const signs = doc.landmarks.flatMap((l) => l.signs || []).filter((s) => s.kind === 'borne');
  const ms = collectClimbMarkers(doc);
  assert.ok(signs.length > 20);
  assert.equal(ms.length, signs.length);
  const forest = ms.filter((m) => m.title === 'CÔTE DE LA FORÊT');
  assert.deepEqual(forest.map((m) => m.kmToTop).sort(), [1, 2, 3, 4]);
  assert.equal(forest[0].altM, 392);
  assert.ok(ms.every((m) => Number.isFinite(m.lat) && Number.isFinite(m.gradePct) && m.kmToTop >= 0));
  assert.equal(new Set(ms.map((m) => m.id)).size, ms.length);
  // (any other map's own list, later)
  assert.equal(collectClimbMarkers({ markers: [{ lat: 1, lon: 2, title: 'COL', kmToTop: 2 }] }).length, 1);
  assert.deepEqual(collectClimbMarkers(null), []);
});

test('parseBorne and the message', () => {
  assert.deepEqual(parseBorne(['LE MUR', 'ALT. 910 M', 'SOMMET 3 KM', 'PENTE 7.4 %']), { title: 'LE MUR', kmToTop: 3, gradePct: 7.4, altM: 910 });
  assert.equal(parseBorne(['VILLAGE']), null);
  const m = { title: 'PIC DES BRUMES', kmToTop: 3, gradePct: 8.2 };
  assert.equal(markerMessage(m), 'PIC DES BRUMES · 3 km to the top · 8.2 %');
  assert.equal(markerMessage(m, { imperial: true }), 'PIC DES BRUMES · 3 km (1.9 mi) to the top · 8.2 %');
  assert.equal(markerMessage({ title: 'COL DU HAUT-COL', kmToTop: 0, gradePct: 6.5, altM: 1120 }), 'COL DU HAUT-COL · the top · 1120 m');
  assert.equal(DEFAULT_SETTINGS.kmMarkers, true);
});

test('riding up: each marker once, in order, at the pass; riding down: none', () => {
  const tr = new MarkerTracker(climb(4));
  const up = ride(tr, -200, 3200);
  assert.deepEqual(up.map((m) => m.kmToTop), [4, 3, 2, 1]);
  tr.reset();
  assert.deepEqual(ride(tr, 3200, -200).map((m) => m.kmToTop), [], 'downhill: no message');
});

test('once per pass: stopping or dawdling at a marker says it once; a second time up says it again', () => {
  const tr = new MarkerTracker(climb(2));
  const out = ride(tr, -100, 10);
  for (let k = 0; k < 40; k++) out.push(...tr.update({ ...ll(10 + (k % 3), 4) }));   // (wobbling about just past it)
  out.push(...ride(tr, 12, 200));
  assert.deepEqual(out.map((m) => m.kmToTop), [2]);
  ride(tr, 200, -200);   // (back down)
  assert.deepEqual(ride(tr, -200, 200).map((m) => m.kmToTop), [2], 'a new pass');
});

test('a lone marker: up by the road\'s height; a passing car-park detour off the road doesn\'t count', () => {
  const lone = [{ id: 'x', ...ll(0, 0), title: 'COL', kmToTop: 1, gradePct: 6 }];
  assert.equal(ride(new MarkerTracker(lone), -100, 100, { ele: (x) => 500 + x * 0.06 }).length, 1);
  assert.equal(ride(new MarkerTracker(lone), -100, 100, { ele: (x) => 500 - x * 0.06 }).length, 0);
  assert.equal(ride(new MarkerTracker(lone), -100, 100, { y: 80 }).length, 0, 'never within reach');
});
