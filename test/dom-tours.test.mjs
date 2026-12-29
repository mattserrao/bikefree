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
  await page.until(() => $('rvTours').querySelectorAll('.tc-card[data-tour]').length >= 10, 4000, 'the tours');
  const names = [...$('rvTours').querySelectorAll('.tc-card[data-tour] .tc-body > b')].map((h) => h.textContent);
  assert.deepEqual(names.slice(0, 32), ['Corsa delle Quattro Terre', 'Cali Classic', 'Vuelta de los Cóndores', 'Vuelta al Altiplano', 'Vuelta de los Cuatro Vientos', 'Kaze Tour', 'Tour of the Gods', 'Tour of the Long White Cloud', 'Tour of the Fjords', 'Tour of the High Passes', 'Cape Tour', 'Southern Cross Tour', 'Vuelta al Fin del Mundo', 'Dragon Tour', 'Tour of Ice and Ash', 'Rift Valley Tour', 'Tour of the Americas', 'Tour of the Isles', 'Tour of the Fire Islands', 'Tour de l’Atlas', 'Tour of the World Classics', 'Closed Circuit Tour', 'Tour of New Roads', 'Rockies tour', 'Silk Road Tour', 'Desert, Tea and Tundra', 'Fall Colors Tour', 'Tour of the Water Cities', 'Tour des Légendes', 'Alpine tour', 'West Coast tour', 'Upstate NY tour'], '([globe] the countries\' tours first, then the home island\'s five)');
  // (the Alpine tour's stages: on its card's back)
  $('rvTours').querySelector('.tc-card[data-tour="alpine"]').click();
  const back = doc.querySelector('.tf[data-tour="alpine"] .tf-back');
  assert.match(back.textContent, /Les 21 Virages/);
  assert.match(back.textContent, /Le Bourg-d'Oisans/);
  doc.querySelector('.tf [data-tf-close]').click();
  await page.until(() => !doc.querySelector('.tf'), 2000, 'closed');
  assert.equal($('rvCont').hidden, true, 'no tour under way');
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
  assert.equal($('rvCont').hidden, true, 'no continue bar');
  assert.deepEqual(page.errors.map(String), []);
});

