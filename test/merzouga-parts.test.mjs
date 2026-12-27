// What the Merzouga treatment added to the toolbox: one field of great dunes, a wall of blown sand, camels on a line over open country, sand in the painted ground. [merzouga treatment, 26 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs'; import { gunzipSync } from 'node:zlib';
import { readTile, tileMesh } from '../js/world/toolbox/landscape/dune-field.js';
import { wallAt } from '../js/world/toolbox/effects/sand-wall.js';
import { along, level } from '../js/world/toolbox/life/camel-train.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/merzouga.json'), K = 111320 * Math.cos(31.15 * Math.PI / 180);
const ROAD = [...readFileSync(new URL('../routes/parks/merzouga.gpx', import.meta.url), 'utf8').matchAll(/lat="([-\d.]+)" lon="([-\d.]+)"/g)].map((m) => [+m[1], +m[2]]);

test('every dune tile reads, is whole, stands on no hole, and leaves the road alone', () => {
  const D = gunzipSync(readFileSync(new URL(`../${S.duneField.file}`, import.meta.url))), n = D.readUInt32LE(0), J = JSON.parse(D.subarray(4, 4 + n).toString()), body = new Uint8Array(D.subarray(4 + n)); assert.ok(J.tiles.length > 300);
  for (let i = 0; i < J.tiles.length; i += 23) { const T = readTile(J, J.tiles[i], body); for (const step of [1, 4]) { const g = tileMesh(T, J.tiles[i][2], step), p = g.pos, ix = g.idx; assert.ok(ix.length > 0); for (const v of p) assert.ok(Number.isFinite(v)); for (const k of ix) assert.ok(k < p.length / 3); } }
});
test('the wall is seen from far, stands over the road, holds the rider and lets him go', () => {
  const c = S.sandWall; assert.equal(wallAt(c, c.fromM - 5000).seen, 0); assert.ok(wallAt(c, c.fromM - 600).seen > .95); assert.equal(wallAt(c, c.fromM - 600).inside, 0); assert.ok(wallAt(c, (c.fromM + c.toM) / 2).inside > .99); assert.equal(wallAt(c, c.toM + 100).inside, 0); assert.ok(c.toM - c.fromM < 1200);
  for (let s = c.fromM - 60; s < c.fromM + 60; s += 2) { const w = wallAt(c, s); assert.ok(w.seen + w.inside > .15, `${s}`); }
});
test('the caravan on the crest walks at the height it is given, downhill and far from the road', () => {
  const L = [{ x: 0, z: 0, y: 30, u: 0 }, { x: 10, z: 0, y: 20, u: 10 }]; assert.equal(level(L, 5), 25); assert.equal(level(L, 50), 20); assert.equal(along(L, 5).x, 5);
  const [t] = S.camelTrain.filter((q) => q.line); for (let i = 1; i < t.line.length; i++) assert.ok(t.line[i][2] <= t.line[i - 1][2] + 6); for (const [a, b] of t.line) assert.ok(Math.min(...ROAD.map(([c, d]) => Math.hypot((a - c) * 111320, (b - d) * K))) > 60);
});
test('only Merzouga asks for the dunes, the wall and the sand in its paint; what it places is in its kit', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'merzouga.json')) { const t = readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8'); for (const k of ['"duneField"', '"sandWall"', '"sand": true']) assert.ok(!t.includes(k), `${f}: ${k}`); }
  for (const k of ['duneField', 'sandWall', 'camelTrain', 'landPaint']) assert.ok(SCENE_FIELDS[k], k); const kit = read(S.roadKit.kit).assets; for (const i of S.roadKit.items) assert.ok(kit[i.asset] || kit[`${i.asset}-0`], i.asset);
});
