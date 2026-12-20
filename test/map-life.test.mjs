// [11 Dec, the maps port] Moving moments on the maps other than Long Valley: the toolbox module lifted from Long Valley
// (life/moments.js), and every map's and scene's data (profile.moments, life.movers) built in node — kits from disk, so
// nothing throws at load and each piece is where its data says.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { along, polyline, lodAt, outAt, openCourse, Moments, BANDS } from '../js/world/toolbox/life/moments.js';
import { kitFilesFor, kitFileOf } from '../js/world/toolbox/life/map-life.js';
import { makeProjection } from '../js/world/toolbox/core/geo.js';

const R = (p) => new URL(`../${p}`, import.meta.url);
const json = (p) => JSON.parse(readFileSync(R(p), 'utf8'));
const GRAPH = ['pgh', 'cny', 'skan', 'outwest'], SCENES = ['alpedhuez', 'bigsur', 'goingtothesun', 'hetchhetchy', 'osnabrueck'];

// the kits from disk (kit-loader.js fetches them)
const realFetch = globalThis.fetch;
globalThis.fetch = async (u, ...a) => { const s = String(u); if (s.startsWith('file:')) { try { const b = readFileSync(new URL(s)); return new Response(b, { status: 200 }); } catch { return new Response('', { status: 404 }); } } return realFetch(u, ...a); };
const { loadKits } = await import('../js/world/toolbox/city/kit-loader.js');

test('moments: along a line, back and forth or round; LOD bands; the time of day', () => {
  assert.deepEqual(along(30, 100), { s: 30, dir: 1 }); assert.deepEqual(along(130, 100), { s: 70, dir: -1 }); assert.deepEqual(along(230, 100), { s: 30, dir: 1 });
  assert.deepEqual(along(130, 100, 'loop'), { s: 30, dir: 1 }); assert.deepEqual(along(-30, 100, 'loop'), { s: 70, dir: 1 });
  const L = polyline([{ x: 0, z: 0 }, { x: 100, z: 0 }, { x: 100, z: 50 }]);
  assert.equal(L.length, 150); const p = L.at(125); assert.ok(Math.abs(p.x - 100) < 1e-9 && Math.abs(p.z - 25) < 1e-9 && p.tz === 1);
  assert.deepEqual([10, 400, 2000, 9000].map((d) => lodAt(d, BANDS.ferry)), [0, 1, 2, -1]);
  assert.ok(outAt('morning', 'morning') && !outAt('morning', 'midday') && outAt('day', 'golden') && !outAt('day', 'night') && outAt('always', 'night'));
  // the most open water: a channel running east
  const c = openCourse((x, z) => Math.abs(z) < 60 && x > -10, { x: 0, z: 0 }, { maxM: 1000 });
  assert.ok(c.dx > .99 && c.run > 900, JSON.stringify(c));
});

test('every moment\'s kit exists, in the kit file map-life loads for it', async () => {
  const specs = [...GRAPH.flatMap((id) => json(`routes/cities/${id}.json`).profile.moments || []), ...SCENES.flatMap((id) => json(`routes/scenes/${id}.json`).life?.movers || [])];
  assert.ok(specs.length >= 20, `${specs.length} specs`);
  const files = kitFilesFor(specs), kits = await loadKits(files);
  for (const s of specs) for (const k of [s.kit, ...(s.kits || []), ...(s.items || []).map((i) => i[0])].filter(Boolean)) {
    assert.ok(kitFileOf(k), k);
    for (const lv of ['', '-lod1', '-lod2']) assert.ok(kits.get(k + lv), `${k}${lv} in ${kitFileOf(k)}`);
  }
  for (const f of files) assert.ok(readFileSync(R(f)).length < 2e6, `${f} under the 2 MB kit budget`);
  kits.dispose();
});

test('every map\'s and scene\'s moments build and move (open water everywhere), their LODs by distance', async () => {
  const kits = await loadKits(['models/life/boats.json', 'models/life/tow.json', 'models/life/air.json']);
  const make = (local) => new Moments({ group: new THREE.Group(), kits, material: new THREE.MeshBasicMaterial(), heightAt: () => 10, wet: () => true, waterY: () => 0, local, timeKey: () => 'morning' });
  for (const id of GRAPH) {
    const map = json(`routes/cities/${id}.json`), proj = makeProjection(map.origin.lat, map.origin.lon), M = make((a, o) => proj.toLocal(a, o));
    for (const s of map.profile.moments || []) assert.ok(M.add(s), `${id}: ${s.label || s.kind}`);
    const st = M.stats(); assert.ok(st.movers + st.flocks > 0, id);
    const cam = new THREE.Vector3(1e6, 0, 1e6);
    M.tick(0, cam); M.tick(60, cam);
    assert.ok(M.movers.every((o) => o.lv === -1), `${id}: all hidden far away`);
    const o = M.movers[0], p = o.group.position.clone(); M.tick(60.5, p.clone().add(new THREE.Vector3(0, 5, 0)));
    if (o.on) assert.equal(o.lv, 0, `${id}: LOD0 up close`);
    M.tick(120, cam); assert.ok(o.group.position.distanceTo(p) > 0 || o.kind === 'ferry', `${id}: it moves`);
    M.dispose();
  }
  for (const id of SCENES) {
    const sc = json(`routes/scenes/${id}.json`), proj = makeProjection(45, 6), M = make((a, o) => proj.toLocal(a, o));
    M._pt = (a) => (Array.isArray(a) ? proj.toLocal(a[0], a[1]) : { x: a.atM, z: (a.lateralM || 0) * (a.side || 1) });
    for (const s of sc.life?.movers || []) assert.ok(M.add(s), `${id}: ${s.label || s.kind}`);
    M.tick(0, new THREE.Vector3()); M.tick(5, new THREE.Vector3()); M.dispose();
  }
  kits.dispose();
});

test('Hetch Hetchy has life now; the maps keep their settings in their source configs', () => {
  const hh = json('routes/scenes/hetchhetchy.json');
  assert.equal(hh.life.kit, 'wildlife'); assert.ok(hh.life.deer.length && hh.life.ravens > 0 && hh.visitors.spots.length >= 2);
  for (const id of GRAPH) {
    const src = json(`tools/city/${id}.json`).profile, map = json(`routes/cities/${id}.json`).profile;
    for (const k of ['moments', 'soundscape']) assert.deepEqual(src[k], map[k], `${id}: profile.${k} the same in tools/city and routes/cities`);
  }
  assert.deepEqual(json('routes/cities/pgh.json').profile.roadLife.kinds, ['path']);
});
