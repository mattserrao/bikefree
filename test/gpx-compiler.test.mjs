// [gpx upload] The route compiler (js/compiler/) and the two doors it needs in the engine: engine switches from a scene, and a world handed over in memory.
// No built-in route may change: its ENGINE_ROUTES entry always wins, and no built-in scene carries the new fields.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { settingsOf, ownOf } from '../js/engine/defaults.js';
import { chooseRegion, biomeOf } from '../js/compiler/region.js';
import { cleanLine, roadHeights, packLine, unpackLine, roadRevision } from '../js/compiler/road.js';
import { fillPolygon, distanceTo, label } from '../js/compiler/raster.js';
import { roadKind } from '../js/compiler/survey.js';
import { findClimbs } from '../js/compiler/scene.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';

const scenes = readdirSync('routes/scenes').filter((f) => f.endsWith('.json') && !f.endsWith('-far.json')).map((f) => [f.slice(0, -5), JSON.parse(readFileSync(`routes/scenes/${f}`, 'utf8'))]).filter(([, s]) => s.format === 'bikefree-scene-1');
const table = JSON.parse(readFileSync('js/compiler/regions/table.json', 'utf8'));
const plain = (v) => JSON.stringify(v, (k, x) => (x instanceof RegExp ? 'RE:' + x : typeof x === 'function' ? 'FN:' + x : x));

test('no built-in scene carries the compiled route\'s fields', () => {
  for (const [id, s] of scenes) for (const k of ['engine', 'compiled']) assert.equal(s[k], undefined, `${id} has "${k}"`);
  for (const [id, s] of scenes) { assert.equal(s.farLand?.data, undefined, id); assert.equal(s.road?.country, undefined, id); }
});
test('settingsOf for every built-in route is what it was before scene.engine (the table first, then the defaults)', () => {
  // the rule as it stood on main (js/engine/defaults.js, v1.199.0), written out again
  const before = (id, scene) => { const own = ENGINE_ROUTES[id] || {}, street = !!scene?.road?.one; return { settle: true, ...(street ? {} : { seat: true, softVerge: 'fine', ...(own.roadOn || (scene?.roadStub?.lengthM ?? 4) < 4 ? {} : { roadPast: true }) }), ...own }; };
  assert.ok(scenes.length > 100);
  for (const [id, s] of scenes) { assert.equal(plain(settingsOf(id, s)), plain(before(id, s)), id); if (ENGINE_ROUTES[id]) assert.equal(ownOf(id, s), ENGINE_ROUTES[id]); else assert.deepEqual(ownOf(id, s), {}); }
  for (const id of Object.keys(ENGINE_ROUTES)) assert.equal(ownOf(id, { engine: { green: 9 } }), ENGINE_ROUTES[id], `${id}: the table wins over a scene`);
});
test('a route without a table entry takes its switches from its scene', () => {
  const scene = { engine: { green: .5, cardsM: 800 } }, all = settingsOf('route-123', scene);
  assert.equal(all.green, .5); assert.equal(all.cardsM, 800); assert.equal(all.settle, true); assert.equal(all.softVerge, 'fine');
  assert.deepEqual(ownOf('route-123', null), {});
});
test('the new fields are in the schema', () => { for (const k of ['engine', 'compiled']) assert.ok(SCENE_FIELDS[k], k); assert.ok(SCENE_FIELDS.farLand.keys.includes('data')); assert.ok(SCENE_FIELDS.road.keys.includes('country')); });

