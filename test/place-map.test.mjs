import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { geoAlbersUsa, geoConicEqualArea } from 'd3-geo';
import { albers, inLower48, buildPlaces, labelBoxes, placeLabels, euProject, onEuMap, countryOf, US_INSET } from '../js/app/place-map.js';
import { EU_MAP } from '../js/app/eu-map-data.js';

test('the runtime Albers matches d3 geoAlbersUsa (the map data was drawn with it)', () => {
  const d3 = geoAlbersUsa().scale(1300).translate([487.5, 305]);
  for (const [lat, lon] of [[37.946, -119.788], [43.05, -76.15], [40.44, -79.99], [25.8, -80.2], [47.6, -122.3], [44.9, -68.7]]) {
    const [x, y] = albers(lat, lon), [dx, dy] = d3([lon, lat]);
    assert.ok(Math.hypot(x - dx, y - dy) < 0.5, `${lat},${lon}: ${x},${y} vs ${dx},${dy}`);
  }
});

test('places: lower-48 routes are pins, abroad and endless are bubbles, one place per key', () => {
  const cards = [
    { id: 'hetchhetchy', name: 'Hetch Hetchy · Round the Reservoir', park: 'Yosemite National Park, California', outline: [[37.94, -119.79]] },
    { id: 'alpedhuez', name: "Alpe d'Huez", park: 'Isère, France', outline: [[45.06, 6.03]] },
    { endless: true, id: 'endless', name: 'Endless' },
    { city: true, baseId: 'builtin-graph-cny', name: 'Central New York', park: 'New York' },
    { city: true, baseId: 'builtin-graph-cny', name: 'Central New York', park: 'New York', free: { id: 'x' } },
  ];
  const places = buildPlaces(cards, [{ id: 'cny', at: [43.05, -76.15] }]);
  assert.equal(places.length, 4);
  const by = Object.fromEntries(places.map((p) => [p.key, p]));
  assert.ok(by.hetchhetchy.onMap && by.hetchhetchy.xy);
  assert.equal(by.alpedhuez.onMap, false); assert.ok(by.alpedhuez.onEU && !by.alpedhuez.bubble); assert.equal(by.alpedhuez.country, 'France');
  assert.equal(by.endless.bubble, 'Anywhere');
  assert.equal(by['builtin-graph-cny'].cards.length, 2);
  assert.ok(inLower48(37.94, -119.79) && !inLower48(45.06, 6.03));
});

test('labels: two close pins take different sides', () => {
  const pins = [{ key: 'a', name: 'Hetch Hetchy', xy: [200, 300] }, { key: 'b', name: 'Big Sur', xy: [190, 330] }];
  placeLabels(pins, 1);
  const box = (p) => labelBoxes(p, 1)[p.lbl];
  const [a, b] = pins.map(box);
  assert.ok(!(a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1]), `${pins[0].lbl} / ${pins[1].lbl} overlap`);
});

test('the runtime Europe projection matches d3 geoConicEqualArea (the inset was drawn with it)', () => {
  const { p1, p2, lon0, lat0, k, tx, ty } = EU_MAP.proj;
  const d3 = geoConicEqualArea().parallels([p1, p2]).rotate([-lon0, 0]).center([0, lat0]).scale(k).translate([tx, ty]);
  for (const [lat, lon] of [[45.09, 6.07], [52.27, 8.05], [48.86, 2.35], [41.9, 12.5], [53.35, -6.26], [38.72, -9.14]]) {
    const [x, y] = euProject(lat, lon), [dx, dy] = d3([lon, lat]);
    assert.ok(Math.hypot(x - dx, y - dy) < 0.5, `${lat},${lon}: ${x},${y} vs ${dx},${dy}`);
  }
});

// the real catalog: every place lands where it should
const parks = JSON.parse(readFileSync(new URL('../routes/parks/index.json', import.meta.url), 'utf8'));
const cities = JSON.parse(readFileSync(new URL('../routes/cities/index.json', import.meta.url), 'utf8')).cities;
const catalog = () => buildPlaces([
  ...(parks.routes || parks).filter((r) => !r.retired && !r.area).map((r) => ({ ...r, id: `builtin-park-${r.id}` })),   // (as the menu: js/app/routes-menu.js)
  ...cities.map((c) => ({ city: true, baseId: `builtin-graph-${c.id}`, name: c.name, park: c.park, routes: [] })),
  { endless: true, id: 'endless', name: 'Endless' }, { custom: true, id: 'mine-1', name: 'My ride', group: 'My routes' }], cities);

