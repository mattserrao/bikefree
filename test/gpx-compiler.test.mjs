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

// ---- stage 4: the everyday parts
test('everyday parts: a median, a bike path, an underpass, a level crossing and a marsh build, stay off the road and are in the schema', async () => {
  const THREE = await import('../vendor/three.js'), T = '../js/world/toolbox/';
  const { Median, medianPlan } = await import(T + 'roadside/median.js'), { BikePath, bikePathPlan } = await import(T + 'roadside/bike-path.js'), { Underpasses, underpassBox } = await import(T + 'structures/underpass.js'), { LevelCrossings } = await import(T + 'structures/level-crossing.js'), { Wetland, wetlandPlan } = await import(T + 'landscape/wetland.js');
  const frameAt = (s) => ({ x: s, z: Math.sin(s / 200) * 30, y: 100 + s * .01, fx: 1, fz: 0 }), heightAt = (x, z) => 99 + x * .01 - Math.abs(z) * .02, o = { frameAt, heightAt }, g = new THREE.Group();
  const finite = (m) => { for (const v of m.geometry.attributes.position.array) if (!Number.isFinite(v)) return false; return m.geometry.index.count > 0; };
  for (const k of ['median', 'bikePath', 'underpasses', 'levelCrossings', 'wetland']) assert.ok(SCENE_FIELDS[k], k); assert.ok(SCENE_FIELDS.homes.keys.includes('halls'));
  const rows = medianPlan({ fromM: 100, toM: 700, side: 'left', edgeM: 3.5 }, frameAt); assert.equal(rows[0].k, 0, 'it grows from nothing'); assert.ok(rows.every((r) => Math.abs(r.a0) >= 3.5 && Math.abs(r.a1) >= Math.abs(r.a0) && Math.abs(r.a2) >= Math.abs(r.a1)), 'never nearer than the road\'s edge');
  const M = new Median(g, [{ fromM: 100, toM: 700, side: 'right', kind: 'barrier' }], o); assert.ok(finite(M.ground) && finite(M.kerbs)); assert.deepEqual(M.laid, [M.ground]); M.dispose();
  const plan = bikePathPlan({ spans: [{ fromM: 0, toM: 3000, widthM: 3 }], gatesAt: [800, 5000], benchM: 900 }); assert.equal(plan.filter((q) => q.kind === 'bollard').length, 2, 'a gate off the path gets none'); assert.ok(plan.filter((q) => q.kind !== 'bollard').every((q) => Math.abs(q.lat) >= 2.8), 'signs, stones and benches stand clear of the path');
  const B = new BikePath(g, { spans: [{ fromM: 0, toM: 3000 }], gatesAt: [800] }, o); assert.ok(finite(B.mesh)); B.dispose();
  assert.deepEqual(underpassBox({ kind: 'rail' }), { openM: 11, clearM: 4.9, widthM: 6 }); const U = new Underpasses(g, [{ atM: 500, kind: 'rail', angleDeg: 20 }, { atM: 900 }], o); assert.ok(finite(U.mesh));
  { const P = U.mesh.geometry.attributes.position, f = frameAt(900); let low = Infinity; for (let i = 0; i < P.count; i++) if (Math.abs(P.getX(i) - f.x) < 4 && Math.abs(P.getZ(i) - f.z) < 3.4 && P.getY(i) > f.y + .5) low = Math.min(low, P.getY(i) - f.y); assert.ok(low >= 4.8, `nothing hangs lower than the headroom over the road (${low})`); } U.dispose();
  const L = new LevelCrossings(g, [{ atM: 700, tracks: 2 }], o); assert.ok(finite(L.bed) && finite(L.mesh));
  { const P = L.mesh.geometry.attributes.position, f = frameAt(700); for (let i = 0; i < P.count; i++) if (Math.abs(P.getZ(i) - f.z) < 3.3 && Math.abs(P.getX(i) - f.x) < 4) assert.ok(P.getY(i) - frameAt(P.getX(i)).y < .09, 'nothing stands up within the road'); } L.dispose();
  const wp = wetlandPlan({ spans: [{ fromM: 0, toM: 1000, side: 'both', offM: [9, 90] }] }); assert.ok(wp.pools.length > 50 && wp.clumps.length > 1000); assert.ok([...wp.pools, ...wp.clumps].every((q) => Math.abs(q.lat) >= 9), 'all of it beyond the verge'); assert.deepEqual(wetlandPlan({ spans: [{ fromM: 0, toM: 1000 }], seed: 3 }), wetlandPlan({ spans: [{ fromM: 0, toM: 1000 }], seed: 3 }), 'the same marsh each time');
  const W = new Wetland(g, { spans: [{ fromM: 0, toM: 300, side: 'left' }] }, o); assert.ok(finite(W.water) && finite(W.reeds)); W.dispose();
});
test('the compiler\'s checks see the everyday parts', async () => {
  const { checkWorld } = await import('../js/compiler/checks.js');
  const line = Array.from({ length: 300 }, (_, i) => [45 + i * 9e-5, 7]), ele = new Float32Array(300).fill(100), base = { road: { zones: [{ fromM: 0, toM: 2990, pavedM: 7 }] }, place: [], boards: [] };
  const run = (more) => checkWorld({ line, ele, scene: { ...base, ...more }, places: { buildings: [], landcover: { h: new Uint8Array(4) } }, grid: { coarse: { h: new Uint8Array(4) }, fine: { h: new Uint8Array(4) } }, heightAt: () => 100, lakeAt: () => 0 });
  assert.equal(run({}).ok, true);
  assert.match(run({ median: [{ fromM: 500, toM: 900, edgeM: 2.5 }] }).fails.join(), /median/); assert.equal(run({ median: [{ fromM: 500, toM: 900, edgeM: 3.65 }] }).ok, true);
  assert.match(run({ underpasses: [{ atM: 700, clearM: 3 }] }).fails.join(), /too low/); assert.match(run({ underpasses: [{ atM: 700, openM: 6 }] }).fails.join(), /narrower/);
  assert.match(run({ levelCrossings: [{ atM: 5 }] }).fails.join(), /level crossing/); assert.match(run({ bikePath: { spans: [{ fromM: 100, toM: 9000 }] } }).fails.join(), /bike path/); assert.match(run({ wetland: { spans: [{ fromM: 0, toM: 500, offM: [3, 60] }] } }).fails.join(), /wetland/);
  assert.equal(run({ median: [{ fromM: 500, toM: 900 }], underpasses: [{ atM: 700 }] }).numbers.parts.median, 1);
});
test('the floor: a plain house set for every biome, and the everyday kit', async () => {
  const { HOME_SETS, homeModels, setKits, setKeys } = await import('../js/world/toolbox/city/homes.js');
  for (const [biome, id] of Object.entries(table.floor)) { const row = table.rows.find((r) => r.id === id); assert.ok(row && row.floor === biome, `${biome}: ${id}`); const S = HOME_SETS[row.set]; assert.ok(S, row.set); for (const c of ['house', 'row', 'out', 'centre']) assert.ok(homeModels(S.key, c).length, `${row.set}: ${c}`); assert.ok(homeModels(S.key, 'out').some((m) => m.role === 'garage')); }
  assert.ok(homeModels('ev').filter((m) => m.role === 'hall').length >= 4); assert.ok(!Object.values(HOME_SETS).some((S) => S.key === 'ev'), 'a shared kit, not a region');
  const S = HOME_SETS.plain; assert.ok(!setKits(S).some((k) => /homes-ev/.test(k)), 'not loaded unless a scene asks'); assert.ok(setKits(S, { halls: true }).some((k) => /homes-ev/.test(k))); assert.deepEqual(setKeys(S, { halls: true }).slice(-1), ['ev']);
});

