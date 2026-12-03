// [osn-f] Osnabrück's north-german buildings (buildingKit.style "north-german": structures/buildings/north-german.js):
// planning checks on the real footprints. Geometry is checked by eye (npm run snap -- osnabrueck@7600 …).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildCatalogRoute } from '../js/routes.js';
import { makeProjection, makeRouteIndex } from '../js/world/geo.js';
import { makeCityLandscape, cityStreets } from '../js/world/toolbox/city/landscape.js';
import { planCityHomes } from '../js/world/toolbox/structures/buildings/kit.js';
import { northGerman } from '../js/world/toolbox/structures/buildings/north-german.js';
import { Writer, NullWriter, assemble } from '../js/world/toolbox/structures/buildings/assemble.js';
import { S } from '../js/world/toolbox/structures/buildings/presets.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url));
const it = JSON.parse(read('routes/catalog.json')).find((x) => x.id === 'osnabrueck');
const rt = buildCatalogRoute(read(it.file).toString(), it);
const sc = JSON.parse(read(it.scene)); sc.city = JSON.parse(read(sc.cityData)); rt.scene = sc;

function plan() {
  let a2 = Infinity, b2 = -Infinity, c2 = Infinity, d2 = -Infinity;
  for (let i = 0; i < rt.lat.length; i++) { a2 = Math.min(a2, rt.lat[i]); b2 = Math.max(b2, rt.lat[i]); c2 = Math.min(c2, rt.lon[i]); d2 = Math.max(d2, rt.lon[i]); }
  const pr = makeProjection((a2 + b2) / 2, (c2 + d2) / 2), ix = makeRouteIndex(rt, pr);
  const L = makeCityLandscape(sc, pr, ix, rt);
  const B = sc.city.buildings, D = L.decoded;
  const u8 = (t) => Uint8Array.from(Buffer.from(t, 'base64')).buffer;
  const h = new Uint16Array(u8(B.h)), starts = new Uint32Array(u8(B.starts)), xy = new Int16Array(u8(B.xy));
  const buildings = [];
  for (let k = 0; k < B.count; k++) buildings.push({ k, ring: D.points(xy, starts[k], starts[k + 1]), h: h[k] / 10, kind: B.kind[k], name: B.names[k] || '', tags: B.tags?.[k] });
  const city = { buildings, streets: cityStreets(L, ix, rt), index: ix, route: rt, data: sc.city, D, landscape: { decoded: { proj: pr } } };
  const ng = northGerman(city, sc.buildingKit);
  const res = planCityHomes(city, ng.cfg, ng.classify);
  const c = pr.toLocal(...ng.cfg.centre);
  return { ...res, ng, buildings, c, L };
}
const P = plan();
const R0 = P.plan.buildings;
const dist = (R) => Math.hypot(R.x - P.c.x, R.z - P.c.z);

test('north-german: the kit draws every ordinary building (not the towers, car parks or heroes), the same every time', () => {
  const ordinary = P.buildings.filter((b) => [0, 1, 2, 3, 7].includes(b.kind)).length;
  assert.ok(R0.length > ordinary * .97, `${R0.length} of ${ordinary} planned`);
  assert.ok(!R0.some((R) => P.buildings[R.key].kind === 4 || P.buildings[R.key].kind === 5 || P.buildings[R.key].kind === 8), 'no towers or car parks');
  const again = plan().plan.buildings;
  assert.equal(again.length, R0.length);
  for (let i = 0; i < R0.length; i += 37) {
    const a = R0[i], b = again[i];
    assert.deepEqual([a.key, a.archetype, a.form, a.wall, a.roof, a.floors, a.roofColor, a.scheme.wall], [b.key, b.archetype, b.form, b.wall, b.roof, b.floors, b.roofColor, b.scheme.wall]);
  }
});

