// What the Swartberg brought (tools/swartberg/): walls laid dry, beds folded like cloth, a gorge whose walls look at the road; and that the routes made from its old scene still are. [swartberg treatment, 26 Dec 2026]
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from '../vendor/three.js';
import { FOLDED, BEDDED, WEATHERED, foldedRock, beddedRock } from '../js/engine/weathered-rock.js';
import { DRY, dryStone } from '../js/engine/dry-stone.js';
import { TerraceWalls } from '../js/world/toolbox/roadside/terrace-walls.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';

const text = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/swartberg.json')), others = readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'swartberg.json');
test('folded rock has a skin of its own, only where a name asks for it', () => {
  assert.ok(FOLDED.test('Sculpted eerstel0_vrachosfold') && WEATHERED.test('Sculpted eerstel0_vrachosfold') && !BEDDED.test('Sculpted eerstel0_vrachosfold') && !FOLDED.test('Sculpted gorged0_vrachosbeds'));
  const a = foldedRock({}, ''), b = beddedRock({}, ''); assert.notEqual(a.key, b.key); assert.ok(/y = vW\.y - foldAt\(vW\)/.test(a.after) && !/swell/.test(a.after)); assert.ok(!/foldAt/.test(b.after + b.pars));
  for (const f of others) assert.ok(!/_vrachosfold/.test(text(`routes/scenes/${f}`)), f);
});
test('a wall laid dry has loose cap stones and says where its courses run; any other wall is as it was', () => {
  const at = { frameAt: (s) => ({ x: s, y: 0, z: 0, fx: 1, fz: 0 }), heightAt: (x, z) => (z > 4.4 ? -5 : -.1), end: 400 }, q = { fromM: 20, toM: 120, side: 'right' }, one = (o) => new TerraceWalls(new THREE.Group(), [{ ...q, ...o }], at).group.children[0];
  const d = one({ dry: true }), p = one({}); assert.ok(DRY.test(d.name) && !DRY.test(p.name)); assert.equal(d.geometry.getAttribute('aDry').count, d.geometry.getAttribute('position').count); assert.ok(!p.geometry.getAttribute('aDry')); assert.ok(d.geometry.index.count > p.geometry.index.count);
  assert.ok(/attribute vec2 aDry/.test(dryStone({}, '').vpars)); for (const k of ['dry', 'stones']) assert.ok(SCENE_FIELDS.terraceWalls.keys.includes(k)); for (const f of others.filter((f) => f !== 'crownrange.json' && f !== 'hardknott.json')) assert.ok(!(JSON.parse(text(`routes/scenes/${f}`)).terraceWalls || []).some?.((w) => w.dry), f);
});
test('the walls of the gorge look at the road', () => {
  const raw = gunzipSync(readFileSync(new URL('../models/swartberg/rock.bin.gz', import.meta.url))), n = raw.readUInt32LE(0), J = JSON.parse(raw.subarray(4, 4 + n)), K = Math.cos(33.3 * Math.PI / 180), road = [...text('routes/parks/swartberg.gpx').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"/g)].map((m) => [+m[1], +m[2]]); assert.ok(J.rocks.length >= 40); let good = 0;
  for (const r of J.rocks) {
    const q = r.levels[0], [w, h] = q.grid, axis = (c) => { const o = []; let v = 0; for (let i = 0; i < q.v[1]; i++) { v = (v + raw.readInt16LE(4 + n + q.v[0] + (c * q.v[1] + i) * 2)) << 16 >> 16; o.push(v * J.scale); } return o; }, X = axis(0), Y = axis(1), Z = axis(2); let sum = 0;
    const lat = (k) => r.at[0] - Z[k] / 111320, lon = (k) => r.at[1] + X[k] / (111320 * K);
    for (let a = 1; a < w - 5; a += 4) { const k = a * h + 14, u = k + 4 * h, v = u + 1, A = [X[u] - X[k], Y[u] - Y[k], Z[u] - Z[k]], B = [X[v] - X[k], Y[v] - Y[k], Z[v] - Z[k]], nx = A[1] * B[2] - A[2] * B[1], nz = A[0] * B[1] - A[1] * B[0], l = Math.hypot(nx, nz) || 1; let best = 1e9, t = null; for (const p of road) { const e = (p[1] - lon(k)) * 111320 * K, s = (lat(k) - p[0]) * 111320, d = Math.hypot(e, s); if (d < best) { best = d; t = [e, s]; } } sum += (nx * t[0] + nz * t[1]) / l; }
    if (sum > 0) good++;
  }
  assert.ok(good >= J.rocks.length - 1, `${good} of ${J.rocks.length}`);
});
test('the ostriches run beside the road, never in the lane', async () => {
  const { herdPath } = await import('../js/world/toolbox/life/stampede.js'), c = S.stampede[0]; assert.deepEqual(c.kind, ['ostrich']); assert.ok(c.stays); for (let s = c.fromM - 300; s < c.toM + 200; s += 3) { const h = herdPath(c, s); assert.ok(h.lat - c.wideM / 2 > 2.4, `at ${s}: ${h.lat}`); }
});
test('the old scene is kept for the six routes made from it', () => {
  const T = JSON.parse(text('tools/swartberg/template.json')); assert.ok(T.hairpinWalls && T.place.some((p) => p.asset === 'za_klipmuur') && !T.terraceWalls && !T.sculptedRock); assert.match(text('tools/newfive_scenes.py'), /tid, 'template\.json'/);
  for (const f of ['buttevalley', 'lemmon', 'hellsgate', 'iten', 'kanab', 'windypoint']) if (existsSync(new URL(`../routes/scenes/${f}.json`, import.meta.url))) assert.ok(!/models\/swartberg|"terraceWalls"|"cloudFall"/.test(text(`routes/scenes/${f}.json`)), f);
});

test('only this route and Butte Valley break their tar off on the dirt; the switch changes the shader and its key together', () => {
  const src = readFileSync(new URL('../js/engine/ground.js', import.meta.url), 'utf8');
  assert.match(src, /o\.tarEnd \? '-tarend' : ''/); assert.match(src, /o\.tarEnd \? ' kind = /);
  assert.deepEqual(Object.keys(ENGINE_ROUTES).filter((k) => ENGINE_ROUTES[k].road?.tarEnd), ['swartberg', 'buttevalley']);
});
