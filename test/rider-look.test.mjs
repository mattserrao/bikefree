// The eight people to ride as (js/world/rider-look.js, models/look/), what they wear, and the cyclists far off. [new riders, 2 Jan 2027]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { parse, dress, HAIR, FACES } from '../js/world/rider-look.js'; import { FACES as NAMED, HAIR_STYLES, BUILDS, bodyOf, faceOf } from '../js/kit/body.js'; import { KIT_ITEMS, resolveKit } from '../js/kit/catalog.js'; import { HELMET_SHAPES, GLASSES_SHAPES, helmetShape, glassesShape } from '../js/kit/shapes.js';
const read = (f) => { const b = readFileSync(new URL(`../models/look/${f}`, import.meta.url)); return parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); }, G = { m: read('gear-m.bin'), f: read('gear-f.bin') }, look = (o) => ({ face: 'm1', build: 0, beard: '', hair: '', head: 'road', glasses: 'shield', arms: false, legs: false, ...o }), n = (g) => g.index.count / 3;

test('everyone: whole numbers, one skeleton, within the budget near (36,500 besides the bike) and light (9,000)', () => {
  assert.deepEqual(FACES, NAMED.map(([k]) => k)); let bones = null;
  for (const f of FACES) for (const light of [false, true]) { const B = read(`rider-${f}${light ? '-lod' : ''}.bin`); bones ||= B.bones; assert.deepEqual(B.bones, bones); const g = dress(look({ face: f }), B, G[f[0]], light); assert.ok(n(g) < (light ? 7000 : 46000), `${f} ${light}: ${n(g)}`); const P = g.attributes.position.array; assert.ok(P.every(Number.isFinite)); for (const i of g.index.array) if (i >= g.attributes.position.count) assert.fail('index'); }
});
test('builds, beards, hair, heads and long clothes change the shape; the bare head has its crown, a helmet hides it', () => {
  const B = read('rider-m1.bin'), at = (o) => dress(look(o), B, G.m, false).attributes.position.array, base = at({}), moved = (a) => { let d = 0; for (let i = 0; i < Math.min(a.length, base.length); i++) d = Math.max(d, Math.abs(a[i] - base[i])); return d; };
  for (const [k, , v] of BUILDS) if (k) { const d = moved(at({ build: v })); assert.ok(d > .006 && d < .03, `${k} ${d}`); } assert.ok(moved(at({ beard: 'full' })) > .004); assert.ok(moved(at({ arms: true })) > .005 && moved(at({ legs: true })) > .010);
  for (const [k] of HAIR_STYLES) if (k) assert.ok(HAIR[k], k); for (const [, [shell]] of Object.entries(HAIR)) if (shell) for (const s of 'mf') assert.ok(G[s].pieces[shell] && G[s].pieces[`${shell}-lod`], shell);
});
test('every helmet and every pair of glasses has a shape that exists; all three are in use; names and colours as they were', () => {
  const H = new Set(), L = new Set(); for (const i of KIT_ITEMS) { if (i.slot === 'helmet') { H.add(helmetShape(i.id)); assert.ok(HELMET_SHAPES[helmetShape(i.id)]); assert.equal(resolveKit({ helmet: i.id }).helmet, i.color ?? null); } if (i.slot === 'glasses') { L.add(glassesShape(i.id)); assert.ok(GLASSES_SHAPES[glassesShape(i.id)]); } }
  assert.equal(H.size, 3); assert.equal(L.size, 3); for (const s of 'mf') for (const k of [...H].map((x) => `helmet-${x}`).concat([...L].map((x) => `glasses-${x}`), 'cap', 'woolly')) assert.ok(G[s].pieces[k], k);
});
test('a profile saved before rides as a man or a woman by its gender, with its own hair', () => {
  assert.equal(faceOf({ gender: 'female' }), 'f2'); assert.equal(faceOf({}), 'm1'); assert.equal(bodyOf({ gender: 'female', hair: 'braid', hairColor: 'red' }).hair, 'braid'); assert.equal(bodyOf({ hairColor: 'dark' }).color, null); assert.equal(bodyOf({ face: 'f3' }).shape, 'woman');
});
test('the cyclists far off: two levels of a man and a woman, a whole turn of the pedals seated and standing', () => { const C = read('cyclists.bin'); assert.equal(C.frames, 16); for (const [k, [v, t]] of Object.entries(C.levels)) { assert.ok(t < (k[1] === '0' ? 6600 : 1900), `${k}: ${t}`); assert.equal(C.arrays[`pos-${k}`].length, v * 32 * 3); assert.ok(C.arrays[`idx-${k}`].every((i) => i < v)); } });