test('[1.2.0] the Tours tab: rows that scroll sideways (Around the world, the home island, Your tours with Create a tour); a card flips open with its stages, settings and Start', async () => {
  $('homeLink').click();
  doc.querySelector('.hub-mode[data-view="races"]').click();
  doc.querySelector('[data-rtab="tours"]').click();
  await page.until(() => $('rvTours').querySelectorAll('.tc-card[data-tour]').length >= 9, 4000, 'the tours');
  assert.deepEqual([...$('rvTours').querySelectorAll('.tc-rh h3')].map((h) => h.textContent), ['Around the world', 'Côte des Brumes · home island', 'Your tours']);
  assert.ok($('rvTours').querySelector('[data-tf-create]'), 'Create a tour');
  for (const card of $('rvTours').querySelectorAll('.tc-card[data-tour]')) assert.ok(card.querySelector('.tc-pic img')?.getAttribute('src'), `${card.dataset.tour}: a picture`);
  assert.match($('rvTours').querySelector('[data-tour="tour-kerbrume"] img').getAttribute('src'), /longvalley\/lv-kerbrume-classic\.webp$/);
  const grand = $('rvTours').querySelector('[data-tour="grand-tour-brumes"]');
  assert.equal(grand.querySelectorAll('.tc-dots i').length, 8, 'a bar per stage');
  assert.match(grand.textContent, /Not started/);
  grand.click();
  const f = doc.querySelector('.tf[data-tour="grand-tour-brumes"]');
  assert.ok(f, 'the card flipped open');
  assert.equal(f.querySelectorAll('.tb-st li').length, 8);
  assert.match(f.textContent, /Grand Tour des Brumes champion jersey/);
  assert.match(f.textContent, /finisher’s socks/);
  assert.ok(f.querySelector('[data-tf-go]'));
  f.querySelector('[data-tp="difficulty"] [data-v="hard"]').click();
  assert.ok(f.querySelector('[data-tp="difficulty"] [data-v="hard"]').classList.contains('on'), 'a setting kept for this tour');
  f.querySelector('[data-tp="difficulty"] [data-v="medium"]').click();
  page.window.document.dispatchEvent(new page.window.KeyboardEvent('keydown', { key: 'Escape' }));
  await page.until(() => !doc.querySelector('.tf'), 2000, 'closed');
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
  const old = newTour({ id: 'vuelta-al-valle', name: 'Cali Classic', stages: [{ item: 'builtin-park-km18', name: 'KM18' }, { item: 'builtin-park-picodeaguila', name: 'Pico de Águila' }] },
    { size: 20, mode: 'teams', difficulty: 'medium', plan: 'protect', role: 'leader', ftp: 200, seed: 99 });
  Object.assign(old, { stage: 1, gc: { you: 3000, b1: 3010 }, names: { b1: 'A' }, results: [{ stage: 0, winner: 'you', userPlace: 1, field: 20 }], fatigue: { b1: 0.97 } });
  page.window.localStorage.setItem(`bikefree.tours.v1.${profiles.active?.id || 'local'}`, JSON.stringify({ active: old, mine: [], history: [] }));
  $('homeLink').click();
  await page.until(() => $('hubCont').querySelector('[data-tour-go]'), 4000, 'the continue card');
  assert.match($('hubCont').textContent, /Today's ride · Continue Cali Classic/, '[1.0.2] "Today\'s ride" on the home screen');
  assert.match($('hubCont').textContent, /Stage 2 of 2 · Pico de Águila/);
  assert.ok($('hubCont').querySelector('[data-tour-go]'), 'one click to ride it');
  assert.match($('rvCont').textContent, /Continue Cali Classic · Stage 2 of 2/, 'the Races section keeps its bar');
  assert.equal(activeTour().stages[1].item, 'builtin-park-picodeaguila');
  assert.ok(TOUR_BY_ID['vuelta-al-valle'], 'its tour still known (its kit and XP)');
  const { raceRoutes } = await import('../js/app/races-view.js');
  assert.ok(raceRoutes().some((r) => r.id === activeTour().stages[1].item), 'its next stage\'s route still there');
  page.window.localStorage.removeItem(`bikefree.tours.v1.${profiles.active?.id || 'local'}`);
  assert.deepEqual(page.errors.map(String), []);
});

test('[1.2.0] progress on the cards: the tour under way (stage bars, its placings, the field locked until Start over), a tour finished twice (its best, finished 2×)', async () => {
  const { newTour } = await import('../js/race/stage-race.js');
  const { TOUR_BY_ID } = await import('../js/race/tours.js');
  const key = `bikefree.tours.v1.${profiles.active?.id || 'local'}`;
  const t = newTour(TOUR_BY_ID['grand-tour-brumes'], { size: 30, mode: 'teams', difficulty: 'medium', plan: 'protect', role: 'leader', ftp: 200, seed: 3 });
  Object.assign(t, { stage: 2, gc: { you: 3000, b1: 2990 }, names: { b1: 'A' }, results: [{ stage: 0, userPlace: 3, field: 30 }, { stage: 1, userPlace: 5, field: 30 }] });
  page.window.localStorage.setItem(key, JSON.stringify({ active: t, mine: [], history: [
    { id: 'tour-pic', name: 'Tour du Pic', at: 1, gcPlace: 4, jerseys: [], stageWins: 0, stages: [6, 4] },
    { id: 'tour-pic', name: 'Tour du Pic', at: 2, gcPlace: 1, jerseys: ['montana'], stageWins: 1, stages: [2, 1] }] }));
  $('homeLink').click();
  doc.querySelector('.hub-mode[data-view="races"]').click();
  doc.querySelector('[data-rtab="tours"]').click();
  await page.until(() => $('rvTours').querySelector('.tc-card[data-tour="grand-tour-brumes"] .tc-badge'), 4000, 'the cards');
  const g = $('rvTours').querySelector('.tc-card[data-tour="grand-tour-brumes"]');
  assert.match(g.querySelector('.tc-badge').textContent, /Under way/);
  assert.equal(g.querySelectorAll('.tc-dots i.d').length, 2, 'two stages ridden');
  assert.equal(g.querySelectorAll('.tc-dots i.n').length, 1, 'the next');
  const pic = $('rvTours').querySelector('.tc-card[data-tour="tour-pic"]');
  assert.match(pic.querySelector('.tc-badge').textContent, /Won/);
  assert.match(pic.textContent, /finished 2×/);
  assert.match(pic.textContent, /Mountains/);
  g.click();
  const f = doc.querySelector('.tf[data-tour="grand-tour-brumes"]');
  const rows = [...f.querySelectorAll('.tb-st li')];
  assert.match(rows[0].textContent, /3rd/); assert.match(rows[1].textContent, /5th/); assert.match(rows[2].textContent, /Next/);
  assert.ok(f.querySelector('[data-tp="mode"] button').disabled && f.querySelector('#tpSize').disabled && f.querySelector('[data-tp="difficulty"] button').disabled, 'the field locked');
  assert.ok(!f.querySelector('[data-tp="plan"] button').disabled, 'the team plan isn\'t');
  assert.match(f.querySelector('[data-tf-go]').textContent, /Ride stage 3|Pair your trainer/);   // ([1.6.2] it pairs, not a dead button)
  f.querySelector('[data-tf-restart]').click();   // (confirm: yes)
  assert.equal(f.querySelector('#tpSize').disabled, false, 'Start over: the field unlocked');
  assert.equal(JSON.parse(page.window.localStorage.getItem(key)).active, null);
  f.querySelector('[data-tf-close]').click();
  page.window.localStorage.removeItem(key);
  assert.deepEqual(page.errors.map(String), []);
});