// ---- stage 7: sharing (the switch is off; nothing is applied to the live project) ----
test('sharing: off by default, and makes no request while off', async () => {
  const { shareOn, createShare } = await import('../js/compiler/share.js');
  assert.equal(shareOn(), false);
  let calls = 0; const svc = createShare({ url: 'https://x.supabase.co', anonKey: 'k', getAccessToken: async () => 't', fetch: async () => { calls++; return { ok: true, text: async () => '[]' }; } });
  await assert.rejects(() => svc.mine(), /not switched on/); assert.equal(calls, 0);
});
test('sharing: the privacy trim cuts both ends, keeps nothing but the road, and gives the road a new number', async () => {
  const { privacyTrim } = await import('../js/compiler/share.js'), { packLine, unpackLine, roadRevision } = await import('../js/compiler/road.js');
  const line = Array.from({ length: 500 }, (_, i) => [+(44 + i * 9e-5).toFixed(6), 5.1]), ele = Float32Array.from(line, (_, i) => 100 + i * .2), packed = packLine(line, ele);
  const recipe = { v: 1, roadV: 1, worldV: 1, name: 'Home loop', line: packed, seed: 7, choices: { dress: true, trimStartM: 0 }, revision: roadRevision(packed), device: 'x', email: 'a@b.c' };
  const t = privacyTrim(recipe, { startM: 300, endM: 200 }), u = unpackLine(t.recipe.line);
  assert.equal(u.line.length, 450); assert.deepEqual(t.trimmedM, [300, 200]);
  assert.deepEqual(u.line[0], line[30]); assert.deepEqual(u.line[449], line[479]);
  assert.deepEqual(Object.keys(t.recipe).sort(), ['choices', 'line', 'name', 'revision', 'roadV', 'seed', 'v', 'worldV']);
  assert.notEqual(t.recipe.revision, recipe.revision); assert.equal(t.recipe.revision, roadRevision(t.recipe.line));
  assert.throws(() => privacyTrim(recipe, { startM: 3000, endM: 3000 }), /too short/);
});
test('sharing: on → owner writes one row, a friend reads by link through the one door, a damaged row is refused', async () => {
  const { createShare, linkId, shareLink, itemOf, roomRevision } = await import('../js/compiler/share.js'), { packLine, roadRevision, toGpx } = await import('../js/compiler/road.js');
  globalThis.BIKEFREE_GPX_SHARE = true;
  try {
    const line = Array.from({ length: 400 }, (_, i) => [+(50 + i * 9e-5).toFixed(6), 7]), packed = packLine(line, Float32Array.from(line, () => 90));
    const recipe = { v: 1, roadV: 1, worldV: 1, name: 'Mosel', line: packed, seed: 3, choices: {}, revision: roadRevision(packed) };
    const id = '0b8f2c1e-5a44-4c1d-9b1a-3f6f0d2e7a90', seen = []; let row = null;
    const fetch = async (url, o) => { seen.push({ url, o }); if (o.method === 'POST' && url.endsWith('/shared_routes')) { row = { id, ...JSON.parse(o.body) }; return { ok: true, text: async () => JSON.stringify([row]) }; } return { ok: true, text: async () => JSON.stringify([{ id, name: row.name, recipe: row.recipe, road_rev: row.road_rev, km: row.km, place: null }]) }; };
    const svc = createShare({ url: 'https://x.supabase.co/', anonKey: 'anon', getAccessToken: async () => 'jwt', fetch });
    const s = await svc.share(recipe, { trim: { startM: 100, endM: 100 } });
    assert.equal(s.id, id); assert.equal(linkId(new URL(shareLink(id, 'https://bike.free/')).search), id); assert.equal(linkId('?route=1 or 1=1'), null);
    assert.equal(seen[0].o.headers.Authorization, 'Bearer jwt'); assert.ok(!('owner' in row), 'the owner is the database\'s to set');
    assert.match(row.road_rev, /^r[0-9]+-[0-9a-f]{8}$/); assert.equal(row.km, 3.79);
    const got = await svc.open(id); assert.ok(seen[1].url.endsWith('/rest/v1/rpc/shared_route')); assert.equal(got.road_rev, row.road_rev);
    const it = itemOf(got, toGpx); assert.match(it.id, /^route-s[0-9a-f]{12}$/); assert.ok(it.text.includes('<trkpt')); assert.equal(it.sharedFrom, id);
    assert.equal(roomRevision({ scene: { compiled: { revision: got.road_rev } } }), row.road_rev); assert.equal(roomRevision({ scene: {} }), null);
    row.road_rev = 'r1-00000000'; await assert.rejects(() => svc.open(id), /damaged/);
    await assert.rejects(() => createShare({ url: 'u', anonKey: 'a', getAccessToken: async () => null, fetch }).mine(), /Sign in/);
  } finally { delete globalThis.BIKEFREE_GPX_SHARE; }
});
test('sharing: the SQL keeps a rider to their own rows and gives nothing to anon', async () => {
  const sql = (await import('node:fs')).readFileSync(new URL('../supabase/gpx-routes.sql', import.meta.url), 'utf8');
  assert.match(sql, /enable row level security/); assert.match(sql, /using \(owner = \(select auth\.uid\(\)\)\) with check \(owner = \(select auth\.uid\(\)\)\)/);
  assert.match(sql, /revoke all on public\.shared_routes from anon/); assert.match(sql, /revoke all on function public\.shared_route\(uuid\) from public, anon/);
  assert.ok(!/to anon|to public/.test(sql.replace(/--.*/g, '').replace(/revoke[^;]*;/g, '')), 'no grant to anon or public');
  assert.equal((sql.match(/security definer/g) || []).length, (sql.match(/security definer set search_path = ''/g) || []).length, 'every definer function pins its search path');
});

