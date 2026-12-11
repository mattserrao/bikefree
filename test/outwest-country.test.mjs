// [11 Dec] Out West's range country (the map review: its rides 65–100 % empty): the Blender kit (tools/blender/outwest/
// country.py → models/outwest/country*.json), its placements (tools/outwest/country.py → the ow_country landmark in
// routes/cities/outwest-heroes.json) and the map's desert settings.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';

const KITS = ['models/outwest/country.json', 'models/outwest/country-sites.json', 'models/outwest/country-props.json'];
const heroes = JSON.parse(readFileSync('routes/cities/outwest-heroes.json', 'utf8'));
const country = heroes.landmarks.find((l) => l.model === 'ow_country');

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

test('outwest heroes: the range country is placed and its kits are listed', () => {
  assert.ok(country, 'ow_country landmark');
  for (const k of KITS) assert.ok(heroes.kits.includes(k), k);
  const names = new Set(KITS.flatMap((k) => Object.keys(JSON.parse(readFileSync(k, 'utf8')).assets)));
  for (const it of country.items) assert.ok(names.has(it.a), `${it.a} is in the kits`);
  for (const s of country.signs) assert.ok(names.has(s.a) && s.lines?.length, `${s.a} sign with its words`);
  assert.ok(country.items.filter((it) => it.fill !== false).length > 150, 'enough sites to fill the empty stretches');
  assert.ok(country.cross.length > 3 && country.cross.every((c) => c.a === 'ow_cattleguard' && c.c && c.d), 'cattle guards across the tracks');
  assert.ok(country.signs.some((s) => s.a === 'ow_milepost') && country.signs.some((s) => s.a === 'ow_townsign'), 'mileposts and town signs');
  // (not sights to ride to: tools/segments' achievements take the landmarks with a centre)
  for (const l of heroes.landmarks.filter((x) => /^ow_(country|landforms)$/.test(x.model))) assert.equal(l.center, undefined, l.model);
  const land = heroes.landmarks.find((l) => l.model === 'ow_landforms');
  assert.ok(land && land.cliffs.length >= 4 && land.dunes.length > 50, 'the canyon walls, the Vermilion Cliffs and the dunes');
  for (const c of land.cliffs) assert.ok(c.path.length === c.back.length && c.path.length === c.base.length && c.H > 20, 'a cliff band: its foot, its back direction and base per point');
  // (no Breton or Long Valley pieces in Utah)
  assert.ok(country.items.every((it) => it.a.startsWith('ow_')));
});

test('outwest: the desert settings (no fall leaves, packed-sand ways, sparser poles, no Pittsburgh shop rows)', () => {
  const map = JSON.parse(readFileSync('routes/cities/outwest.json', 'utf8'));
  assert.equal(map.effects.atmosphere.leaves, 0);
  assert.equal(map.profile.roadSand, true);
  assert.equal(map.profile.noShopRows, true);
  assert.ok(map.profile.poleStep >= 6);
  assert.ok(!/Kolob/.test(JSON.stringify(map.presets.map((p) => [p.name, p.note]))), 'no Zion road names on US 89');
});

test('outwest: every ride within its emptiness limits; the road surfaces lint clean', { skip: !existsSync('/usr/bin/python3') && 'no python' }, () => {
  try { execFileSync('python3', ['-c', 'import numpy, scipy'], { stdio: 'ignore' }); } catch { return; }
  execFileSync('python3', ['tools/qc_emptiness.py', '--map', 'outwest'], { stdio: 'pipe' });
  execFileSync('python3', ['tools/qc_surfaces.py', '--map', 'outwest'], { stdio: 'pipe' });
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
