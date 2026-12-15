// [features, 12 Dec 2026] XP and races in the page (test/dom-app.mjs): a ride's XP shows in the summary and counts only
// when the ride is saved (a discarded ride earns nothing); the menu shows the level; a race against bots set up in Ride
// options runs with the ride (the field in the 3D world's source, the HUD's place, the user's draft into the session) and
// its placings reach the summary.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';
import { fakeWorld } from './fake-world.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $ } = page;
const { session, profiles } = page.bike;
after(() => page.restore());
const { dataStore } = await import('../js/data/index.js');
const { rideJournal } = await import('../js/app/segments-ui.js');

async function startBigSur() {
  if (!$('routeCards').querySelector('.rcard[data-id="builtin-park-bigsur"]')) $('pmBack')?.click();
  $('routeCards').querySelector('.rcard[data-id="builtin-park-bigsur"]').click();
  await page.until(() => { const r = page.menu.routeCache.get('builtin-park-bigsur'); return r && page.loading.previewRoute === r && $('pvTitle').dataset.full === r.name; }, 8000, 'Big Sur');
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  $('startBtn').click();
  await page.until(() => $('loadScreen').hidden, 8000, 'the loading screen');
}
async function finishWith(button) {
  $('pauseBtn').click();
  await page.until(() => !$('pauseOverlay').hidden, 2000, 'the pause card');
  $('finishBtn').click();
  assert.ok($('summary').open);
  const xp = $('sumXp').textContent;
  $(button).click();
  await page.until(() => !$('setup').hidden, 4000, 'back on the menu');
  return xp;
}

test('XP: the summary shows the ride\'s XP; a discarded ride earns nothing, a saved one counts; the menu shows the level', async () => {
  assert.deepEqual(page.errors.map(String), [], 'errors while booting');
  await page.until(() => !$('xpLine').hidden, 4000, 'the menu\'s level line');
  assert.match($('xpLine').textContent, /Level 1/);
  const u = profiles.active.id;
  assert.equal((await dataStore().getXp(u)).xp, 0);
  await startBigSur();
  await page.pedal(400, { kph: 36, rpm: 90, watts: 300 });   // (over a km)
  assert.ok(session.distanceM > 1000, `ridden ${session.distanceM} m`);
  const shown = await finishWith('sumDiscard');
  assert.match(shown, /\+\d+ XP/);
  assert.match(shown, /km ridden/);
  await page.settle(20);
  assert.equal((await dataStore().getXp(u)).xp, 0, 'a discarded ride earns nothing');
  assert.deepEqual(rideJournal.rides(), [], 'nothing left provisional');

  await startBigSur();
  await page.pedal(400, { kph: 36, rpm: 90, watts: 300 });
  const km = Math.floor(session.distanceM / 1000);
  const saved = await finishWith('sumSave');
  const plus = Number(/\+([\d,]+) XP/.exec(saved)[1].replace(/,/g, ''));
  assert.ok(plus >= km * 3, `+${plus} XP for ${km} km`);   // ([1.2.1] 3 a km, and 6 a moving minute)
  await page.until(async () => (await dataStore().getXp(u)).xp === plus, 4000, 'the award saved');
  await page.until(() => new RegExp(`${plus.toLocaleString('en-US')} XP`).test($('xpLine').textContent), 4000, 'the menu\'s total');
  assert.deepEqual(page.errors.map(String), []);
});

