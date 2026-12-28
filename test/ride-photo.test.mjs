import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { SPOTS, spotsOf, spotNow, photoName, atPlace } from '../js/ride-photo.js'; import { KEY_SPOTS } from '../js/ride-photo-spots.js';
const cat = JSON.parse(fs.readFileSync('routes/parks/index.json', 'utf8'));
test('both Pittsburgh routes have their views; highlights uses the long lap\'s', () => {
  assert.ok(spotsOf({ id: 'pghoakland' })); assert.equal(spotsOf({ id: 'pghhighlights', base: { id: 'pghoakland' } }), SPOTS.pghoakland); assert.equal(spotsOf({ id: 'my-own-gpx' }), null);
  const keep = cat.find((r) => r.id === 'pghhighlights').cuts.keep, on = SPOTS.pghoakland.filter((q) => q.atM != null && keep.some(([a, b]) => q.atM >= a && q.atM < (b ?? 1e9)));
  assert.equal(on.length, SPOTS.pghoakland.filter((q) => q.atM != null).length, 'every view of the long lap is on the highlights route');
  for (const [id, l] of Object.entries(SPOTS)) for (const q of l) if (q.atM != null && cat.some((r) => r.id === id)) assert.ok(q.atM < cat.find((r) => r.id === id).km * 1000);
});
test('the best view ridden past is the one kept', () => {
  const S = SPOTS.pghoakland, ride = (from, to, st, L = 19261) => { let have = null, p = from; for (let r = from + st; r <= to; r += st) { const k = spotNow(S, { prevM: p % L, m: r % L, riddenM: r - from, have }); if (k != null) have = k; p = r; } return have == null ? null : S[have]; };
  assert.equal(ride(0, 600, 3).atM, 25); assert.equal(ride(0, 1700, 3).atM, 1200); assert.equal(ride(0, 9000, 3).atM, 7590); assert.equal(ride(0, 12000, 1.1).atM, 10780); assert.equal(ride(0, 19300, 3).atM, 14);
});
test('the finish view wins, once; a jump takes none', () => {
  const S = SPOTS.pghoakland; assert.equal(spotNow(S, { prevM: 50, m: 51, finished: true, have: 1 }), 0); assert.equal(spotNow(S, { prevM: 50, m: 51, finished: true, have: 0 }), null);
  assert.equal(spotNow(S, { prevM: 3550, m: 10900, riddenM: 5000 }), null); assert.equal(spotNow(S, { prevM: 7580, m: 7592, riddenM: 5000, have: 2 }), null);
});
test('the file is named after the route and the day', () => assert.equal(photoName({ name: 'Pittsburgh: Oakland' }, new Date(2026, 11, 23)), 'bikefree-pittsburgh-oakland-2026-12-23.jpg'));
test('every route on the menu has one key spot, on its way out', () => {
  for (const r of cat) if (!r.retired && !r.cuts) { const l = spotsOf({ id: r.id }); assert.ok(l?.length, `${r.id}: no ride photo (its menu picture: tools/menu-pictures.json, or tools/ride-photos.json)`); if (r.id in KEY_SPOTS && !SPOTS[r.id]) assert.ok(l.length === 1 && l[0].atM >= 30 && l[0].atM < r.km * 1000); }
  for (const x of [{ endless: true }, { velodrome: true }, { showcase: true }, { id: 'lv-loop', base: { id: 'longvalley-graph' } }]) assert.ok(spotsOf(x)?.length);
});
test('a ride that does not reach the key spot has no photo; its name is the sight looked at', () => {
  const route = { id: 'bigsur', scene: { glances: [{ name: 'Bixby Creek Bridge', fromM: 15320, toM: 15590 }] } }, S = spotsOf(route), at = S[0].atM; assert.equal(S[0].name, 'Bixby Creek Bridge');
  let have = null; for (let m = 0; m < at - 5; m += 2) have = spotNow(S, { prevM: m, m: m + 2, riddenM: m, have }); assert.equal(have, null);
  assert.equal(spotNow(S, { prevM: at - 1, m: at + 1, riddenM: at }), 0);
});
test('a place on shared roads counts one way only; Endless keeps each new land', () => {
  const q = { lat: 44.3, lon: -3.34, deg: 350 }; assert.ok(atPlace(q, { lat: 44.30005, lon: -3.34, deg: 10 })); assert.ok(!atPlace(q, { lat: 44.3, lon: -3.34, deg: 170 })); assert.ok(!atPlace(q, { lat: 44.301, lon: -3.34, deg: 350 }));
  assert.equal(spotNow(SPOTS.endless, { prevM: 9000, m: 9004, biomeM: 1201, have: 0 }), 0); assert.equal(spotNow(SPOTS.endless, { prevM: 9000, m: 9004, biomeM: null }), null);
});
test('every ride of Côte des Brumes comes past one of its places, its way', async () => {
  const { graphNetwork } = await import('../js/graph.js'), { loadNetwork, makePathRoute } = await import('../js/network.js');
  const { base, network } = graphNetwork(JSON.parse(fs.readFileSync('routes/cities/longvalley.json', 'utf8')), { name: 'x' }), net = loadNetwork(network, base);
  for (const p of net.json.presets) {
    const r = makePathRoute(net, { ...p }, { id: p.id, name: p.name }), S = spotsOf(r), N = r.netRide; assert.equal(S, SPOTS['longvalley-graph']); let hit = false;
    for (let m = 5; m < N.lapM && !hit; m += 10) { N.update(m); const i = Math.floor(m / 10); hit = spotNow(S, { prevM: m - 3, m, at: { lat: r.lat[i], lon: r.lon[i], deg: Math.atan2((r.lon[i + 1] - r.lon[i]) * Math.cos(r.lat[i] * Math.PI / 180), r.lat[i + 1] - r.lat[i]) * 180 / Math.PI } }) != null; }
    assert.ok(hit, p.id);
  }
});
