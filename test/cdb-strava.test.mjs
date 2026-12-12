// [cdb polish, 11 Dec] Côte des Brumes on Strava (review claude/cote-des-brumes-polish-review-2026-12-11.md, the Strava
// task): the map's coordinates are a fixed box of open sea in the Bay of Biscay (44.20–44.44 N, 3.30–3.60 W), so a
// ride's .fit carries positions that can't be mistaken for a real road; the activity is named "Côte des Brumes · <route>".
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Decoder, Stream } from '@garmin/fitsdk';
import { decodeGraph, graphNetwork } from '../js/graph.js';
import { loadNetwork, makePathRoute } from '../js/network.js';
import { Session } from '../js/session.js';
import { rideToFit, fitFilename, S } from '../js/recorder.js';

const json = JSON.parse(readFileSync(new URL('../routes/cities/longvalley.json', import.meta.url), 'utf8'));
const BOX = { s: 44.20, n: 44.44, w: -3.60, e: -3.30 };   // (the map's provenance bbox: kept fixed)

// The real coasts round the Bay of Biscay nearest the box (lat, lon): the Cantabrian coast from Cabo Peñas to Hendaye,
// the Basque and Landes coast north to the Gironde, and on to Brittany. Points every ~10–30 km, on the outermost capes.
const COAST = [
  [43.656, -5.849], [43.545, -5.660], [43.535, -5.400], [43.465, -5.060], [43.420, -4.750], [43.390, -4.400], [43.390, -4.290],
  [43.430, -4.040], [43.490, -3.790], [43.470, -3.700], [43.510, -3.590], [43.490, -3.520], [43.440, -3.460], [43.410, -3.420],
  [43.385, -3.215], [43.380, -3.020], [43.455, -2.750], [43.420, -2.720], [43.365, -2.500], [43.320, -2.420], [43.305, -2.200],
  [43.320, -1.980], [43.370, -1.790], [43.480, -1.560], [43.640, -1.450], [43.900, -1.370], [44.200, -1.300], [44.440, -1.250],
  [44.630, -1.250], [45.000, -1.200], [45.570, -1.060], [45.950, -1.400], [46.240, -1.560], [46.490, -1.790], [46.710, -2.390],
  [47.300, -3.230], [47.640, -3.510], [47.800, -4.370], [48.040, -4.740],
];
const R = 6371008.8, rad = Math.PI / 180;
const hav = (a, b) => { const dl = (b[0] - a[0]) * rad, dn = (b[1] - a[1]) * rad; const h = Math.sin(dl / 2) ** 2 + Math.cos(a[0] * rad) * Math.cos(b[0] * rad) * Math.sin(dn / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };

test('the map box lies at least 50 km off every real coast, and every way of the map lies inside it', () => {
  // the box's edges, sampled every ~1 km: the nearest any of it comes to the coast
  let near = Infinity, at = null;
  for (let k = 0; k <= 30; k++) {
    const f = k / 30;
    for (const p of [[BOX.s, BOX.w + (BOX.e - BOX.w) * f], [BOX.n, BOX.w + (BOX.e - BOX.w) * f], [BOX.s + (BOX.n - BOX.s) * f, BOX.w], [BOX.s + (BOX.n - BOX.s) * f, BOX.e]])
      for (const c of COAST) { const d = hav(p, c); if (d < near) { near = d; at = c; } }
  }
  assert.ok(near >= 50000, `the box comes within ${(near / 1000).toFixed(1)} km of the coast at ${at}`);
  // (no coast point inside the box either)
  assert.equal(COAST.filter(([la, lo]) => la >= BOX.s && la <= BOX.n && lo >= BOX.w && lo <= BOX.e).length, 0);
  // the map's own box is this one
  assert.deepEqual(json.provenance.bbox, [BOX.s, BOX.w, BOX.n, BOX.e]);
  // every sample of every way, and every junction, inside it
  const G = decodeGraph(json), out = [];
  for (const e of G.edges) for (let i = 0; i <= e.n; i++) if (!(e.lat[i] > BOX.s && e.lat[i] < BOX.n && e.lon[i] > BOX.w && e.lon[i] < BOX.e)) out.push(`${e.name} #${i}`);
  for (const n of json.nodes) if (!(n.lat > BOX.s && n.lat < BOX.n && n.lon > BOX.w && n.lon < BOX.e)) out.push(n.name);
  assert.deepEqual(out.slice(0, 5), [], `${out.length} points outside the box`);
});

const sessions = [];
const realNow = Date.now;
after(() => { Date.now = realNow; for (const s of sessions) clearInterval(s._timer); });

test('a ride recorded on the map writes its positions (inside the box), sub_sport virtual and the name "Côte des Brumes · <route>"', () => {
  const { base, network } = graphNetwork(json, { name: json.name });
  const net = loadNetwork(network, base);
  const preset = net.presets.find((p) => p.id === 'lv-loop');
  // (the route as the menu builds it: routes-menu.js names a map's ride "<map> · <ride>")
  const route = makePathRoute(net, preset, { id: preset.id, name: `${json.name} · ${preset.name}` });
  const trainer = Object.assign(new EventTarget(), { connected: true, demo: false, lastDataAt: Infinity, data: { powerW: 220, cadenceRpm: 90, speedKph: 30 },
    setErgWatts() { return Promise.resolve(); }, setGrade() { return Promise.resolve(); } });
  const s = new Session({ trainer, ride: Object.assign(new EventTarget(), { vibrate() {} }), hr: new EventTarget(), log: () => {}, settings: { riderKg: 75, bikeKg: 9, ftp: 220, difficulty: 100, startGear: 12 } });
  clearInterval(s._timer); sessions.push(s);
  s.setRoute(route, 0);
  const wall0 = realNow(), perf0 = s._clockAt;
  for (let t = 250; t <= 180000; t += 250) { const at = s._clockAt + 250; Date.now = () => wall0 + (at - perf0); s._clock(at); }
  const ride = s.finish();
  assert.ok(ride && ride.samples.length > 150, 'three minutes recorded');
  assert.equal(ride.name, 'Côte des Brumes · Tour des Brumes');
  const pos = ride.samples.filter((x) => x[S.LAT] != null);
  assert.equal(pos.length, ride.samples.length, 'every sample has a position');
  const stream = Stream.fromByteArray(Array.from(rideToFit(ride)));
  const dec = new Decoder(stream);
  assert.ok(dec.isFIT() && dec.checkIntegrity());
  const { messages, errors } = dec.read();
  assert.deepEqual(errors, []);
  assert.equal(messages.sessionMesgs[0].subSport, 'virtualActivity');
  assert.equal(messages.sportMesgs?.[0]?.name, 'Côte des Brumes · Tour des Brumes');
  const recs = messages.recordMesgs.filter((r) => r.positionLat != null);
  assert.equal(recs.length, ride.samples.length);
  for (const r of recs) {
    const lat = r.positionLat * 180 / 2 ** 31, lon = r.positionLong * 180 / 2 ** 31;
    assert.ok(lat > BOX.s && lat < BOX.n && lon > BOX.w && lon < BOX.e, `${lat}, ${lon} outside the box`);
  }
  // the rider moved along the map: the first and last positions apart
  const a = recs[0], b = recs[recs.length - 1];
  assert.ok(hav([a.positionLat * 180 / 2 ** 31, a.positionLong * 180 / 2 ** 31], [b.positionLat * 180 / 2 ** 31, b.positionLong * 180 / 2 ** 31]) > 300, 'the ride went somewhere');
  assert.match(fitFilename(ride), /-cote-des-brumes-tour-des-brumes\.fit$/);
});

test('the summary\'s ride picture: a ride on the map is on its picture, its line drawn inside it (js/ride-map.js)', async () => {
  const { ridePositions, rideOnPicture, toPicture, drawRideLine, MAP_PICTURES } = await import('../js/ride-map.js');
  assert.ok(MAP_PICTURES.includes('longvalley'));
  const pic = JSON.parse(readFileSync(new URL('../routes/places/longvalley-map.json', import.meta.url), 'utf8'));
  const G = decodeGraph(json), e = G.edges.find((x) => x.name === 'Quai des Lanternes');
  const ride = { samples: Array.from({ length: e.n + 1 }, (_, i) => [i * 1000, 200, 90, 8, i * 10, 5, 0, 0, e.lat[i], e.lon[i]]) };
  const pts = ridePositions(ride);
  assert.equal(pts.length, e.n + 1);
  assert.ok(rideOnPicture(pts, pic.box));
  assert.ok(!rideOnPicture([[40.44, -79.99], [40.45, -79.98]], pic.box), 'a Pittsburgh ride is not on it');
  for (const p of pts) { const [x, y] = toPicture(p, pic.box, 1000, 600); assert.ok(x > 0 && x < 1000 && y > 0 && y < 600); }
  // (drawn on a recording context: the line, two dots, the caption)
  const calls = []; const ctx = new Proxy({ measureText: () => ({ width: 100 }) }, { get: (t, k) => (k in t ? t[k] : (...a) => calls.push(k)), set: () => true });
  drawRideLine(ctx, pts, pic.box, 1000, 600, 'Côte des Brumes · Quai');
  assert.ok(calls.filter((k) => k === 'stroke').length === 2 && calls.includes('fillText'));
});