test('a race: set up in the Races section, the field in the world, the place on the HUD, the draft in the session, the placings in the summary', async () => {
  // [home, 14 Dec] Home › Races › Single race: Big Sur, 12 riders, Teams, Hard (no longer in Ride options)
  assert.equal($('raceSeg'), null, 'no race in Ride options');
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  $('homeLink').click();
  page.window.document.querySelector('.hub-mode[data-view="races"]').click();
  assert.equal($('setup').dataset.view, 'races');
  assert.equal($('crumbName').textContent, 'Races');
  await page.until(() => $('rvRoutes').querySelector('[data-id="builtin-park-bigsur"]'), 4000, 'the routes');
  $('rvRoutes').querySelector('[data-id="builtin-park-bigsur"]').click();
  const field = $('rvField');
  field.querySelector('[data-set="mode"] [data-v="teams"]').click();
  field.querySelector('[data-set="difficulty"] [data-v="hard"]').click();
  const size = field.querySelector('#rvSize'); size.value = '12'; size.dispatchEvent(new page.window.Event('change', { bubbles: true }));
  assert.match(field.textContent, /Riders: 12/);
  assert.match(field.querySelector('#rvStart').textContent, /Start race: Big Sur/);
  field.querySelector('#rvStart').click();
  await page.until(() => page.bike.race && $('loadScreen').hidden, 8000, 'the race loaded');
  const race = page.bike.race;
  assert.ok(race, 'a race');
  assert.equal(race.riders.length, 12);
  assert.equal(race.mode, 'teams');
  const w = fakeWorld.instances.at(-1);
  assert.equal(w.raceSource().length, 11, 'the 11 bots in the world');
  await page.pedal(60, { kph: 34, rpm: 90, watts: 220 });
  assert.equal(race.phase, 'race', 'past the start line');
  assert.equal($('hRace').hidden, false);
  assert.match($('hRace').textContent, /\d+ \/ 12/);
  assert.equal(session.draft, race.userDraft);
  // a short race: the finish brought near (Big Sur rides on past it: the ride itself doesn't end there)
  const s0 = race.user.s; race.finishM = race.user.s + 40;
  await page.pedal(30, { kph: 34, rpm: 90, watts: 220 });
  assert.ok(session.routeFinishM == null && session.route.closed, 'a loop: the ride goes on past the race\'s finish');
  assert.ok(race.user.finishT != null, `the user finished (${s0} → ${race.user.s}, ${race.phase}, ${session.running}, ${page.bike.race === race})`);
  // [features] the results pop up by themselves a few seconds after the line: placings at the top, the .fit offered
  const { RESULTS_AFTER_S } = await import('../js/app/race-ui.js');
  await page.until(async () => { await page.pedal(1, { kph: 34, rpm: 90, watts: 220 }); return $('summary').open; }, 8000, 'the results');
  assert.ok(RESULTS_AFTER_S >= 6 && RESULTS_AFTER_S <= 8);
  assert.match($('sumTitle').textContent, /^Race finished — \d+(st|nd|rd|th) of 12$/);
  const body = $('summary').querySelector('form');
  const kids = [...body.children];
  assert.ok(kids.indexOf($('sumRace')) < kids.indexOf($('sumGrid')), 'the placings above the stats');
  assert.equal($('sumRace').hidden, false);
  assert.match($('sumRace').textContent, /Race · \d+(st|nd|rd|th) of 12/);
  assert.ok($('sumRace').querySelectorAll('.rc-code').length >= 12, '[1.3.2] every rider\'s team code');
  assert.equal($('sumRace').querySelectorAll('tbody tr').length, 12);
  assert.ok($('sumSave').classList.contains('primary'), '[1.6.2] Save the main button');
  assert.match($('sumXp').textContent, /Race · \d+(st|nd|rd|th) of 12/, 'the placing\'s XP');
  // Keep riding: ride on; the results don't come back
  $('sumResume').click();
  await page.until(() => !$('summary').open, 2000, 'the summary closed');
  await page.pedal(20, { kph: 34, rpm: 90, watts: 220 });
  assert.equal($('summary').open, false, 'not reopened');
  assert.ok(page.bike.race, 'the race stays (finished)');
  $('pauseBtn').click();
  await page.until(() => !$('pauseOverlay').hidden, 2000, 'the pause card');
  $('finishBtn').click();
  assert.equal($('sumRace').hidden, false);
  $('sumDiscard').click();
  await page.until(() => !$('setup').hidden, 4000, 'back on the menu');
  assert.equal(page.bike.race, null, 'the race is over');
  assert.equal(session.draft, 0);
  // (the Routes menu's Start rides alone: no race armed)
  const { raceSetup } = await import('../js/app/race-ui.js');
  $('startBtn').dispatchEvent(new page.window.Event('click', { bubbles: true, cancelable: true }));
  assert.equal(raceSetup().on, false);
  assert.deepEqual(page.errors.map(String), []);
});

test('[1.2.1] a General achievement pays its XP once (one held before 1.2.1 too); a workout ridden to its end earns its line', async () => {
  const u = profiles.active?.id || 'local';
  const before = (await dataStore().getXp(u)).xp;
  await dataStore().unlockAchievement(u, 'general-everesting', { at: Date.now() });   // (held before: no award yet)
  const { checkGeneral } = await import('../js/app/general-ui.js');
  await checkGeneral();
  const paid = (await dataStore().getXpAwards(u)).filter((a) => a.id === 'xp-general-general-everesting');
  assert.equal(paid.length, 1); assert.equal(paid[0].xp, 1000);
  await checkGeneral();
  assert.equal((await dataStore().getXpAwards(u)).filter((a) => /^xp-general-/.test(a.id) && a.id === 'xp-general-general-everesting').length, 1, 'once');
  assert.ok((await dataStore().getXp(u)).xp >= before + 1000);
  // a workout's end
  const { noteWorkout, currentAward } = await import('../js/app/xp-ui.js');
  noteWorkout({ name: 'Sweet spot', minutes: 30 });
  const a = currentAward(0);
  assert.ok(!session.recorder?.startedAt || a.items.some((i) => i.kind === 'workout' && i.xp === 160), JSON.stringify(a.items));
  assert.deepEqual(page.errors.map(String), []);
});
