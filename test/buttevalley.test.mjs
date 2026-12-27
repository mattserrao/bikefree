// The Butte Valley route, the second on the old Out West map's country. [grid replacements, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { TOUR_BY_ID } from '../js/race/tours.js';
import { gunzipSync } from 'node:zlib';
import { unpackLevel } from '../js/world/toolbox/landscape/sculpted-rock.js';

const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/buttevalley.json')), D = JSON.parse(text(S.redRock.file)), of = (m) => D.landmarks.find((l) => l.model === m);
const toLocal = (la, lo) => ({ x: (lo + 112.46) * 88800, z: -(la - 37.04) * 111320 }), P = [...text('routes/parks/buttevalley.gpx').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"/g)].map((m) => toLocal(+m[1], +m[2]));

const rocks = () => { const b = gunzipSync(readFileSync(new URL(`../${S.sculptedRock.file}`, import.meta.url))), n = b.readUInt32LE(0), J = JSON.parse(b.subarray(4, 4 + n).toString()); return { J, body: new Uint8Array(b.subarray(4 + n)) }; };
test('seven buttes, the cliffs, ledges and blocks are sculpted; none of it reaches the road', () => {
  const { J, body } = rocks(), names = J.rocks.map((r) => r.name); for (const n of ['sundown', 'merrick', 'westmitten', 'westmittenthumb', 'eastmitten', 'totem', 'sentinel', 'sistera', 'sisterb', 'sisterc', 'ledgec0', 'canyonl0', 'lastbend0']) assert.ok(names.some((q) => q.startsWith(`${n}_vrachos`)), n);
  assert.equal(of('ow_buttes'), undefined); assert.equal(of('ow_landforms').cliffs.length, 0);
  for (const r of J.rocks) { const o = toLocal(...r.at), { pos } = unpackLevel(r.levels[0], body, J.scale); let near = 1e9; for (let i = 0; i < pos.length; i += 3) for (let k = 0; k < P.length; k += 1) { const d = Math.hypot(P[k].x - o.x - pos[i], P[k].z - o.z - pos[i + 2]); if (d < near) near = d; } assert.ok(near > 6, `${r.name}: ${near.toFixed(1)} m`); }
});
test('the great butte stands at the end of the last street and high over it', () => {
  const r = rocks().J.rocks.find((q) => q.name.startsWith('sundown')), a = P.at(-12), b = P.at(-1), o = toLocal(...r.at), way = Math.atan2(b.x - a.x, a.z - b.z), to = Math.atan2(o.x - b.x, b.z - o.z), d = Math.hypot(o.x - b.x, o.z - b.z); assert.ok(Math.abs(way - to) < .09, `${way} ${to}`); assert.ok(d > 500 && d < 900, String(d));
});
test('the road ridden twice near km 6.7 and 10.2 has one height', () => {
  const E = [...text('routes/parks/buttevalley.gpx').matchAll(/<ele>([\d.-]+)/g)].map((m) => +m[1]); let n = 0; for (let i = 662; i < 682; i++) for (let j = 1008; j < 1030; j++) if (Math.hypot(P[i].x - P[j].x, P[i].z - P[j].z) < 7) { n++; assert.ok(Math.abs(E[i] - E[j]) < .35, `${i} ${j}: ${E[i]} ${E[j]}`); } assert.ok(n > 5);
});
test('the movie street stands on both sides of the last stretch; its church, tower and wagon keep off the road', () => {
  const st = S.oldTown.stretches.at(-1), end = (P.length - 1) * 10, F = of('ow_frontier'); assert.ok(st.fromM > end - 260 && st.toM < end - 20); assert.ok(F.drive); assert.ok(S.place.some((p) => p.asset === 'by_chapel' && p.lateralM > 14)); for (const k of ['tower', 'wagon']) assert.ok(Math.abs(F[k][1]) >= 9, k);
});
test('gravel in the valley, tarmac before and after', () => {
  const at = (m) => S.road.zones.find((z) => m >= z.fromM && m < z.toM)?.surface; assert.notEqual(at(5000), 'gravel'); for (const m of [7500, 9700, 12500, 16000]) assert.equal(at(m), 'gravel'); assert.notEqual(at(18000), 'gravel');
});
test('its segments, tour and picture are there', () => {
  assert.equal(S.terrainBuild.given, true); assert.ok(existsSync(new URL('../routes/places/buttevalley.webp', import.meta.url)));
  assert.deepEqual(JSON.parse(text('routes/cities/buttevalley-segments.json')).segments.map((s) => s.name).sort(), ['Movie street', 'Totem Spire']);
  assert.ok(TOUR_BY_ID['canyon-country'].stages.some((s) => s.item === 'builtin-park-buttevalley'));
});