test('north-german: the Altstadt is steep pitched roofs, plaster, brick and sandstone, some Fachwerk, shops below', () => {
  const alt = R0.filter((R) => dist(R) < 480 && R.archetype !== 'shed');
  assert.ok(alt.length > 300, `${alt.length} Altstadt buildings`);
  const pitched = alt.filter((R) => R.form !== 'flat').length / alt.length;
  assert.ok(pitched > .85, `${(pitched * 100).toFixed(0)}% pitched`);
  const steep = alt.filter((R) => R.form !== 'flat' && R.archetype === 'village');
  assert.ok(steep.every((R) => R.pitch * 180 / Math.PI >= 38 || R.style.maxRiseM), 'town houses steep');
  assert.ok(steep.filter((R) => R.pitch * 180 / Math.PI >= 45).length > steep.length * .6, 'most town houses at 45° or more');
  const walls = new Set(alt.map((R) => R.wall));
  for (const s of [S.RENDER, S.BRICK, S.ASHLAR]) assert.ok(walls.has(s), `wall ${s}`);
  assert.ok(alt.some((R) => R.upper === S.TIMBER), 'some Fachwerk');
  assert.ok(alt.filter((R) => R.shop).length > 40, 'shopfronts');
  assert.ok(alt.every((R) => R.roof !== S.R_CORR && R.roof !== S.R_ASPHALT), 'no tin or asphalt roofs');
});

test('north-german: the inner ring is Gründerzeit blocks (hipped and mansard roofs, cornices), the outer districts brick houses and halls', () => {
  const inner = R0.filter((R) => dist(R) >= 480 && dist(R) < 1500 && R.archetype === 'block');
  assert.ok(inner.some((R) => R.form === 'mansard') && inner.some((R) => R.form === 'hip'), 'hip and mansard');
  assert.ok(inner.filter((R) => R.cornice).length > inner.length * .3, 'cornices');
  assert.ok(inner.filter((R) => R.floors >= 4).length > inner.length * .4, '4–5 storeys');
  const outer = R0.filter((R) => dist(R) >= 1500);
  const houses = outer.filter((R) => R.archetype === 'cottage' || R.archetype === 'village');
  assert.ok(houses.filter((R) => R.wall === S.BRICK).length > houses.length * .45, 'brick houses');
  assert.ok(houses.filter((R) => !P.buildings[R.key].tags?.lv).every((R) => R.floors <= 3), 'low houses (untagged)');
  assert.ok(outer.some((R) => R.archetype === 'works' && R.wall === S.METAL), 'steel halls');
});

test('north-german: the map tags win (levels, roof shape, material, colours)', () => {
  let n = 0;
  for (const R of R0) {
    const t = P.buildings[R.key].tags; if (!t) continue;
    if (t.lv >= 1 && t.lv < 30 && !['church', 'works'].includes(R.archetype)) { assert.equal(R.floors, Math.round(t.lv), `levels ${R.key}`); n++; }
    if (t.rs === 'flat' && R.rects.length) assert.equal(R.form, 'flat');
    if (t.mat === 'brick') assert.equal(R.wall, S.BRICK);
  }
  assert.ok(n > 500, `${n} buildings with levels`);
});

test('north-german: every building assembles, finite and within its triangle budget', () => {
  const flat = { heightAt: () => 0 };
  const w = new Writer(1 << 16), nul = new NullWriter();
  const list = R0.filter((_, i) => i % 3 === 0);
  for (const R of list) assemble(R, w, nul, flat);
  for (let i = 0; i < w.n * 3; i++) assert.ok(Number.isFinite(w.pos[i]), 'finite positions');
  for (let i = 0; i < w.ni; i++) assert.ok(w.idx[i] < w.n);
  assert.ok(w.triangles / list.length < 120, `${(w.triangles / list.length).toFixed(0)} triangles a building`);
  // ragged outlines: most get the pitched outline roof
  const ol = R0.filter((R) => R.outline);
  const w2 = new Writer(1 << 12);
  let pitched = 0;
  for (const R of ol) { const before = w2.n; assemble(R, w2, nul, flat); let up = 0; for (let i = before; i < w2.n; i++) if (w2.surf[i * 4 + 3] === R.roof && w2.nor[i * 3 + 1] > 20 && w2.nor[i * 3 + 1] < 120) up++; if (up) pitched++; }
  assert.ok(pitched > ol.length * .5, `${pitched} of ${ol.length} outlines pitched`);
});
