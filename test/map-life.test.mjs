// [11 Dec, the maps port] Moving moments and soundscapes on the maps other than Long Valley: the toolbox modules lifted
// from Long Valley (life/moments.js, core/soundscape.js), their sources (life/sound-sources.js), and every map's and
// scene's data (profile.moments / profile.soundscape, life.movers / sound) built in node — kits from disk, no Web Audio
// (the mixer stays silent), so nothing throws at load and each piece is where its data says.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { along, polyline, lodAt, outAt, openCourse, Moments, BANDS } from '../js/world/toolbox/life/moments.js';
import { SourceGrid, Soundscape, loopsFor, gridKinds, LOOPS, SHOT, BASE_LOOPS } from '../js/world/toolbox/core/soundscape.js';
import { buildGraphSources, buildSceneSources, addSource, KIND_R } from '../js/world/toolbox/life/sound-sources.js';
import { kitFilesFor, kitFileOf } from '../js/world/toolbox/life/map-life.js';
import { makeProjection } from '../js/world/toolbox/core/geo.js';

const R = (p) => new URL(`../${p}`, import.meta.url);
const json = (p) => JSON.parse(readFileSync(R(p), 'utf8'));
const GRAPH = ['pgh', 'cny', 'skan', 'nyc', 'outwest'], SCENES = ['alpedhuez', 'bigsur', 'goingtothesun', 'hetchhetchy', 'osnabrueck'];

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

test('soundscape: loops for the kinds present; silent and cheap without Web Audio', () => {
  for (const k of [...BASE_LOOPS, 'traffic', 'crowd', 'falls']) assert.ok(LOOPS[k], k);
  for (const k of ['horn', 'raven', 'duck', 'sealion', 'spout', 'train', 'pa', 'cheer', 'moo', 'coyote', 'busker', 'bell', 'cowbell']) assert.ok(SHOT[k], k);
  const g = new SourceGrid(); g.add('traffic', 0, 0, 200); g.add('vines', 50, 0, 100); g.add('horn', 0, 0, 900);
  assert.deepEqual(loopsFor(gridKinds(g)).sort(), ['cicadas', 'crickets', 'traffic', 'wind']);
  const S = new Soundscape({ grid: g, loops: loopsFor(gridKinds(g)) }), cam = new THREE.PerspectiveCamera(); cam.updateMatrixWorld();
  for (let t = 0; t < 3; t += .1) S.tick(t, cam);
  S.dispose();
  // a source by route metre, on its side
  const g2 = new SourceGrid(), frameAt = (m) => ({ x: 0, z: -m, fx: 0, fz: -1 });   // (north: −z)
  addSource(g2, { kind: 'bell', atM: 100, side: 1, lateralM: 50 }, { local: null, frameAt, total: 1000 });
  const b = g2.hear(50, -100).bell; assert.ok(b.l > .99 && b.x === 50, 'side +1 is the right: east, riding north');
});

test('the graph maps\' soundscapes: their sources where they should be', () => {
  for (const id of GRAPH) {
    const map = json(`routes/cities/${id}.json`), heroes = json(`routes/cities/${id}-heroes.json`), cfg = map.profile.soundscape;
    assert.ok(cfg, `${id}: profile.soundscape`);
    const proj = makeProjection(map.origin.lat, map.origin.lon), local = (a, o) => proj.toLocal(a, o);
    const g = new SourceGrid(), n = buildGraphSources(g, { cfg, local, json: heroes, edges: [] });
    assert.ok(n > 5, `${id}: ${n} sources`);
    const kinds = gridKinds(g);
    const want = { pgh: ['lap', 'horn', 'birds', 'bell', 'ding'], cny: ['lap', 'ducks', 'bell'], skan: ['lap', 'bell', 'ducks'], nyc: ['traffic', 'busker', 'ducks', 'fountain'], outwest: ['cattle', 'ravens'] }[id];
    for (const k of want) assert.ok(kinds.has(k), `${id}: ${k}`);
  }
  // PGH's Gateway Clipper berth and the Mon: the river's lap heard at the Point
  const map = json('routes/cities/pgh.json'), proj = makeProjection(map.origin.lat, map.origin.lon), g = new SourceGrid();
  buildGraphSources(g, { cfg: map.profile.soundscape, local: (a, o) => proj.toLocal(a, o), json: json('routes/cities/pgh-heroes.json') });
  const q = proj.toLocal(40.4372, -80.0080); assert.ok(g.hear(q.x, q.z).lap?.l > .1, 'the Mon by Station Square');
});

test('the scenes\' soundscapes: from their blocks and their sound data', () => {
  for (const id of SCENES) {
    const sc = json(`routes/scenes/${id}.json`), g = new SourceGrid();
    const frameAt = (m) => ({ x: m * .7, z: -m * .7, fx: .7071, fz: -.7071 });   // (a straight stand-in route)
    const proj = makeProjection(sc.origin?.lat ?? 45, sc.origin?.lon ?? 6);
    const n = buildSceneSources(g, { cfg: sc.sound, scene: sc, local: (a, o) => proj.toLocal(a, o), frameAt, total: 30000 });
    const k = gridKinds(g);
    assert.ok(n > 3, `${id}: ${n}`);
    const want = { alpedhuez: ['cowbells', 'sheep', 'bell', 'crowd', 'pa', 'windy'], bigsur: ['surf', 'sealions', 'whales', 'windy', 'cattle'], goingtothesun: ['falls', 'sluice', 'windy', 'woods'], hetchhetchy: ['falls', 'lap'], osnabrueck: ['bell', 'train', 'crowd', 'pa', 'ducks'] }[id];
    for (const w of want) assert.ok(k.has(w), `${id}: ${w} (${[...k]})`);
  }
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
  assert.ok(KIND_R.horn > KIND_R.lap);
});