// ---- stage 5: family sets ----
test('families: every family set exists, and a row for one kind of country serves only that', async () => {
  const { chooseRegion } = await import('../js/compiler/region.js'), { HOME_SETS } = await import('../js/world/toolbox/city/homes.js'), fs = await import('node:fs');
  const table = JSON.parse(fs.readFileSync(new URL('../js/compiler/regions/table.json', import.meta.url), 'utf8'));
  for (const r of table.rows.filter((x) => x.since === 'stage 5')) { assert.ok(HOME_SETS[r.set], `${r.id}: set ${r.set}`); assert.ok(fs.existsSync(new URL(`../js/compiler/regions/${r.id}.json`, import.meta.url)), r.id); assert.ok(table.families[r.family].order.includes(r.id), `${r.id} is in its family's order`); }
  const at = (country, state, lat, lon, eleM = 200) => chooseRegion(table, { country, state, lat, lon, eleM });
  assert.deepEqual([at('DE', 'DE-RP', 49.9, 7).row.id, at('DE', 'DE-RP', 49.9, 7).level], ['centraleurope', 'family']);
  assert.equal(at('US', 'US-IA', 42, -93.6).row.id, 'usinterior'); assert.equal(at('US', 'US-KS', 38.4, -96.5).row.id, 'usinterior-prairie'); assert.equal(at('US', 'US-TX', 29.3, -103.6, 800).row.id, 'usinterior-dry');
  assert.equal(at('MX', 'MX-OAX', 17, -96.5, 1550).row.id, 'mexico'); assert.equal(at('MX', 'MX-YUC', 20.9, -89.6, 10).row.id, 'mexico-tropic');
  assert.equal(at('IN', 'IN-RJ', 24.6, 73.7, 600).row.id, 'india-dry'); assert.equal(at('IN', 'IN-KL', 10, 76.3, 20).row.id, 'india');
  assert.equal(at('KR', 'KR-47', 35.8, 129.2).row.id, 'chinakorea'); assert.equal(at('ID', 'ID-BA', -8.5, 115.3).row.id, 'seasia'); assert.equal(at('TR', 'TR-50', 38.6, 34.8, 1100).row.id, 'anatolia');
  assert.equal(at('FR', 'FR-PAC', 44.1, 5.2).level, 'own', 'a region with its own set is not moved');
});

