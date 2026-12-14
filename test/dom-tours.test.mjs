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

test('the Races section opens on the tours: the prebuilt ones and the standings slot', async () => {
  $('homeLink').click();
  doc.querySelector('.hub-mode[data-view="races"]').click();
  assert.equal(doc.querySelector('[data-rtab="tours"]').getAttribute('aria-selected'), 'true');
  await page.until(() => $('rvTours').querySelectorAll('.tour').length >= 9, 4000, 'the tours');
  const names = [...$('rvTours').querySelectorAll('.tour h3')].map((h) => h.textContent);
  assert.deepEqual(names.slice(5, 9), ['Vuelta al Valle', 'Alpine tour', 'West Coast tour', 'Upstate NY tour'], '([brumes tours] after the five Côte des Brumes tours)');
  const alpine = $('rvTours').querySelector('[data-tour="alpine"]');
  assert.match(alpine.textContent, /Les 21 Virages/);
  assert.match(alpine.textContent, /Le Bourg-d'Oisans/);
  assert.equal($('hubCont').hidden, true, 'no tour under way');
  assert.deepEqual(page.errors.map(String), []);
});

test('a tour of your own: created, its one stage raced, scored, and its XP saved with the ride', async () => {
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  doc.querySelector('[data-rtab="build"]').click();
  await page.until(() => $('tbList')?.querySelector('[data-id="builtin-park-bigsur"]'), 4000, 'the builder (the shared route browser, [1.1.0])');
  $('tbName').value = 'Coast test'; $('tbName').dispatchEvent(new page.window.Event('input', { bubbles: true }));
  $('tbList').querySelector('[data-id="builtin-park-bigsur"]').click();
  assert.ok($('rvBuild').querySelector('.tb-stage [data-id="builtin-park-bigsur"]'), 'stage 1: Big Sur');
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

test('[brumes tours] the Tours tab: grouped by region, Côte des Brumes first, each card with a stage\'s picture; the grand tour\'s 8 stages', async () => {
  $('homeLink').click();
  doc.querySelector('.hub-mode[data-view="races"]').click();
  doc.querySelector('[data-rtab="tours"]').click();
  await page.until(() => $('rvTours').querySelectorAll('.tour').length >= 9, 4000, 'the tours');
  const groups = [...$('rvTours').querySelectorAll('.tour-group')].map((h) => h.textContent);
  assert.deepEqual(groups.slice(0, 4), ['Côte des Brumes', 'Colombia', 'France', 'United States']);
  for (const card of $('rvTours').querySelectorAll('.tour')) assert.ok(card.querySelector('img.tour-img')?.getAttribute('src'), `${card.dataset.tour}: a picture`);
  const grand = $('rvTours').querySelector('[data-tour="grand-tour-brumes"]');
  assert.equal(grand.querySelectorAll('.tour-st li').length, 8);
  assert.match(grand.textContent, /Grand Tour des Brumes champion jersey/);
  assert.match(grand.textContent, /finisher’s socks/);
  assert.match($('rvTours').querySelector('[data-tour="tour-kerbrume"] img').getAttribute('src'), /longvalley\/lv-kerbrume-classic\.webp$/);
  // (each Côte des Brumes stage one of the map's own routes: this page boots with no cities, so from the presets file)
  const { TOURS } = await import('../js/race/tours.js');
  const { readFileSync } = await import('node:fs');
  const lv = new Set(JSON.parse(readFileSync(new URL('../routes/cities/longvalley-presets.json', import.meta.url), 'utf8')).map((p) => `builtin-graph-${p.id}`));
  for (const t of TOURS.filter((x) => x.region === 'Côte des Brumes')) for (const st of t.stages) assert.ok(lv.has(st.item), `${t.name}: ${st.name} (${st.item}) is a route`);
  assert.deepEqual(page.errors.map(String), []);
});

test('[brumes tours] a tour under way, saved by the last version (v0.28.1\'s shape), still loads after the update: its continue bar and next stage', async () => {
  const { newTour } = await import('../js/race/stage-race.js');
  const { TOUR_BY_ID } = await import('../js/race/tours.js');
  const { activeTour } = await import('../js/app/tours-ui.js');
  // (v0.28.1 wrote this: the tour's own copy of its stages, its setup and standings — no region, image or grand fields)
  const old = newTour({ id: 'vuelta-al-valle', name: 'Vuelta al Valle', stages: [{ item: 'builtin-park-km18', name: 'KM18' }, { item: 'builtin-park-picodeaguila', name: 'Pico de Águila' }] },
    { size: 20, mode: 'teams', difficulty: 'medium', plan: 'protect', role: 'leader', ftp: 200, seed: 99 });
  Object.assign(old, { stage: 1, gc: { you: 3000, b1: 3010 }, names: { b1: 'A' }, results: [{ stage: 0, winner: 'you', userPlace: 1, field: 20 }], fatigue: { b1: 0.97 } });
  page.window.localStorage.setItem(`bikefree.tours.v1.${profiles.active?.id || 'local'}`, JSON.stringify({ active: old, mine: [], history: [] }));
  $('homeLink').click();
  await page.until(() => !$('hubCont').hidden, 2000, 'the continue bar');
  assert.match($('hubCont').textContent, /Today's ride · Vuelta al Valle/, '[1.0.2] "Today\'s ride" on the home screen');
  assert.match($('hubCont').textContent, /Stage 2 of 2 · Pico de Águila/);
  assert.ok($('hubCont').querySelector('[data-tour-go]'), 'one click to ride it');
  assert.match($('rvCont').textContent, /Continue Vuelta al Valle · Stage 2 of 2/, 'the Races section keeps its bar');
  assert.equal(activeTour().stages[1].item, 'builtin-park-picodeaguila');
  assert.ok(TOUR_BY_ID['vuelta-al-valle'], 'its tour still known (its kit and XP)');
  const { raceRoutes } = await import('../js/app/races-view.js');
  assert.ok(raceRoutes().some((r) => r.id === activeTour().stages[1].item), 'its next stage\'s route still there');
  page.window.localStorage.removeItem(`bikefree.tours.v1.${profiles.active?.id || 'local'}`);
  assert.deepEqual(page.errors.map(String), []);
});
