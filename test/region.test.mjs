// The country's road (route polish 3, 17 Dec 2026): every country route has one, with its own lines; edge lines in towns only.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { REGIONS, countryKey, roadRegion, townStretches } from '../js/world/toolbox/region.js';
import { frenchMarkings } from '../js/world/toolbox/materials/road-surface.js';

const IDS = Object.keys(JSON.parse(readFileSync(new URL('../tools/polish/spots.json', import.meta.url))));
const scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url)));

test('every country route knows its country (Osnabrück and the free-ride maps keep their own roads)', () => {
  for (const id of IDS) { const k = countryKey(scene(id)); if (id === 'osnabrueck') assert.equal(k, null); else assert.ok(REGIONS[k], id); }
  assert.equal(countryKey(scene('pittsburgh')), null);
  assert.equal(countryKey(scene('trollstigen')), 'norway'); assert.equal(countryKey(scene('silverton')), 'australia'); assert.equal(countryKey(scene('bigsur')), 'usa');
});

test('edge lines in towns only, the middle line everywhere', () => {
  const n = 600, route = { dist: Array.from({ length: n }, (_, i) => i * 10) }, index = { xs: route.dist, zs: new Array(n).fill(0), nearest: (x, z, r) => (Math.abs(z) < r ? { i: Math.round(x / 10), d: Math.abs(z) } : null) };
  const buildings = Array.from({ length: 40 }, (_, k) => ({ x: 2000 + k * 12, z: k % 2 ? 20 : -20, r: 8 }));
  const towns = townStretches(route, index, { buildings }); assert.equal(towns.length, 1); assert.ok(Math.abs(towns[0][0] - 1950) < 120 && Math.abs(towns[0][1] - 2500) < 150, towns.join());
  const m = frenchMarkings({ surface: 'worn' }, route, index, { region: roadRegion(scene('silverton')), towns }), d = m.texture.image.data, at = (s) => [d[Math.floor(s / 2) * 4], d[Math.floor(s / 2) * 4 + 1]];
  assert.ok(at(1000)[0] > 0 && at(1000)[1] === 0, 'open country: the middle line alone'); assert.ok(at(2200)[0] > 0 && at(2200)[1] > 0, 'the town: edges too');
});