test('race words: a neighbour\'s or a plain set speaks the country\'s language, never the donor\'s', async () => {
  const { wordsOf } = await import('../js/compiler/scene.js');
  assert.equal(wordsOf('DE').labels.finish, 'ZIEL'); assert.equal(wordsOf('MX').labels.start, 'SALIDA'); assert.equal(wordsOf('IN').labels.finish, 'FINISH'); assert.deepEqual(wordsOf('ID').flags, [['h', '#ce1126', '#f4f5f0']]);
  assert.equal(wordsOf('US').tongue, 'en'); assert.equal(wordsOf('ZZ'), null);
  for (const c of ['DE', 'PL', 'MX', 'TR', 'KR', 'ID', 'IN', 'US', 'NL', 'SE']) { const w = wordsOf(c); assert.match(w.labels.km, /\{n\}/, c); assert.ok(w.paintWords.length >= 4 && w.paintWords.every((x) => x.length <= 16), c); }
  const fs = await import('node:fs'), dir = new URL('../tools/.cache/compiler/worlds/', import.meta.url);
  if (fs.existsSync(new URL('udaipur.json', dir))) { const w = JSON.parse(fs.readFileSync(new URL('udaipur.json', dir), 'utf8')); assert.equal(w.scene.raceDay.labels.finish, 'FINISH', 'Rajasthan does not finish under the Moroccan donor\'s ARRIVÉE'); }
});

