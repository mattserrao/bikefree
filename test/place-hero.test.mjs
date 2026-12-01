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
  assert.equal(placeHero({ key: 'builtin-graph-nyc' }), `${PLACE_HERO_DIR}nyc.webp`);
  assert.equal(placeHero({ key: 'builtin-park-nowhere' }), null);
});

test('every listed picture is in the repo, and small', () => {
  for (const id of PLACE_HEROES) {
    const f = new URL(`../${PLACE_HERO_DIR}${id}.webp`, import.meta.url);
    assert.ok(existsSync(f), `${id}.webp`);
    assert.ok(statSync(f).size < 60 * 1024, `${id}.webp under 60 KB`);
  }
});
