// [apostles treatment, 23 Dec 2026] White water at the sea stacks: a scene that doesn't ask has none; each burst rises to its height and falls back before the next; the fields fall to the sea and nothing else moves.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { puffAt, SwellBursts } from '../js/world/toolbox/effects/swell-bursts.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/apostles.json');

test('a puff goes up to its height, comes down, and is in the sea before the next burst', () => {
  for (const q of S.swellBursts) { let top = 0; for (let t = 0; t < q.everyS; t += .05) top = Math.max(top, puffAt(t, q.highM, 1)[0]); assert.ok(Math.abs(top - q.highM) < q.highM * .02, `${q.atM}: ${top}`); assert.ok(puffAt(q.everyS - .55, q.highM, 1)[0] < 0, `${q.atM}: still up when the next one comes`); }
});

test('one mesh for all of them, four corners a puff, half as many on low', () => {
  const kids = [], parent = { add: (o) => kids.push(o) }, frameAt = (s) => ({ x: s, z: 0, y: 5, fx: 1, fz: 0 }), list = [{ atM: 100, right: -50, y: 0, puffs: 10 }, { atM: 200, right: 20, puffs: 6 }];
  const B = new SwellBursts(parent, list, { frameAt, heightAt: () => 7 }), P = B.mesh.geometry.attributes.position; assert.equal(kids.length, 1); assert.equal(P.count, 64); assert.deepEqual([P.getX(0), P.getY(0), P.getZ(0)], [100, 0, -50]); assert.deepEqual([P.getX(63), P.getY(63), P.getZ(63)], [200, 7, 20]);      // (left of a road that goes east is north, −z)
  B.tick(.05); assert.equal(B.t.value, .05); assert.equal(new SwellBursts(parent, list, { frameAt, low: true }).mesh.geometry.attributes.position.count, 32);
});

test('only the routes that ask have it, and the field is in the schema', () => {
  assert.ok(SCENE_FIELDS.swellBursts); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && !['capepoint.json', 'timanfaya.json', 'apostles.json', 'atlantic.json', 'paine.json', 'chapmans.json', 'bigsur.json', 'vik.json'].includes(f))) assert.ok(!readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8').includes('"swellBursts"'), f);
});

test('every stack of the Twelve Apostles beside the ride has its surf, and the sea is close to the road', () => {
  const src = readFileSync(new URL('../tools/apostles/stacks.py', import.meta.url), 'utf8'), st = [...src.slice(0, src.indexOf('# the one that falls')).matchAll(/\((\d+), (-\d+), (\d+), (\d+), '/g)].map((m) => m.slice(1).map(Number)); assert.ok(st.length >= 36);
  for (const [m, r] of st) assert.ok(S.swellBursts.some((b) => b.atM === m && Math.abs(b.right - r) < 30), `${m}`);
  const names = rocks(S.sculptedRock.file); assert.ok(names.filter((n) => /^cliff\d+_vrachosbeds$/.test(n)).length > 40); assert.ok(names.filter((n) => /^apostles_/.test(n)).length >= 10); assert.equal(names.filter((n) => /^arch/.test(n)).length, 2);
});
const rocks = (file) => { const b = gunzipSync(readFileSync(new URL(`../${file}`, import.meta.url))); return JSON.parse(b.subarray(4, 4 + b.readUInt32LE(0)).toString()).rocks.map((r) => r.name); };
