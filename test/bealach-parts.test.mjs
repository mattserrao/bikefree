// Bealach na Bà's own parts: the drove keeps out of the rider's lane, the walls of the corrie look outwards, the beasts build, and no other route is given any of it. [bealach treatment, 26 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs'; import { gunzipSync } from 'node:zlib';
import { droveOf, droveAt } from '../js/world/toolbox/life/cattle-drove.js'; import { ANIMALS, animalGeometry } from '../js/world/toolbox/life/figures/animals.js'; import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js';
const file = (f) => readFileSync(new URL(`../${f}`, import.meta.url)), S = JSON.parse(file('routes/scenes/bealach.json')), END = 19710;

test('the drove: whoever is near the rider stands at the side, one behind the other', () => {
  for (const c of S.cattleDrove) {
    const L = droveOf(c, 1); assert.equal(L.length, c.count + c.dogs); let met = 0;
    for (let s = c.fromM - 400; s < c.toM + 300; s += 5) for (const q of L) { const p = droveAt(c, q, s), d = p.m - s; if (d > -30 && d < 60) { met++; assert.ok(p.lat < -3.2, `at ${s}: ${q.kind} ${p.lat.toFixed(1)} m from the middle, ${d.toFixed(0)} m off`); } }
    assert.ok(met > 200); const a = droveAt(c, L[0], c.fromM), b = droveAt(c, L[0], c.toM); assert.ok(a.m > b.m, 'they come down');
  }
});
test('the beasts of the hill build, none too heavy', () => { for (const k of ['kyloe', 'kyloeDun', 'kyloeBlack', 'kyloeBull', 'kyloeCalf', 'redStag', 'redHind', 'redCalf']) { assert.ok(ANIMALS[k], k); const g = animalGeometry(k), n = (g.index?.count || g.attributes.position.count) / 3; assert.ok(n > 300 && n < 4200, `${k}: ${n}`); } });
test('the red walls look out from the hill, Skye looks up', () => {
  const raw = gunzipSync(file('models/bealach/rock.bin.gz')), n = raw.readUInt32LE(0), J = JSON.parse(raw.subarray(4, 4 + n)), at = 4 + Math.ceil(n / 4) * 4; assert.ok(J.rocks.length > 60 && J.rocks.length < 130);
  let walls = 0, out = 0;
  for (const r of J.rocks) {
    const l = r.levels[0], [cols, rows] = l.grid, P = new Int16Array(l.v[1] * 3), v = new Int16Array(raw.buffer.slice(raw.byteOffset + at + l.v[0], raw.byteOffset + at + l.v[0] + l.v[1] * 6)); const N = l.v[1]; for (let e = 0; e < 3; e++) for (let i = 0, a = 0; i < N; i++) { a = (a + v[e * N + i]) << 16 >> 16; P[i * 3 + e] = a; }
    if (/_skye$/.test(r.name)) assert.ok(r.reachM > 20000); let up = 0; const p = (i, j) => { const o = (i * rows + j) * 3; return [P[o], P[o + 1], P[o + 2]]; };
    for (let i = 0; i + 1 < cols; i += 3) for (let j = 0; j + 1 < rows; j += 2) { const a = p(i, j), b = p(i + 1, j), c = p(i, j + 1), u = b.map((q, e) => q - a[e]), w = c.map((q, e) => q - a[e]); up += u[2] * w[0] - u[0] * w[2]; }
    // (a face that leans back from its foot looks up as well as out: turned the wrong way it would look down)
    walls++; if (up > 0) out++; else assert.ok(!/_skye$/.test(r.name), r.name);
  } assert.ok(out > walls * .8, `${out} of ${walls}`);
});
test('what this route brought is known to the schema, and off everywhere else', () => {
  assert.ok(SCENE_FIELDS.cattleDrove); for (const k of ['edgeM', 'turf']) assert.ok(SCENE_FIELDS.terraceWalls.keys.includes(k), k); assert.ok(SCENE_FIELDS.herdRun.keys.includes('smooth'));
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z]+\.json$/.test(f) && !['bealach.json', 'crownrange.json', 'tremola.json'].includes(f))) assert.ok(!/"cattleDrove"/.test(file(`routes/scenes/${f}`).toString()), f);
  for (const [id, o] of Object.entries(ENGINE_ROUTES)) if (id !== 'bealach') assert.ok(!o.ground?.heatherBare && !o.ground?.fell?.matt, id);
});
test('the ride: things of its own at their metres, nothing past the line', () => {
  for (const f of ['cattleDrove', 'herdRun', 'terraceWalls', 'rockCuts', 'glances']) for (const q of S[f]) assert.ok(q.fromM >= 0 && q.toM <= END && q.fromM < q.toM, `${f} ${q.fromM}`);
  assert.ok(S.glances.length >= 6 && S.sights.some((q) => q.name === 'Skye')); assert.equal(S.ambience, undefined);
});
