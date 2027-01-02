// Guanajuato's parts (28 Dec 2026): masonry drawn on a kit's walls, a procession that draws apart, petals that light up ahead of the rider; all off unless a route asks; and the route itself whole.
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readdirSync, readFileSync } from 'node:fs';
import { withStone } from '../js/world/toolbox/materials/kit-stone.js'; import { asideAt, costumed } from '../js/world/toolbox/life/procession.js'; import { frontAt } from '../js/world/toolbox/effects/petal-trail.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url))), S = read('routes/scenes/guanajuato.json');
test('masonry goes into the shader it knows, and into no other', () => { const src = 'varying vec3 vKw;\nvoid main() { diffuseColor.rgb *= vC4.rgb * vC4.a;\n#include <opaque_fragment>\n}', out = withStone(src); assert.match(out, /hw31/); assert.ok(out.indexOf('vK4.b > .030') > out.indexOf('vC4.a;')); assert.equal(withStone('void main() {}'), null); });
test('the procession has stepped aside before the rider is there, and stays aside while he passes', () => { assert.equal(asideAt(120), 0); assert.ok(asideAt(56) > .3 && asideAt(56) < .7); for (const d of [34, 10, 0, -20]) assert.equal(asideAt(d), 1); for (const c of S.procession.filter((q) => q.stand)) assert.ok(c.side[0] > c.kerbM + .5, 'those who stand keep to the pavement'); for (const c of S.procession.filter((q) => !q.stand)) { assert.equal(asideAt(c.partM[1], ...c.partM), 1); assert.ok(c.partM[1] >= 28, 'off the road before the riders ahead are there'); assert.ok(c.side[0] > (c.kerbM ?? 3.9) + .5); } });
test('the petals’ light runs ahead, never back, and begins again on a new pass', () => { const c = { fromM: 1000, leadM: 46 }; let f = 999; for (let s = 900; s < 1400; s += 7) { const n = frontAt(s, f, c); assert.ok(n >= f); f = n; } assert.ok(f > 1400 && f < 1450); assert.equal(frontAt(500, f, c), 999); assert.ok(S.petalTrail.toM < 8480); });
test('off unless a route asks', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'guanajuato.json') { const q = read(`routes/scenes/${f}`); assert.ok(!q.procession && !q.petalTrail && !(q.street?.stone && f !== 'monaco.json'), f); } });
test('everything it stands on the ground has a model, and nothing stands in the lane', () => {
  const K = new Set(S.street.kits.concat(S.street.kit).flatMap((k) => Object.keys(read(k).assets))); for (const q of S.street.items) assert.ok(K.has(q.asset), q.asset);
  const B = ENGINE_ROUTES.guanajuato.bore; assert.ok(B.fromM < B.toM && B.second[0] < B.second[1]); assert.equal(S.lampRise.flood[0].asset, 'gs_basilica');
});

test('a procession in costume: whole figures, everyone with room, the band and the altar among them', async () => {
  const { KINDS, feastShape } = await import('../js/world/toolbox/life/figures/feast.js'); for (const k of KINDS) for (const far of [false, true]) { const q = feastShape(k, far); assert.ok(q.triangles > 100 && q.triangles < (far ? 2200 : 9000), `${k} ${q.triangles}`); for (const a of [q.position, q.normal, q.color, q.aP]) assert.ok(a.every(Number.isFinite), k); let low = 1; for (let i = 1; i < q.position.length; i += 3) low = Math.min(low, q.position[i]); assert.ok(low > -.03, `${k} stands on the ground`); }
  const c = S.procession[0]; let n = 7; const P = costumed(c, () => (n = n * 16807 % 2147483647) / 2147483647); for (const k of ['altar', 'tuba', 'drum', 'giantess', 'giant', 'lady']) assert.ok(P.some((p) => p.kind === k), k); assert.ok(P.length > 400);
  const big = P.filter((p) => p.big); for (const b of big) for (const p of P) if (p !== b && p.side === b.side) assert.ok(Math.abs(p.m0 - b.m0) > 1.2, `${p.kind} in the ${b.kind}`);
});
test('stones that keep their own light take no other lamp', () => { const src = 'varying vec3 vKw;\nvoid main() { diffuseColor.rgb *= vC4.rgb * vC4.a;\n#include <opaque_fragment>\n}', out = withStone(src, true); assert.match(out, /uniform float uStT/); assert.ok(out.indexOf('diffuseColor.rgb = vec3(0.)') < out.indexOf('#include <opaque_fragment>')); });

test('the lamps go down before the tunnel of candles and the candles catch ahead of the rider, never back', async () => {
  const { wakeAt } = await import('../js/world/toolbox/effects/candle-wake.js'), { trackAt } = await import('../js/engine/ride-light.js'), c = S.candleWake; assert.deepEqual(wakeAt(c.atM - 200, c), { dip: 1, reach: 1e5 });
  assert.ok(wakeAt(c.atM - 4, c).dip < .2); assert.ok(wakeAt(c.atM + 120, c).dip > .99); let was = 0; for (let s = c.atM; s < c.toM; s += 5) { const r = wakeAt(s, c).reach; assert.ok(r >= was && r > s - c.atM, 'the rider is never in the dark'); was = r; } assert.ok(was > c.toM - c.atM + 60, 'the square is lit when it comes in sight');
  assert.equal(trackAt([[0, 1], [10, 3]], 5), 2); assert.equal(trackAt([[0, 1], [10, 3]], 99), 3);
});