test('places: a house the map draws in the verge is moved straight back, and only then', async () => {
  const { makePlaces } = await import('../js/compiler/places.js');
  const line = Array.from({ length: 60 }, (_, i) => [50, 7 + i * 1.4e-4]), mlon = 111320 * Math.cos(50 * Math.PI / 180), box = (lat0, lon0, w, d) => [[lat0, lon0], [lat0, lon0 + w / mlon], [lat0 + d / 110540, lon0 + w / mlon], [lat0 + d / 110540, lon0], [lat0, lon0]];
  const F = { buildings: [{ ring: box(50 + 2 / 110540, 7.002, 10, 8), tags: { building: 'house' } }, { ring: box(50 + 20 / 110540, 7.004, 10, 8), tags: { building: 'house' } }], areas: [], ways: [], points: [], lines: [], power: [], admin: {} };
  const off = makePlaces(line, F).buildings, on = makePlaces(line, F, { clearM: 7.5 }).buildings;
  const north = (b) => (b[0] - 50) * 110540;
  assert.ok(Math.abs(north(on[0]) - north(off[0]) - 5.5) < .3, `the near house moves back 5.5 m (moved ${(north(on[0]) - north(off[0])).toFixed(2)})`);
  assert.ok(Math.abs(north(on[1]) - north(off[1])) < .01, 'the far house stays'); assert.deepEqual(on[0][2], off[0][2], 'its plan keeps its shape');
});

// ---- the second round (2 Jan 2027): side roads, old streets, farms on empty roads ----
test('side roads: a road that leaves ours is a mouth on its side; one that runs along ours is not', async () => {
  const { mouths } = await import('../js/compiler/osm.js'), { SCENE_FIELDS } = await import('../js/world/toolbox/scene-schema.js');
  const line = Array.from({ length: 80 }, (_, i) => [50, 7 + i * 1.4e-4]), at = (i, northM) => [50 + northM / 110540, 7 + i * 1.4e-4];   // (we ride east)
  const roads = [{ pts: [at(20, 0), at(20, 60)], tags: { highway: 'residential' } }, { pts: [at(40, -80), at(40, 0)], tags: { highway: 'track' } }, { pts: [at(0, 3), at(79, 3)], tags: { highway: 'secondary' } }, { pts: [at(60, 0), at(60, 50)], tags: { highway: 'service', service: 'driveway' } }];
  const m = mouths(line, roads); assert.equal(m.length, 2, JSON.stringify(m));
  assert.deepEqual(m.map((x) => [Math.round(x.s / 10), x.side]), [[20, 'left'], [40, 'right']]); assert.ok(Math.abs(m[0].deg) < 8);
  assert.ok(SCENE_FIELDS.sideRoads && SCENE_FIELDS.homes.keys.includes('villages'));
});
test('old streets: only a region with a street kit of its own gets one, and within the budget', async () => {
  const fs = await import('node:fs'), R = new URL('../js/compiler/regions/', import.meta.url), table = JSON.parse(fs.readFileSync(new URL('table.json', R), 'utf8'));
  for (const r of table.rows) { const b = JSON.parse(fs.readFileSync(new URL(`${r.id}.json`, R), 'utf8')); if (r.builtFor || r.floor) assert.ok(!b.street, `${r.id}: a family or floor row carries no donor's street`); if (b.street) { assert.ok(Array.isArray(b.street.kit) && b.street.kit.every((k) => fs.existsSync(new URL('../' + k, import.meta.url))), `${r.id}: its kit is in the repo`); assert.ok(b.street.stretch.roadM > 1, r.id); } }
  const dir = new URL('../tools/.cache/compiler/worlds/', import.meta.url); if (!fs.existsSync(new URL('amalfi.json', dir))) return;
  const w = JSON.parse(fs.readFileSync(new URL('amalfi.json', dir), 'utf8')), st = w.scene.oldTown.stretches;
  assert.ok(st.length >= 1 && st.length <= 3 && st.reduce((x, q) => x + q.toM - q.fromM, 0) <= 1200);
});