test('Europe: Alpe d\'Huez and Osnabrück are pins inside the inset, with their countries; Long Valley is fictional', () => {
  const by = Object.fromEntries(catalog().map((p) => [p.key, p]));
  for (const [key, country] of [['builtin-park-alpedhuez', 'France'], ['builtin-park-osnabrueck', 'Germany']]) {
    const p = by[key];
    assert.ok(p.onEU && !p.onMap && !p.bubble, key);
    assert.equal(p.country, country);
    const [x, y] = p.xy;
    assert.ok(x > 20 && x < EU_MAP.width - 20 && y > 20 && y < EU_MAP.height - 20, `${key} at ${x},${y}`);
  }
  const lv = by['builtin-graph-longvalley'];
  assert.ok(lv && !lv.onEU && !lv.onMap && lv.at === null);
  assert.equal(lv.bubble, 'Fictional');
  assert.equal(by.endless.bubble, 'Anywhere');
  assert.equal(by.mine.bubble, 'Yours');
  assert.equal(countryOf('Osnabrück, Lower Saxony, Germany'), 'Germany');
  assert.equal(countryOf("Gap → Alpe d'Huez, French Alps (Tour de France 2026)"), 'France');
  assert.equal(countryOf('Somewhere new'), 'Abroad');
  assert.ok(!onEuMap(40.7, -74) && !onEuMap(21.3, -157.8) && onEuMap(47.37, 8.54));
});

test('the inset and the bubbles cover no US pin or label (laptop and phone widths)', () => {
  const overlap = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
  const box = (p, u) => labelBoxes(p, u)[p.lbl];
  const places = catalog(), pins = places.filter((p) => p.onMap);
  assert.ok(pins.length >= 6);
  for (const px of [600, 684, 900]) {   // (the US map's width on a laptop: the inset is in its corner)
    placeLabels(pins, px / 975, 975, 610, { blocks: [US_INSET] });
    for (const p of pins) {
      assert.ok(!overlap([p.xy[0] - 7, p.xy[1] - 7, p.xy[0] + 7, p.xy[1] + 7], US_INSET), `${p.name}'s pin under the inset`);
      assert.ok(!overlap(box(p, 975 / px), US_INSET), `${p.name}'s label (${p.lbl}) under the inset at ${px} px`);
    }
  }
  // ([menu tidy, 14 Dec] the places with no spot on a map — Endless, Your routes — are small links beside "+ Add a GPX
  // route" in the map's top corner, css/style.css .pm-tools, not a strip of bubbles under it)
  const css = readFileSync(new URL('../css/style.css', import.meta.url), 'utf8');
  assert.match(css, /\.pm-tools \{ position: absolute; left: 14px; top: 12px;/);
  assert.doesNotMatch(css, /\.pm-bubbles? \{/);
});

test('phone: no label hides another label or pin (the west coast: Big Sur and Hetch Hetchy)', () => {
  const overlap = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
  const pins = catalog().filter((p) => p.onMap);
  for (const px of [342, 372, 402, 600]) {   // (the US map's width on phones, and a small laptop)
    const u = 975 / px, em = px < 640 ? .85 : 1;
    placeLabels(pins, px / 975, 975, 610, { em });
    const B = pins.map((p) => labelBoxes(p, u, em)[p.lbl]);
    for (let i = 0; i < pins.length; i++) for (let j = 0; j < pins.length; j++) {
      if (i === j) continue;
      const q = pins[j].xy;
      assert.ok(!overlap(B[i], [q[0] - 7 * u, q[1] - 7 * u, q[0] + 7 * u, q[1] + 7 * u]), `${pins[i].name}'s label over ${pins[j].name}'s pin at ${px} px`);
      if (j > i) assert.ok(!overlap(B[i], B[j]), `${pins[i].name} / ${pins[j].name} labels overlap at ${px} px`);
    }
  }
});
