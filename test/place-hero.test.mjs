// [menu-map] each place's picture (js/app/place-hero.js): the ids map, and every listed picture is in routes/places/.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, statSync } from 'node:fs';
import { PLACE_HEROES, PLACE_HERO_DIR, placeHeroId, placeHero } from '../js/app/place-hero.js';

test('a place maps to its picture id', () => {
  assert.equal(placeHeroId({ key: 'builtin-graph-cny' }), 'cny');
  assert.equal(placeHeroId({ key: 'builtin-park-bigsur' }), 'bigsur');
  assert.equal(placeHeroId({ key: 'endless' }), 'endless');
  assert.equal(placeHeroId({ key: 'mine' }), null);
  assert.equal(placeHero({ key: 'builtin-park-centralpark' }), `${PLACE_HERO_DIR}centralpark.webp`);
  assert.equal(placeHero({ key: 'builtin-park-nowhere' }), null);
});

test('every listed picture is in the repo, and small', () => {
  for (const id of PLACE_HEROES) {
    const f = new URL(`../${PLACE_HERO_DIR}${id}.webp`, import.meta.url);
    assert.ok(existsSync(f), `${id}.webp`);
    assert.ok(statSync(f).size < 100 * 1024, `${id}.webp under 100 KB`);   // ([menu pictures, 21 Dec] 960 × 540 at the High setting: tools/menu_pictures.py)
  }
});

// [menu home, 11 Dec] each Long Valley route's own picture (tools/route_previews.mjs)
import { ROUTE_HEROES } from '../js/app/route-heroes.js';
import { routeHero } from '../js/app/place-hero.js';
import { readFileSync } from 'node:fs';
test('a preset route with a picture shows it; others fall back to the place', () => {
  const lv = { key: 'builtin-graph-longvalley' };
  const ids = ROUTE_HEROES.longvalley || [];
  if (ids.length) assert.equal(routeHero(lv, { preset: ids[0] }), `${PLACE_HERO_DIR}longvalley/${ids[0]}.webp`);
  assert.equal(routeHero(lv, { preset: 'no-such-route' }), null);
  assert.equal(routeHero(lv, null), null);
  assert.equal(routeHero({ key: 'mine' }, { preset: ids[0] }), null);
});
test('every Long Valley preset has its picture, in the repo and small', () => {
  const presets = JSON.parse(readFileSync(new URL('../routes/cities/longvalley.json', import.meta.url), 'utf8')).presets.map((p) => p.id);
  assert.deepEqual([...(ROUTE_HEROES.longvalley || [])].sort(), [...presets].sort(), 'tools/route_previews.mjs --map longvalley');
  for (const id of presets) {
    const f = new URL(`../${PLACE_HERO_DIR}longvalley/${id}.webp`, import.meta.url);
    assert.ok(existsSync(f), `${id}.webp`);
    assert.ok(statSync(f).size < 90 * 1024, `${id}.webp under 90 KB`);
  }
});