test('the region ladder always ends somewhere, and the three known answers get their own sets', () => {
  const at = (country, state, eleM, lat, lon) => chooseRegion(table, { country, state, eleM, lat, lon });
  assert.equal(at('FR', 'FR-PAC', 900, 44.17, 5.28).row.id, 'provence'); assert.equal(at('FR', 'FR-PAC', 900, 44.17, 5.28).level, 'own');
  assert.equal(at('GB', 'GB-ENG', 250, 54.4, -3.2).row.id, 'lakeland');
  assert.equal(at('IT', 'IT-72', 100, 40.63, 14.6).row.id, 'campania');
  assert.equal(at('NL', 'NL-UT', 0, 52, 4.8).level, 'family');
  for (const c of ['DE', 'US', 'TR', 'IN', 'KR', 'ID', 'MX', 'ZZ', '']) { const p = at(c, '', 200, 40, 10); assert.ok(p.row, `${c}: a row`); assert.ok(['own', 'family', 'floor'].includes(p.level)); }
  for (const r of table.rows) assert.ok(JSON.parse(readFileSync(`js/compiler/regions/${r.id}.json`, 'utf8')).scene.packs.length, r.id);
  assert.equal(biomeOf({ lat: 64, country: 'IS' }), 'boreal'); assert.equal(biomeOf({ lat: 29, lon: -103, country: 'US', state: 'US-TX' }), 'desert'); assert.equal(biomeOf({ lat: -8.5, country: 'ID' }), 'tropical');
});
test('a region row plants only trees its packs hold (phones draw the packs\' own)', async () => {
  const { PACK_META } = await import('../js/world/toolbox/packs/meta.js');
  for (const r of table.rows) {
    const b = JSON.parse(readFileSync(`js/compiler/regions/${r.id}.json`, 'utf8')), have = new Set(b.scene.packs.flatMap((p) => (PACK_META[p] || Object.values(PACK_META).find((q) => (q.aliases || []).includes(p)))?.models?.trees || []));
    const z = b.scene.vegetation?.zones || {}, names = [...(z.bands || []).flatMap((x) => [...Object.keys(x.mix || {}), ...Object.keys(x.wet || {})]), ...['town', 'broadleaf', 'conifer', 'alpine'].flatMap((k) => Object.keys(z[k] || {}))];
    for (const n of names) assert.ok(have.has(n) || have.has(n + '0'), `${r.id}: ${n}`);
    assert.equal(plain(b).includes('"fromM"'), false, `${r.id}: a base scene holds no metres`);
  }
});

test('the road: cleaned, packed and unpacked without loss, heights level over a bridge', () => {
  const pts = Array.from({ length: 400 }, (_, i) => ({ lat: 45 + i * 9e-5, lon: 7 + Math.sin(i / 30) * 4e-4, time: 'x' })), line = cleanLine(pts);
  assert.ok(line.length > 300); assert.throws(() => cleanLine(pts.slice(0, 50)), /shorter than 1 km/); assert.throws(() => cleanLine([...pts.slice(0, 200), { lat: 45.5, lon: 7 }, ...pts.slice(200)]), /jumps/);
  const raw = Float32Array.from(line, (_, i) => 500 + i * .4 - (i > 100 && i < 110 ? 30 : 0)), tags = line.map((_, i) => (i > 99 && i < 111 ? { bridge: 'yes' } : null)), ele = roadHeights(raw, tags);
  assert.ok(Math.abs(ele[105] - (500 + 105 * .4)) < 1.5, 'the bridge is carried level over the gorge');
  for (let i = 1; i < ele.length; i++) assert.ok(Math.abs(ele[i] - ele[i - 1]) <= 2.001);
  const p = packLine(line, ele), u = unpackLine(p);
  assert.equal(u.line.length, line.length); for (let i = 0; i < line.length; i += 37) { assert.ok(Math.abs(u.line[i][0] - line[i][0]) < 1e-6); assert.ok(Math.abs(u.ele[i] - ele[i]) <= .051); }
  assert.match(roadRevision(p), /^r1-[0-9a-f]{8}$/); assert.equal(roadRevision(p), roadRevision(packLine(u.line, u.ele)), 'the same metres, the same revision');
});
test('raster tools: fill, label, distance', () => {
  const g = new Uint8Array(100); fillPolygon(g, 10, 10, [[2, 2], [8, 2], [8, 8], [2, 8]], 1, [[[4, 4], [6, 4], [6, 6], [4, 6]]]);
  assert.equal(g[3 * 10 + 3], 1); assert.equal(g[5 * 10 + 5 - 1], 0, 'the hole'); assert.equal(g[0], 0);
  assert.equal(label(g, 10, 10).n, 1); const d = distanceTo(g, 10, 10); assert.equal(d[3 * 10 + 3], 0); assert.ok(Math.abs(d[0] - Math.hypot(2, 2)) < 1e-4);
});
test('road kinds from the map\'s tags, and climbs from the heights', () => {
  assert.equal(roadKind({ highway: 'cycleway' }), 'cyclepath'); assert.equal(roadKind({ highway: 'track' }), 'gravel'); assert.equal(roadKind({ highway: 'unclassified', surface: 'dirt' }), 'dirt');
  assert.equal(roadKind({ highway: 'primary', oneway: 'yes' }), 'dual'); assert.equal(roadKind({ highway: 'primary', oneway: 'yes', junction: 'roundabout' }), 'paved'); assert.equal(roadKind({ highway: 'tertiary', surface: 'asphalt' }), 'paved'); assert.equal(roadKind(null), 'unknown');
  const ele = Float32Array.from({ length: 600 }, (_, i) => (i < 100 ? 300 : i < 400 ? 300 + (i - 100) * .6 : 480)), c = findClimbs(ele);
  assert.equal(c.length, 1); assert.ok(Math.abs(c[0].fromM - 1000) < 300 && Math.abs(c[0].toM - 4000) < 300 && c[0].gainM > 150);
});
