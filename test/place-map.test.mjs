// The Routes screen's places and regional carousels ([france, 15 Dec] owner: no map slices; a row of cards a region, Osnabrück
// in "Other", Alpe d'Huez in France, Côte des Brumes' painted map large on top).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildPlaces, countryOf, HOME_PLACE } from '../js/app/place-map.js';

const parks = JSON.parse(readFileSync(new URL('../routes/parks/index.json', import.meta.url), 'utf8'));
const cities = JSON.parse(readFileSync(new URL('../routes/cities/index.json', import.meta.url), 'utf8')).cities;
const catalog = () => buildPlaces([
  ...(parks.routes || parks).filter((r) => !r.retired && !r.area).map((r) => ({ ...r, id: `builtin-park-${r.id}` })),   // (as the menu: js/app/routes-menu.js)
  ...cities.map((c) => ({ city: true, baseId: `builtin-graph-${c.id}`, name: c.name, park: c.park, routes: [] })),
  { endless: true, id: 'endless', name: 'Endless' }, { custom: true, id: 'mine-1', name: 'My ride', group: 'My routes' }], cities);

test('places: one per key, each with its cards; a made-up place has no spot', () => {
  const places = buildPlaces([
    { id: 'alpedhuez', name: "Alpe d'Huez · Stage", park: 'Isère, France', outline: [[45.06, 6.03]] },
    { endless: true, id: 'endless', name: 'Endless' },
    { city: true, baseId: 'builtin-graph-cny', name: 'Central New York', park: 'New York' },
    { city: true, baseId: 'builtin-graph-cny', name: 'Central New York', park: 'New York', free: { id: 'x' } },
  ], [{ id: 'cny', at: [43.05, -76.15] }]);
  assert.equal(places.length, 3);
  const by = Object.fromEntries(places.map((p) => [p.key, p]));
  assert.equal(by.alpedhuez.name, "Alpe d'Huez"); assert.equal(by.alpedhuez.country, 'France');
  assert.equal(by['builtin-graph-cny'].cards.length, 2);
  const lv = catalog().find((p) => p.key === HOME_PLACE);
  assert.ok(lv && lv.at === null); assert.equal(lv.bubble, 'Fictional');
});

test('countries from a place\'s description', () => {
  assert.equal(countryOf('Osnabrück, Lower Saxony, Germany'), 'Germany');
  assert.equal(countryOf("Gap → Alpe d'Huez, French Alps (Tour de France 2026)"), 'France');
  assert.equal(countryOf('Somewhere new'), 'Abroad');
});

test('no map slices are left', () => {
  const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8'), css = readFileSync(new URL('../css/style.css', import.meta.url), 'utf8');
  assert.doesNotMatch(html + css, /pm-slice|pmHomeSlices|pm-eu/);
  assert.match(html, /id="routeCarousels"/);
});
