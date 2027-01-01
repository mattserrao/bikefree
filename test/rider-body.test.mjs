// Who is in the kit (js/kit/body.js), the body's shape (js/world/rider.js morphMix, morphed: models/rider-morphs.json) and hair (js/world/rider-hair.js). [rider body, 30 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFile } from 'node:fs/promises';
import { bodyOf, bodyFor, scaleOf, HAIR_STYLES, HAIR_COLORS, SCALE, BEARDS } from '../js/kit/body.js';
import { hairGeometry } from '../js/world/rider-hair.js'; import { morphMix, morphed, PART_IDS, FACES, BUILDS } from '../js/world/rider.js'; import { makeField } from '../js/race/field.js'; import { Profiles, GENDERS, blankProfile } from '../js/profiles.js';

test('a profile as it was saved before keeps the rider as he was; weight changes nothing', () => {
  assert.deepEqual(bodyOf({ name: 'x', heightCm: null, weightKg: 80, gender: '' }), { ...bodyOf(null) }); const b = bodyOf({ heightCm: null, gender: '' }); assert.equal(b.scale, 1); assert.equal(b.shape, 'neutral'); assert.equal(b.hair, ''); assert.deepEqual(bodyOf({ heightCm: 170, weightKg: 50 }), bodyOf({ heightCm: 170, weightKg: 120 }));
  assert.deepEqual(GENDERS.map(([v]) => bodyOf({ gender: v }).shape), ['neutral', 'man', 'woman', 'neutral']); assert.equal(bodyOf({ hair: 'mohawk' }).hair, ''); assert.equal(bodyOf({ hair: 'braid', hairColor: 'red' }).color, HAIR_COLORS.find(([k]) => k === 'red')[2]);
  assert.equal(scaleOf(178), 1); assert.ok(scaleOf(160) < scaleOf(190)); assert.equal(scaleOf(100), SCALE[0]); assert.equal(scaleOf(230), SCALE[1]);
  const box = {}, P = new Profiles({ getItem: (k) => box[k] ?? null, setItem: (k, v) => { box[k] = v; } }); P.update(P.active.id, { hair: 'ponytail', hairColor: 'blonde' }); const Q = new Profiles({ getItem: (k) => box[k] ?? null, setItem() {} }); assert.equal(Q.active.hair, 'ponytail'); assert.equal(blankProfile().hair, '');
});
test('the other riders: always the same for a name, by the name a man or a woman, a real spread of heights and hair', () => {
  assert.deepEqual(bodyFor('Léa Riou'), bodyFor('Léa Riou')); assert.equal(bodyFor('Léa Riou').shape, 'woman'); assert.equal(bodyFor('Yann Morvan').shape, 'man'); const L = Array.from({ length: 400 }, (_, i) => bodyFor(`company-${i}`, false)), S = L.map((b) => b.scale).sort((a, b) => a - b);
  assert.ok(S[20] < .94 && S[380] > 1.03 && S[0] >= SCALE[0] && S[399] <= SCALE[1]); const w = L.filter((b) => b.shape === 'woman').length / 400; assert.ok(w > .35 && w < .55); for (const [k] of HAIR_STYLES) assert.ok(L.some((b) => b.hair === k), k);
});
test('hair: every style a few hundred triangles, all numbers', () => { for (const [k] of HAIR_STYLES) if (k) { const g = hairGeometry(k), n = g.index.count / 3; assert.ok(n > 100 && n < 2600, `${k}: ${n}`); for (const a of Object.values(g.attributes)) assert.ok(a.array.every(Number.isFinite), k); } });
// [riders and fans, 1 Jan 2027] the shapes are bodies of their own on the model's corners (tools/build_rider.py export_morphs), not a rule that moved shoulders and hips
test('the shapes: a woman, builds and faces on the same corners; bike, helmet, hands and feet not moved at all; both sides alike; a face is the head alone', async () => {
  const m = JSON.parse(await readFile(new URL('../models/rider.json', import.meta.url))), D = JSON.parse(await readFile(new URL('../models/rider-morphs.json', import.meta.url))), b = (s) => Buffer.from(s, 'base64'), q = b(m.mesh.pos), P = Float32Array.from({ length: q.length / 2 }, (_, i) => q.readInt16LE(i * 2) / 4000), I = b(m.mesh.idx), part = new Uint8Array(P.length / 3).fill(255); let t = 0;
  for (const [n, c] of Object.entries(m.parts)) { for (let k = t * 3; k < (t + c) * 3; k++) part[m.mesh.idx32 ? I.readUInt32LE(k * 4) : I.readUInt16LE(k * 2)] = PART_IDS[n] ?? 254; t += c; }
  assert.equal(D.format, 'bikefree-rider-morphs-1'); assert.equal(D.verts, P.length / 3); const M = Object.fromEntries(Object.entries(D.morphs).map(([k, x]) => [k, { first: x.first, count: x.count, scale: x.scale / 1000, d: new Int8Array(b(x.d)) }]));
  for (const k of ['woman', 'slim', 'slimW', 'strong', 'strongW', ...[1, 2, 3, 4, 5].flatMap((n) => [`face${n}`, `face${n}W`])]) { assert.ok(M[k], k); assert.equal(M[k].d.length, M[k].count * 3); }
  const body = new Set(['trunk', 'head', 'eyes', 'beard1', 'beard2', 'beard3', 'legR', 'legL'].map((n) => PART_IDS[n])), headish = new Set(['head', 'eyes', 'beard1', 'beard2', 'beard3', 'trunk'].map((n) => PART_IDS[n]));
  const moved = (mix, ok) => { const O = morphed(P, M, mix); let most = 0, L = 0, R = 0; for (let i = 0; i < part.length; i++) { const d = Math.hypot(O[i * 3] - P[i * 3], O[i * 3 + 1] - P[i * 3 + 1], O[i * 3 + 2] - P[i * 3 + 2]); assert.ok(Number.isFinite(d)); if (!ok.has(part[i])) { assert.equal(d, 0, `part ${part[i]}`); continue; } most = Math.max(most, d); L = Math.max(L, O[i * 3]); R = Math.min(R, O[i * 3]); } assert.ok(Math.abs(L + R) < .012, `${L} ${R}`); return most; };
  const w = moved(morphMix({ shape: 'woman' }), body); assert.ok(w > .02 && w < .09, `woman ${w}`); assert.ok(Math.abs(moved(morphMix({ shape: 'neutral' }), body) - w / 2) < .004);
  for (const shape of ['man', 'woman']) { for (const build of ['slim', 'strong']) { const d = moved(morphMix({ shape, build }), body); assert.ok(d > .006 && d < .11, `${shape} ${build} ${d}`); }
    for (let f = 1; f < FACES; f++) { const M1 = morphMix({ shape, face: f }), only = Object.fromEntries(Object.entries(M1).filter(([k]) => k.startsWith('face'))), d = moved(only, headish); assert.ok(d > .002 && d < .02, `${shape} face ${f}: ${d}`); } }
  assert.deepEqual(morphMix({ shape: 'man' }), {}); assert.deepEqual(morphMix({ shape: 'woman', build: 'strong', face: 2 }), { woman: 1, strongW: 1, face2W: 1 }); assert.deepEqual(morphMix({ shape: 'neutral', build: 'slim' }), { woman: .5, slim: .5, slimW: .5 }); assert.deepEqual(BUILDS, ['slim', 'medium', 'strong']);
  assert.deepEqual(morphed(P, null, { woman: 1 }), P, 'no file: the model as it is');
});
test('who is in the kit: a build, a face and a beard from the profile, and for the other riders from their names', () => {
  assert.deepEqual([bodyOf(null).build, bodyOf(null).face, bodyOf(null).beard], ['medium', 0, 0]); assert.equal(bodyOf({ build: 'strong', face: 3, beard: 'full' }).build, 'strong'); assert.equal(bodyOf({ face: 3 }).face, 3); assert.equal(bodyOf({ beard: 'full' }).beard, 3); assert.equal(bodyOf({ beard: 'goatee', face: 9, build: 'huge' }).beard, 0); assert.equal(bodyOf({ face: 9 }).face, 0); assert.equal(bodyOf({ build: 'huge' }).build, 'medium'); assert.equal(BEARDS.length, 4);
  const L = Array.from({ length: 400 }, (_, i) => bodyFor(`company-${i}`, false)); for (const k of ['slim', 'medium', 'strong']) assert.ok(L.some((b) => b.build === k), k); for (let f = 0; f < FACES; f++) assert.ok(L.some((b) => b.face === f)); assert.ok(L.filter((b) => b.shape === 'woman').every((b) => b.beard === 0)); const bd = L.filter((b) => b.shape === 'man' && b.beard).length / L.filter((b) => b.shape === 'man').length; assert.ok(bd > .12 && bd < .40, `${bd}`);
});
test('teammates ride in your kit, each with his own skin', () => { const f = makeField({ size: 40, mode: 'teams', ftp: 250, seed: 3, userTeam: { name: 'x', code: 'XXX', kit: { jersey: { a: '#fff' }, skin: '#5e3a26' } } }), T = f.bots.filter((b) => b.team === 0); assert.ok(T.length > 3 && T.every((b) => b.kit.jersey.a === '#fff')); assert.ok(new Set(T.map((b) => b.kit.skin)).size > 1); });

