// [11 Dec] Timed segments and achievements in the page (js/app/segments-ui.js, test/dom-app.mjs): the menu's Achievements
// panel lists every map's achievements and segments (Long Valley's, a scene route's) (your bests: none yet), the ride's banner starts hidden, and the
// summary's segments table stays hidden with no segments ridden.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { bootApp } from './dom-app.mjs';

const cities = JSON.parse(readFileSync(new URL('../routes/cities/index.json', import.meta.url), 'utf8'));
const page = await bootApp({ files: { 'routes/cities/index.json': { ...cities, cities: cities.cities.filter((c) => c.id === 'cny') } } });
const { $ } = page;
after(() => page.restore());

test('the Achievements panel: Long Valley\'s achievements, locked, with their progress, and the segments with no bests yet', async () => {
  assert.deepEqual(page.errors.map(String), [], 'errors while booting');
  assert.equal($('hKom').hidden, true);
  assert.equal($('sumSegs').hidden, true);
  $('achBtn').click();
  assert.equal($('achievements').open, true);
  await page.until(() => /Pèlerin/.test($('achList').textContent) && /Montée du Pic/.test($('achList').textContent), 8000, 'the panel filled');
  const list = $('achList');
  // (every map with segments or achievements: routes/cities/segment-maps.json — graph maps and scene routes)
  const index = JSON.parse(readFileSync(new URL('../routes/cities/segment-maps.json', import.meta.url), 'utf8'));
  await page.until(() => list.querySelectorAll('.ach-map').length === index.maps.length, 8000, 'every map listed');
  const heads = [...list.querySelectorAll('.ach-map')];
  assert.deepEqual(heads.map((h) => h.textContent.replace(/\s*\d+ \/ \d+$/, '').trim()), index.maps.map((m) => m.name));
  const lv = heads.find((h) => /^Long Valley/.test(h.textContent));
  assert.match(lv.textContent, /Long Valley\s*0 \/ \d+/);
  assert.equal(list.querySelectorAll('.ach.on').length, 0);
  const grid = lv.nextElementSibling, table = grid.nextElementSibling;
  const chapels = [...grid.querySelectorAll('.ach')].find((a) => /Pèlerin/.test(a.textContent));
  assert.match(chapels.textContent, /0 \/ 6/);
  const rows = [...table.querySelectorAll('tbody tr')].map((r) => r.textContent);
  assert.equal(rows.length, 13);
  assert.ok(rows.every((r) => /—\s*—$/.test(r.trim())), 'no bests yet');
  // (a scene route's: the Alpe's climbs and its 21 virages)
  const alpe = heads.find((h) => /^Alpe d'Huez/.test(h.textContent));
  assert.match(alpe.nextElementSibling.textContent, /Les 21 Virages[\s\S]*0 \/ 21/);
  assert.match(alpe.nextElementSibling.nextElementSibling.textContent, /Col du Noyer/);
  assert.deepEqual(page.errors.map(String), []);
});
