// The red-rock range country's kits (models/outwest/country*.json, tools/blender/outwest/country.py) and its rock shapes: made for the free-ride map Out West (gone since 24 Dec 2026), standing in Kanab Canyon and Butte Valley.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const KITS = ['models/outwest/country.json', 'models/outwest/country-sites.json', 'models/outwest/country-props.json'];

test('outwest kits: pass the asset lint (foot, scale, LODs, budget, names), three LODs each', async () => {
  const { lintKits } = await import('../tools/longvalley/asset_lint.mjs');
  assert.deepEqual(lintKits(KITS).findings.map((f) => `${f.check} ${f.kit} ${f.asset}: ${f.note}`), []);
  for (const k of KITS) {
    const kit = JSON.parse(readFileSync(k, 'utf8'));
    for (const name of Object.keys(kit.assets).filter((n) => !/-lod\d$/.test(n))) {
      assert.ok(kit.assets[`${name}-lod1`] && kit.assets[`${name}-lod2`], `${name}: lod1 and lod2`);
    }
  }
});

test('outwest landforms: a dune rises gently up-wind and drops steeply down-wind, sunk at its edges; a cliff band faces the road', async () => {
  const { duneGrid } = await import('../js/world/toolbox/landmarks/outwest-landforms.js');
  const d = duneGrid({ x: 0, z: 0, len: 120, wid: 60, h: 10, wx: 1, wz: 0 }, () => 0);
  const P = d.pos, at = (i, j) => P.slice((i * d.cols + j) * 3, (i * d.cols + j) * 3 + 3);
  const mid = d.rows >> 1, row = Array.from({ length: d.cols }, (_, j) => at(mid, j));
  const top = row.reduce((b, p, j) => (p[1] > row[b][1] ? j : b), 0);
  assert.ok(row[top][1] > 8 && row[0][1] < 0 && row[d.cols - 1][1] < 0, 'the crest ~h up, the edges sunk');
  const sl = (a, b) => Math.abs(row[b][1] - row[a][1]) / Math.abs(row[b][0] - row[a][0]);
  let stoss = 0, lee = 0;
  for (let j = 1; j <= top; j++) stoss = Math.max(stoss, sl(j - 1, j));
  for (let j = top + 1; j < d.cols; j++) lee = Math.max(lee, sl(j - 1, j));
  assert.ok(lee > stoss * 1.8 && lee < 1, `the slip face steeper (${lee.toFixed(2)}) than the stoss (${stoss.toFixed(2)}), under ~45°`);
  const { RockBuilder } = await import('../js/world/toolbox/landscape/redrock.js');
  for (const dir of [1, -1]) {   // (either way along the road: the wall's faces look out toward it, −z here)
    const R = new RockBuilder(), cols = Array.from({ length: 30 }, (_, k) => ({ x: dir * k * 25, z: 0, bx: 0, bz: 1, base: 0 }));
    R.cliffBand(cols, () => 0, { H: 60, depth: 100, seed: 3 });
    const m = R.mesh(null), n = m.geometry.attributes.normal, p = m.geometry.attributes.position;
    let out = 0, cnt = 0;
    for (let i = 0; i < n.count; i++) if (p.getY(i) > 30 && p.getY(i) < 55 && p.getZ(i) < 2) { out += n.getZ(i) < 0 ? 1 : 0; cnt++; }
    assert.ok(cnt > 20 && out / cnt > .8, `the wall's normals toward the road (dir ${dir}): ${out}/${cnt}`);
  }
});