test('[rider seat] the shorts are matt, with their seams; no derivative inside a branch', async () => {      // ([riders and fans, 1 Jan 2027] the seat is no longer reshaped as it loads: MakeHuman's body sits as it should)
  const S = await import('../js/world/rider-seat.js'); assert.equal(S.fitSeat, undefined); assert.ok(!/fwidth/.test(S.SEAT_GLSL.seams.split('if (bfShorts')[1])); assert.ok(/bfShorts/.test(S.SEAT_GLSL.rough));
});

test('the velodrome finds the rider’s kit colours in his shader, word for word (else its other riders never draw: 31 Dec 2026)', async () => {
  const { KIT } = await import('../js/world/velodrome/peloton.js'), src = await readFile(new URL('../js/world/rider.js', import.meta.url), 'utf8'); assert.equal(src.split(KIT).length, 2);
});
test('[baggy sweats] loose cloth: wider than the body, over the seat to a hem, gathered at wrist and ankle, both sides alike, every direction whole; hands, head and feet not touched', async () => {
  const { loosePoint, looseGeometry } = await import('../js/world/rider-loose.js'), m = JSON.parse(await readFile(new URL('../models/rider.json', import.meta.url))), b = (s) => Buffer.from(s, 'base64'), q = b(m.mesh.pos), P = Float32Array.from({ length: q.length / 2 }, (_, i) => q.readInt16LE(i * 2) / 4000), nb = b(m.mesh.nrm), I = b(m.mesh.idx), idx = new Uint16Array(I.length / 2), part = new Uint8Array(P.length / 3).fill(255); let t = 0;
  for (let i = 0; i < idx.length; i++) idx[i] = I.readUInt16LE(i * 2); for (const [n, c] of Object.entries(m.parts)) { for (let k = t * 3; k < (t + c) * 3; k++) part[idx[k]] = PART_IDS[n]; t += c; }
  const N = new Int8Array(nb), geo = { attributes: { position: { array: P }, aPart: { array: part }, normal: { getX: (i) => N[i * 3] / 127, getY: (i) => N[i * 3 + 1] / 127, getZ: (i) => N[i * 3 + 2] / 127 } }, index: { array: idx } }, J = m.rig.joints;
  for (const wear of [{ arms: '#888', legs: '#888' }, { arms: '#888' }, { legs: '#888' }]) { const G = looseGeometry(geo, geo, PART_IDS, J, wear), O = G.position.array, D = G.normal.array; let most = 0;
    for (let i = 0; i < part.length; i++) { const d = Math.hypot(O[i * 3] - P[i * 3], O[i * 3 + 1] - P[i * 3 + 1], O[i * 3 + 2] - P[i * 3 + 2]), l = Math.hypot(D[i * 3], D[i * 3 + 1], D[i * 3 + 2]); assert.ok(Number.isFinite(d) && Math.abs(l - 1) < .02, `${i}: ${d} ${l}`); if (![PART_IDS.trunk, PART_IDS.legR, PART_IDS.legL].includes(part[i])) assert.equal(d, 0); most = Math.max(most, d); } assert.ok(most > .02 && most < .14, `${most}`); }      // ([riders and fans] the most is where the cloth lies over the cleft of the seat)
  const a = loosePoint([.12, 1.1, -.2], true, null), c = loosePoint([-.12, 1.1, -.2], true, null); assert.ok(a[0] > .13 && Math.abs(a[0] + c[0]) < 1e-9);
});
