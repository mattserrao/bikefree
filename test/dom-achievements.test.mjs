// [11 Dec] Timed segments and achievements in the page (js/app/segments-ui.js, test/dom-app.mjs): the menu's Achievements
// panel lists every map's achievements and segments (Long Valley's, a scene route's) (your bests: none yet), the ride's banner starts hidden, and the
// summary's segments table stays hidden with no segments ridden.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { bootApp } from './dom-app.mjs';

const cities = JSON.parse(readFileSync(new URL('../routes/cities/index.json', import.meta.url), 'utf8'));
const page = await bootApp({ files: { 'routes/cities/index.json': { ...cities, cities: cities.cities.filter((c) => c.id === 'longvalley') } } });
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
  const index = JSON.parse(readFileSync(new URL('../routes/cities/segment-maps.json', import.meta.url), 'utf8')); index.maps = index.maps.filter((m) => !m.retired);   // ([retired routes] theirs only for who earned something)
  await page.until(() => list.querySelectorAll('.ach-map').length === index.maps.length, 8000, 'every map listed');
  const heads = [...list.querySelectorAll('.ach-map')];
  // ([features, 12 Dec] the map the menu is on first — Côte des Brumes here, the only city listed — then the rest in order)
  const here = $('achFold').dataset.map;
  assert.equal(here, 'longvalley');
  const order = [index.maps.find((m) => m.id === here), ...index.maps.filter((m) => m.id !== here)];
  assert.deepEqual(heads.map((h) => h.textContent.replace(/\s*\d+ \/ \d+$/, '').trim()), order.map((m) => m.name));
  assert.ok(heads[0].classList.contains('here'));
  const lv = heads.find((h) => /^Côte des Brumes/.test(h.textContent));
  assert.match(lv.textContent, /Côte des Brumes\s*0 \/ \d+/);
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

test('[features] the menu\'s Achievements fold: closed, the selected map\'s achievements and "n of m"; the button opens every map', async () => {
  $('achievements').close();
  const fold = $('achFold');
  await page.until(() => !fold.hidden && $('achFoldList').children.length, 8000, 'the fold filled');
  assert.equal(fold.open, false, 'closed by default');
  const doc = JSON.parse(readFileSync(new URL('../routes/cities/longvalley-achievements.json', import.meta.url), 'utf8'));
  assert.equal($('achFoldList').querySelectorAll('.ach').length, doc.achievements.length);
  assert.equal($('achFoldCount').textContent, `· 0 of ${doc.achievements.length}`);
  assert.equal($('achFoldSum').textContent, 'Côte des Brumes');
  $('achFoldAll').click();
  assert.equal($('achievements').open, true);
  await page.until(() => $('achList').querySelector('.ach-map.here'), 8000, 'the panel open on Côte des Brumes');
  assert.match($('achList').querySelector('.ach-map').textContent, /^Côte des Brumes/);
});

test('no online account set up: the account box says so, and the leaderboards show only your own times (no request to Supabase)', async () => {
  $('achievements').close();
  $('settingsBtn').click();
  assert.match($('acctBody').textContent, /isn't set up/);
  assert.equal($('sbUrl').value, '');
  $('settings').close();
  // a time of your own on Long Valley's first segment (this device)
  const { dataStore } = await import('../js/data/index.js');
  const defs = await dataStore().getSegments('longvalley');
  const me = page.bike.profiles.active;
  await dataStore().saveEffort({ userId: me.id, segmentId: defs[0].id, map: 'longvalley', elapsedS: 321.5 });
  $('achBtn').click();
  $('lbBtn').click();
  await page.until(() => $('leaderboard').open && $('lbMap').options.length > 1 && !/Loading/.test($('lbAch').textContent), 8000, 'the leaderboard open');
  $('lbMap').value = 'longvalley'; $('lbMap').dispatchEvent(new page.window.Event('change'));
  await page.until(() => /5:21\.5/.test($('lbTable').textContent), 8000, 'Long Valley\'s leaderboard');
  assert.equal($('lbMap').value, 'longvalley');
  assert.equal($('lbSeg').value, defs[0].id);
  assert.equal($('lbNote').hidden, false);
  assert.match($('lbNote').textContent, /Leaderboards need an online account/);
  const rows = [...$('lbTable').querySelectorAll('tbody tr')];
  assert.equal(rows.length, 1);
  assert.ok(rows[0].classList.contains('me'));
  assert.match(rows[0].textContent, /5:21\.5/);
  assert.match($('lbAch').textContent, /no achievements on this map yet/);
  // this month: the time is this month's
  $('leaderboard').querySelector('[data-period="month"]').click();
  await page.until(() => $('leaderboard').querySelector('[data-period="month"]').classList.contains('on'), 2000, 'the tab');
  await page.until(() => /5:21\.5/.test($('lbTable').textContent), 2000, 'this month\'s');
  // another segment: none of yours
  $('lbSeg').value = defs[1].id; $('lbSeg').dispatchEvent(new page.window.Event('change'));
  await page.until(() => /no times on it/.test($('lbTable').textContent), 2000, 'none on the other segment');
  assert.ok(!page.fetched.some((p) => /supabase|rest\/v1|auth\/v1/.test(p)), 'no request to Supabase');
  assert.deepEqual(page.errors.map(String), []);
});

test('[retired routes] what you earned on a route off the menu is still in the panel, marked as such; the other retired routes and the leaderboards stay clear of them', async () => {
  const { dataStore } = await import('../js/data/index.js');
  for (const d of ['achievements', 'leaderboard', 'settings']) if ($(d).open) $(d).close();
  await dataStore().unlockAchievement(page.bike.profiles.active.id, 'queenstown-stage', { at: Date.now() });
  const { openAchievements } = await import('../js/app/segments-ui.js'); await openAchievements();
  const heads = [...$('achList').querySelectorAll('.ach-map')].map((h) => h.textContent);
  assert.ok(heads.includes('Queenstown 1 earned · retired route'), heads.filter((h) => /Queens/.test(h)).join()); assert.ok(!heads.some((h) => /^(Ushuaia|Buttertubs|Franschhoek)/.test(h)));
  const sec = $('achList').querySelector('.ach-sec[data-place="queenstown"]'); assert.equal(sec.querySelectorAll('.ach').length, 1); assert.match(sec.textContent, /Lakes District Dash finisher/); assert.ok(!sec.querySelector('[data-go]'), 'nothing there to open');
  $('achievements').close(); $('lbBtn').click(); await page.until(() => $('lbMap').options.length > 5, 8000, 'the leaderboard maps'); assert.ok(![...$('lbMap').options].some((o) => ['queenstown', 'ushuaia', 'windypoint'].includes(o.value)));
  assert.deepEqual(page.errors.map(String), []);
});
