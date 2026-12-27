// The Angliru's own parts: its limestone skin, its woods, its rock clear of the lane, its models. [angliru treatment, 26 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { KARREN, WEATHERED, BEDDED, FOLDED, karrenRock, weathered } from '../js/engine/weathered-rock.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { kindOf } from '../js/engine/species.js';
import '../js/engine/more-trees.js';
const read = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/angliru.json'));

test('mountain limestone is a skin of its own, chosen by name; the towers of Meteora keep theirs', () => {
  assert.ok(KARREN.test('Sculpted aviru_vrachoskarst') && WEATHERED.test('Sculpted aviru_vrachoskarst') && !BEDDED.test('Sculpted aviru_vrachoskarst') && !FOLDED.test('Sculpted aviru_vrachoskarst')); assert.ok(!KARREN.test('Placed gr_vrachosb LOD 0'));
  const a = karrenRock({}, ''), b = weathered({}, ''); assert.notEqual(a.key, b.key); assert.ok(/wkFlute\(u, 1\.36/.test(a.after) && /own \* \.80/.test(a.after)); assert.ok(!/wkFlute/.test(b.after + b.pars));
});
test('every tree the route names is one the engine knows', () => { for (const k of Object.values(ENGINE_ROUTES.angliru.trees)) assert.equal(kindOf(k)[0], k); });
test('every model stands in a kit the scene loads; nobody but the Angliru asks for its kit', () => {
  const A = Object.assign({}, ...[S.roadKit.kit, ...S.roadKit.kits].map((f) => JSON.parse(read(f)).assets)); for (const q of S.roadKit.items) assert.ok(A[q.asset], q.asset);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'angliru.json') assert.ok(!read(`routes/scenes/${f}`).includes('models/angliru/'), f);
});
test('the seven named stones, the look down on the road, goats that leap down to the road', () => {
  assert.equal(S.roadKit.items.filter((q) => /^an_piedra\d$/.test(q.asset)).length, 7); assert.ok(S.glances.some((g) => g.fromM > 10350 && g.toM < 10760)); for (const p of S.wallGoats[0].paths) assert.ok(p.length >= 2 && p.at(-1)[1] >= 2.5 && p[0][2] > p.at(-1)[2]);
});
