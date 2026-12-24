// The salt crust's geometry (route polish 2, 17 Dec 2026): its crest lies on the plates' edges, the track stays low.
import test from 'node:test';
import assert from 'node:assert/strict';
import { buildRidges, plate, toGround, saltNoise, saltH, PLATE_M, WARP, RIDGE_REACH } from '../js/world/toolbox/effects/salt-ridges.js';

test('plates are whole cells, and the ground point maps back to the pattern', () => {
  for (let k = 0; k < 400; k++) {
    const { c, poly } = plate(k * 37 - 5000, k * 11 - 900); assert.ok(poly.length >= 4 && poly.length <= 9);
    for (const p of poly) {
      assert.ok(Math.hypot(p[0] - c[0], p[1] - c[1]) < 1.3, 'a corner far from its plate');
      const [x, z] = toGround(...p), n = saltNoise(x * .9, z * .9);
      assert.ok(Math.hypot(x / PLATE_M + (n[0] - .5) * WARP - p[0], z / PLATE_M + (n[1] - .5) * WARP - p[1]) < .002);
    }
  }
});

test('crust: up to 14 cm high, low on the track, within its triangle budget', () => {
  const g = buildRidges(3, -2, { fine: true }); g.computeBoundingBox();
  assert.ok(g.boundingBox.max.y > .05 && g.boundingBox.max.y < .145, `${g.boundingBox.max.y}`);
  for (let k = 0; k < 500; k++) assert.ok(saltH(k * 3.1, k * 1.7, 0) < .015);
  const p = g.attributes.normal.array; let up = 0; for (let i = 1; i < p.length; i += 3) up += p[i] > 0 ? 1 : 0;
  assert.ok(up / (p.length / 3) > .97, 'the faces look up');
  const per = (fine) => buildRidges(0, 0, { fine }).index.count / 3 / 64, cell = .866 * PLATE_M ** 2;
  for (const [q, s] of Object.entries(RIDGE_REACH)) { const a = (r) => Math.PI * (r + 7) ** 2 / cell, n = a(s.fineM) * per(true) + (a(s.r) - a(s.fineM)) * per(false);
    assert.ok(n < { low: 130e3, balanced: 320e3, high: 520e3, ultra: 720e3 }[q], `${q}: ${Math.round(n)} triangles`); }
});
