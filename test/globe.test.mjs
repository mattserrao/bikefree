// The menu's globe ([globe, 16 Dec 2026]; js/globe/, js/app/globe-menu.js): its sums, its shapes file, and that every region
// and tour the menu lists has a place on it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { xyz, toLatLon, lonTo, spread, inRings, trace, gradeColour, onIsle, ISLE, AREAS, CONTINENTS, continentOf } from '../js/globe/geo.js';
import { TOURS } from '../js/race/tours.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url));
const b = gunzipSync(read('routes/globe/shapes.bin.gz')), n = b.readUInt32LE(0), head = JSON.parse(b.subarray(4, 4 + n));
const ll = new Int16Array(new Uint8Array(b.subarray(4 + n, 4 + n + head.nv * 4)).buffer), deg = Float32Array.from(ll, (v, i) => (v / 32767) * (i % 2 ? 90 : 360));
const inside = (k, la, lo) => inRings(head.parts[k], deg, la, lo);

test('degrees to the globe and back; the short way round; a region\'s middle and reach', () => {
  for (const [la, lo] of [[0, 0], [43.3, 11.4], [-20.3, -66.9], [35.5, 138.8]]) { const [x, y, z] = xyz(la, lo), q = toLatLon({ x, y, z }); assert.ok(Math.abs(q[0] - la) < 1e-6 && Math.abs(q[1] - lo) < 1e-6); }
  assert.equal(lonTo(170, -170), 190); assert.equal(lonTo(-170, 170), -190); assert.equal(lonTo(370, 5), 365);
  const s = spread([[0, 179], [0, -179]]);
  assert.ok(Math.abs(Math.abs(s.at[1]) - 180) < 1e-6 && Math.abs(s.deg - 1) < 1e-6, 'across the date line');
});

test('the shapes file: every part whole, and each region\'s routes stand on its own country', () => {
  assert.equal(b.length, 4 + n + head.nv * 4 + head.nb * 4 + head.ni * 4);
  const parks = JSON.parse(read('routes/parks/index.json')).filter((r) => !r.retired);
  const where = [['paine', 'patagonia'], ['ushuaia', 'patagonia'], ['goingtothesun', 'us'], ['ventoux', 'france'], ['siena', 'italy'], ['angliru', 'spain'], ['fuji', 'japan'], ['km18', 'colombia'], ['uyuni', 'andes'], ['machupicchu', 'andes'], ['meteora', 'greece'], ['athens', 'greece'], ['aoraki', 'nz'], ['milford', 'nz'], ['trollstigen', 'norway'], ['dalsnibba', 'norway'], ['furka', 'alps'], ['glockner', 'alps'], ['capepoint', 'safrica'], ['swartberg', 'safrica'], ['sydney', 'australia'], ['silverton', 'australia'], ['chicamocha', 'colombia'], ['letras', 'colombia'], ['merzouga', 'morocco'], ['marrakech', 'morocco'], ['stelvio', 'italy'], ['haleakala', 'hawaii'], ['wuling', 'taiwan'], ['snaefell', 'mannin']];
  for (const [id, k] of where) { const p = parks.find((r) => r.id === id).outline[0]; assert.ok(inside(k, ...p), `${id} in ${k}`); for (const o of ['france', 'italy', 'spain', 'japan', 'greece', 'nz', 'norway']) if (o !== k) assert.ok(!inside(o, ...p), `${id} not in ${o}`); }
});

test('the home island is in the open sea, and its areas are on it', () => {
  for (const [du, dv] of [[0, 0], [1, 0], [0, 1], [1, 1], [0.5, 0.5]]) for (const k of Object.keys(head.parts)) assert.ok(!inside(k, ...onIsle(du, dv)), `${k} at ${du},${dv}`);
  for (const a of Object.values(AREAS)) { const [la, lo] = onIsle(...a); assert.ok(Math.abs(la - ISLE.lat) < ISLE.h / 2 && Math.abs(lo - ISLE.lon) < ISLE.w / 2); }
  const groups = JSON.parse(read('routes/cities/graph-cities.json')).find((c) => c.id === 'longvalley').groups;
  assert.deepEqual(groups.map((g) => g.name).sort(), Object.keys(AREAS).sort(), 'an area added to the map needs its spot (js/globe/geo.js AREAS)');
});

test('every tour\'s region is one the menu names, with a plate on the globe (or the home island)', () => {
  const names = Object.fromEntries([...read('js/app/route-browser.js').toString().match(/REGION_NAMES = \{([^}]+)\}/)[1].matchAll(/(\w+): '([^']+)'/g)].map((m) => [m[2], m[1]]));
  for (const t of TOURS) { const k = names[t.region]; assert.ok(k, t.region); assert.ok(k === 'brumes' || k === 'classics' || head.parts[k], `${k}: add its country to tools/globe/build_shapes.mjs`); }
});

test('a route\'s ribbon: one lap or the way out, evenly sampled; its colour the gradient', () => {
  const N = 1001, r = { lat: Float64Array.from({ length: N }, (_, i) => 45 + i * 9e-5), lon: new Float64Array(N), ele: Float64Array.from({ length: N }, (_, i) => i), total: 10000 };
  const t = trace(r); assert.equal(t.length, 161); assert.equal(t[160][2], 1000);
  assert.equal(trace({ ...r, turnS: 5000 })[160][2], 500); assert.equal(trace({ lat: [1] }), null);
  assert.equal(gradeColour(t, 80), '#dc4437', '10 %');
});

// [globe declutter, 22 Dec 2026]
test('every region with a plate is in one continent, and the continents name no other', () => {
  const names = [...read('js/app/route-browser.js').toString().match(/REGION_NAMES = \{([^}]+)\}/)[1].matchAll(/(\w+): '/g)].map((m) => m[1]);
  const listed = Object.values(CONTINENTS).flatMap((c) => c.regions), menu = names.filter((k) => !['classics', 'brumes', 'other', 'mine'].includes(k));
  assert.deepEqual([...listed].sort(), [...menu].sort(), 'a new region goes in a continent (js/globe/geo.js CONTINENTS)');
  assert.equal(new Set(listed).size, listed.length);
  for (const k of listed) assert.ok(head.parts[k], k);
  assert.equal(continentOf('hawaii'), 'oceania', 'the owner\'s choice'); assert.equal(continentOf('brumes'), null);
});
