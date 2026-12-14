// [home, 14 Dec 2026] Tours in the page (PR B, js/app/tours-ui.js): the Races section opens on the tours; a tour of your
// own (one stage, Big Sur) is created, started and ridden: the stage is a race on the tour's field with its checkpoints, its
// results scored into the tour, the tour's end carried into the ride's XP (saved with the ride), the continue bar gone.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $ } = page;
const doc = page.window.document;
const { profiles } = page.bike;
after(() => page.restore());
const { dataStore } = await import('../js/data/index.js');

test('the Races section opens on the tours: the four prebuilt ones and the standings slot', async () => {
  $('homeLink').click();
  doc.querySelector('.hub-mode[data-view="races"]').click();
  assert.equal(doc.querySelector('[data-rtab="tours"]').getAttribute('aria-selected'), 'true');
  await page.until(() => $('rvTours').querySelectorAll('.tour').length >= 4, 4000, 'the tours');
  const names = [...$('rvTours').querySelectorAll('.tour h3')].map((h) => h.textContent);
  assert.deepEqual(names.slice(0, 4), ['Vuelta al Valle', 'Alpine tour', 'West Coast tour', 'Upstate NY tour']);
  const alpine = $('rvTours').querySelector('[data-tour="alpine"]');
  assert.match(alpine.textContent, /Les 21 Virages/);
  assert.match(alpine.textContent, /Le Bourg-d'Oisans/);
  assert.equal($('hubCont').hidden, true, 'no tour under way');
  assert.deepEqual(page.errors.map(String), []);
});

test('a tour of your own: created, its one stage raced, scored, and its XP saved with the ride', async () => {
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  doc.querySelector('[data-rtab="build"]').click();
  await page.until(() => $('tbStage0'), 4000, 'the builder');
  $('tbName').value = 'Coast test'; $('tbName').dispatchEvent(new page.window.Event('input', { bubbles: true }));
  $('tbStage0').value = 'builtin-park-bigsur'; $('tbStage0').dispatchEvent(new page.window.Event('change', { bubbles: true }));
  assert.match($('rvBuild').textContent, /1 stage/);
  $('tbStart').click();
  await page.until(() => page.bike.race && $('loadScreen').hidden, 8000, 'stage 1 loaded');
  assert.equal($('summary').open, false, 'no summary at the start');
  const race = page.bike.race;
  const { activeTour } = await import('../js/app/tours-ui.js');
  assert.equal(activeTour().name, 'Coast test');
  assert.equal(activeTour().stage, 0);
  assert.ok(Array.isArray(race.checkpoints));
  await page.pedal(60, { kph: 34, rpm: 90, watts: 230 });
  assert.equal(race.phase, 'race');
  assert.equal($('summary').open, false, 'no summary yet');
  assert.match($('hRace').textContent, /Coast test · stage 1 of 1/);
  race.finishM = race.user.s + 40;   // (a short stage: the line brought near)
  for (let i = 0; i < 30 && race.user.finishT == null; i++) await page.pedal(1, { kph: 34, rpm: 90, watts: 230 });
  assert.ok(race.user.finishT != null, `over the line (summary ${$('summary').open}: ${$('sumTitle').textContent})`);
  for (let i = 0; i < 20 && !$('summary').open; i++) await page.pedal(1, { kph: 34, rpm: 90, watts: 230 });
  assert.equal($('summary').open, true, 'the results');
  assert.equal(activeTour(), null, 'the tour over');
  assert.match($('sumRace').textContent, /Coast test · final standings/);
  assert.match($('sumXp').textContent, /Coast test · finished/);
  $('sumResume').click();
  await page.until(() => !$('summary').open, 2000, 'closed');
  $('pauseBtn').click();
  await page.until(() => !$('pauseOverlay').hidden, 2000, 'the pause card');
  $('finishBtn').click();
  $('sumSave').click();
  await page.until(() => !$('setup').hidden, 4000, 'back on the menu');
  const awards = await dataStore().getXpAwards(profiles.active.id);
  const tour = awards.flatMap((a) => a.items).find((i) => i.kind === 'tour');
  assert.ok(tour?.tour, 'the tour\'s end saved on its award');
  assert.equal(tour.tour.custom, true);
  assert.equal($('hubCont').hidden, true, 'no continue bar');
  assert.deepEqual(page.errors.map(String), []);
});
