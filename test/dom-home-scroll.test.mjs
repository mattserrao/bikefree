// [home, 29 Dec 2026] The scrolling home (js/app/home-rows.js), Workouts (js/app/workouts-view.js), a first ride's stamp from
// the finish to the passport, and the menu from the handlebars (js/app/menu-keys.js).
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp();
const { $ } = page, doc = page.document;
after(() => page.restore());
const { pageOf } = await import('../js/app/home-rows.js');
const { typeOf, shapeOf } = await import('../js/app/workouts-view.js');
const { parseWorkout } = await import('../js/workout.js');
const press = (b) => page.bike.ride.dispatchEvent(new CustomEvent('press', { detail: b }));

test('a new rider: something to ride first, then the empty passport; no long climbs', async () => {
  await page.until(() => $('homePass'), 6000, 'the passport');
  assert.deepEqual([...$('homeRows').querySelectorAll('h2')].map((h) => h.textContent), ['Under 30 minutes', 'Fill your passport']);
  assert.equal($('homeBook').querySelectorAll('.p-stamp.blank').length, 40, 'every country');
  assert.match($('homeBook').querySelector('button').textContent, /UNITED STATES/);
  const c = $('homeRows').querySelector('.h-card'); c.click();
  assert.ok($('routeDlg').open && $('routeDlg').textContent.includes(c.querySelector('b').textContent)); $('routeDlg').close();
  $('homeBook').querySelector('[data-stamp="KE"]').click(); await page.until(() => $('passportDlg').open, 3000, 'the book itself');
  assert.ok($('passBook').querySelector('[data-pass="KE"]').classList.contains('lit'), 'at that stamp\'s page'); $('passportDlg').close();
});

test('the strip of stamps: the newest stamp first, then places most riders know', () => {
  const c = (code, firstAt = null) => ({ code, name: code, been: !!firstAt, firstAt });
  assert.deepEqual(pageOf([c('AR'), c('FR', 5), c('IT'), c('NO', 9), c('US')]).map((x) => x.code), ['NO', 'FR', 'US', 'IT', 'AR']);
});

test('the menu from the handlebars: sideways another ride, down the page, A presses, B goes back; the ride is left alone', async () => {
  $('gate').hidden = true; $('setup').inert = false;   // (in, past the landing page)
  const on = () => [...$('hubCont').querySelectorAll('.td-dots button')].findIndex((b) => b.classList.contains('on'));
  press('navRight'); assert.equal(on(), 1); press('navLeft'); assert.equal(on(), 0);
  press('navDown'); assert.equal(doc.activeElement?.dataset?.view, 'routes');
  press('A'); await page.until(() => $('setup').dataset.view === 'routes', 3000, 'Routes'); assert.equal(page.bike.session.running, false);
  press('B'); assert.equal($('setup').dataset.view, 'home');
});

test('Workouts: a card per type, easy to hard, the test last; a route suggested, another one picked; Ride', async () => {
  doc.querySelector('.hub-mode[data-view="workouts"]').click();
  assert.deepEqual([...$('wvList').querySelectorAll('b')].map((b) => b.textContent), ['Easy', 'Endurance', 'Sweet spot', 'VO2 max', 'FTP test', 'Hour record']);
  $('wvList').querySelector('[data-wk="builtin-vo2-5x3"]').click();
  assert.match($('wkDlg').textContent, /50 min\s*5 × 3 min[\s\S]*Las Vegas/);
  $('wkDlg').querySelector('[data-change]').click(); $('wkDlg').querySelector('[data-road="tokyo"]').click();
  assert.match($('wkDlg').querySelector('.wv-road').textContent, /Tokyo/);
  if (!page.bike.trainer.connected) { $('trainerBtn').click(); await page.until(() => page.bike.trainer.connected, 5000, 'the trainer'); }
  $('wkDlg').querySelector('[data-wk-ride]').click();
  await page.until(() => page.bike.session.workoutOnRoute && !$('rideScreen').hidden && $('loadScreen').hidden, 15000, 'the ride');
  assert.match(page.bike.session.workout.name, /VO2/); assert.match(page.bike.session.route.name, /Tokyo/); assert.equal(page.bike.session.routeFinishM ?? null, null, 'no finish line: it ends with the workout');
});

test('the first ride in a country: its stamp at the finish, then first on the passport at home', async () => {
  await page.pedal(40);
  $('finishBtn').click();
  await page.until(() => $('summary').open && !$('sumStamp').hidden, 4000, 'the stamp');
  assert.equal($('sumStamp').getAttribute('aria-label'), 'Japan stamp');
  $('summary').close('save');
  await page.until(() => $('homeBook')?.querySelector('.p-stamp.inked'), 6000, 'inked at home');
  assert.equal($('setup').dataset.view, 'home');
  assert.match($('homePass').textContent, /Passport\s*1 of 40 countries/); assert.match($('homeBook').querySelector('.p-stamp').textContent, /JAPAN/);
  assert.equal($('homeRows').firstElementChild.id, 'homePass', 'the passport moves up');
  const { routeWorkoutNow } = await import('../js/app/workouts-ui.js'); assert.equal(routeWorkoutNow(), null, 'the workout does not stay on the route');
  assert.deepEqual(page.errors.map(String), []);
});

test('a workout file finds its type', () => {
  const w = (body, name = 'Mine') => parseWorkout(`<workout_file><name>${name}</name><workout>${body}</workout></workout_file>`, 'x.zwo');
  const s = (min, p) => `<SteadyState Duration="${min * 60}" Power="${p}"/>`;
  assert.deepEqual([w(s(40, 0.5)), w(s(60, 0.68)), w(s(20, 0.8)), w(s(20, 0.9)), w(s(8, 1) + s(5, 0.5) + s(8, 1)), w((s(2, 1.2) + s(2, 0.5)).repeat(5))].map(typeOf), ['Easy', 'Endurance', 'Tempo', 'Sweet spot', 'Threshold', 'VO2 max']);
  assert.equal(shapeOf(w(s(8, 1) + s(5, 0.5) + s(8, 1))), '2 × 8 min');
});

test('Workouts: the Hour record rides the velodrome\'s own hour; the velodrome has its picture wherever it is listed', async () => {
  $('homeLink').click(); doc.querySelector('.hub-mode[data-view="workouts"]').click();
  $('wvList').querySelector('[data-wk="hour"]').click();
  assert.match($('wkDlg').textContent, /Hour record\s*60 min[\s\S]*Velodrome/); assert.equal($('wkDlg').querySelector('[data-change]'), null);
  $('wkDlg').querySelector('[data-wk-ride]').click();
  await page.until(() => page.bike.session.trackEvent === 'hour' && !$('rideScreen').hidden && $('loadScreen').hidden, 15000, 'the hour');
  assert.ok(page.bike.session.route.velodrome); assert.ok(!page.bike.session.workoutOnRoute);
  const { routeFacts } = await import('../js/app/route-browser.js'); assert.match(routeFacts().find((f) => f.item.velodrome).pic, /velodrome\.webp$/);
  assert.deepEqual(page.errors.map(String).filter((e) => !/WebGL/.test(e)), []);   // (the arena itself needs a graphics card)
});
