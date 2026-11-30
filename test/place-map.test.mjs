import { test } from 'node:test';
import assert from 'node:assert/strict';
import { geoAlbersUsa } from 'd3-geo';
import { albers, inLower48, buildPlaces, placeLabels } from '../js/app/place-map.js';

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
  assert.equal(by.alpedhuez.onMap, false); assert.equal(by.alpedhuez.bubble, 'France');
  assert.equal(by.endless.bubble, 'Anywhere');
  assert.equal(by['builtin-graph-cny'].cards.length, 2);
  assert.ok(inLower48(37.94, -119.79) && !inLower48(45.06, 6.03));
});

test('labels: two close pins take different sides', () => {
  const pins = [{ key: 'a', name: 'Hetch Hetchy', xy: [200, 300] }, { key: 'b', name: 'Big Sur', xy: [190, 330] }];
  placeLabels(pins, 1);
  const box = (p) => { const w = p.name.length * 7.4 + 20, h = 28, g = 13, [x, y] = p.xy;
    return { r: [x + g, y - h / 2, x + g + w, y + h / 2], l: [x - g - w, y - h / 2, x - g, y + h / 2], t: [x - w / 2, y - g - h, x + w / 2, y - g], b: [x - w / 2, y + g, x + w / 2, y + g + h] }[p.lbl]; };
  const [a, b] = pins.map(box);
  assert.ok(!(a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1]), `${pins[0].lbl} / ${pins[1].lbl} overlap`);
});