test('world version: the menu\'s number is the compiler\'s, and an older build is told apart', async () => {
  const { WORLD_V } = await import('../js/compiler/scene.js'), src = (await import('node:fs')).readFileSync(new URL('../js/compiler/store.js', import.meta.url), 'utf8');
  assert.equal(+src.match(/export const WORLD_NOW = (\d+)/)[1], WORLD_V); assert.match(src, /\(b\.worldV \|\| 1\) < WORLD_NOW/);
});

test('round 3: lowland Britain and dry Iberia have rows of their own; the hills keep theirs', async () => {
  const { chooseRegion } = await import('../js/compiler/region.js'), fs = await import('node:fs'), table = JSON.parse(fs.readFileSync(new URL('../js/compiler/regions/table.json', import.meta.url), 'utf8'));
  const at = (country, state, lat, lon, eleM) => chooseRegion(table, { country, state, lat, lon, eleM }).row.id;
  assert.equal(at('GB', 'GB-ENG', 52.15, .2, 40), 'britain-low'); assert.equal(at('IE', 'IE-CE', 52.9, -8.4, 45), 'britain-low'); assert.equal(at('GB', 'GB-ENG', 54.4, -3.2, 250), 'lakeland');
  assert.equal(at('PT', 'PT-11', 38.75, -9.45, 60), 'iberia-dry'); assert.equal(at('ES', 'ES-AS', 43.2, -5.9, 600), 'asturias');
});

test('the plain world: the classic world reads a missing scene without failing (an uploaded route before its world is built)', async () => {
  const src = (await import('node:fs')).readFileSync(new URL('../js/world/world.js', import.meta.url), 'utf8');
  assert.equal((src.match(/\broute\.scene\.[a-zA-Z]/g) || []).length, 0, 'every read of route.scene in js/world/world.js is route.scene?.');
});

test('Custom: the Routes switch has its third view, and your own routes live there and nowhere else', async () => {
  const fs = await import('node:fs'), read = (f) => fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8');
  assert.match(read('index.html'), /data-rview="globe"[^]*?data-rview="list"[^]*?data-rview="custom">Custom</);
  const list = read('js/app/route-list.js');
  assert.match(list, /routeFacts\(\)\.filter\(\(f\) => f\.region !== 'mine'\)/, 'the List leaves your routes out'); assert.match(list, /export const listView = \(\) => settings\.routesView === 'list' \|\| customView\(\)/, 'the globe is put away in Custom too');
  for (const act of ['add', 'build', 'share', 'rename', 'delete']) assert.ok(list.includes(`data-act="${act}"`), act);
  assert.match(list, /sharedFrom/); assert.match(list, /dropCompiled/, 'a deleted route takes its built world with it');
  assert.match(read('js/app/route-carousels.js'), /rows\.filter\(\(r\) => r\.key !== 'mine'/, 'no "Your routes" row under the globe');
  assert.match(read('js/app/offline-ui.js'), /routesView = 'custom'/, 'a new GPX shows in Custom');
});
