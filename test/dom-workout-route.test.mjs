// [workouts on routes, 14 Dec 2026] A workout as an option on a route (js/app/workouts-ui.js, js/session.js setRouteWorkout):
// "Ride a workout" on the route preview opens the list; a pick shows its chart and how far it goes; Start rides it on the
// route (ERG at the workout's watts, the pacer off, no finish line); the ride ends with the workout's summary, saved as a
// workout. The profile card's "Test your FTP" chooses the FTP test.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp();
const { $ } = page;
const doc = page.window.document;
const { session, pacer } = page.bike;
after(() => page.restore());

test('Ride a workout on the route preview: the list, a pick, its chart and how far it goes', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  await page.until(() => page.loading.previewRoute && $('pvTitle').dataset.full, 8000, 'a route in the preview');
  assert.equal($('wkOpen').hidden, false);
  assert.equal($('wkChosen').hidden, true);
  $('wkOpen').click();
  assert.equal($('wkPick').hidden, false);
  await page.until(() => $('workoutList').querySelector('[data-id="builtin-openers-20"]'), 4000, 'the workouts');
  $('workoutList').querySelector('[data-id="builtin-openers-20"]').click();
  assert.equal($('wkPick').hidden, true, 'the list closes on a pick');
  assert.equal($('wkChosen').hidden, false);
  assert.match($('wkChosen').textContent, /Quick Spin 20/);
  assert.match($('wkChosen').textContent, /about [\d.]+ (mi|km) on this route/);
  assert.equal($('pvWkChart').hidden, false);
  assert.ok(doc.querySelector('.pacer-opt').classList.contains('off-wk'), 'the pacer off');
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  assert.equal($('startBtn').textContent, 'Start workout');
  assert.deepEqual(page.errors.map(String), []);
});

test('Start rides it on the route: ERG at its watts, no finish, the pacer off; it ends with the workout', async () => {
  pacer.watts = 150;   // (your pacer setting: kept, but off for the workout)
  const route = page.loading.previewRoute;
  $('startBtn').click();
  await page.until(() => $('loadScreen').hidden && !$('rideScreen').hidden, 8000, 'the ride loaded');
  assert.equal(session.mode, 'route');
  assert.equal(session.route, route);
  assert.equal(session.workoutOnRoute, true);
  assert.equal(session.inWorkout, true);
  assert.equal(session.routeFinishM, null, 'no finish line: it laps or turns back');
  assert.equal(pacer.on, false, 'the pacer off');
  await page.pedal(10, { kph: 30, rpm: 90, watts: 150 });
  assert.ok(session.workoutT > 5, 'the workout clock runs');
  assert.ok(session.workoutTarget > 0, 'an ERG target');
  assert.equal(session.target.source, 'workout');
  assert.match($('hTitle').textContent, /Quick Spin 20 · /);
  session.workoutT = session.workout.duration - 1;
  for (let i = 0; i < 12 && !$('summary').open; i++) await page.pedal(1, { kph: 30, rpm: 90, watts: 150 });
  assert.equal($('summary').open, true, 'the summary at the workout\'s end');
  assert.match($('sumTitle').textContent, /Workout complete/);
  assert.equal(session.rideMeta().mode, 'workout', 'saved as a workout');
  assert.equal(session.rideMeta().onRoute, route.name);
  $('sumResume').click();
  await page.until(() => !$('summary').open, 2000, 'closed');
  $('pauseBtn').click();
  await page.until(() => !$('pauseOverlay').hidden, 2000, 'the pause card');
  $('finishBtn').click();
  $('sumDiscard')?.click();
  pacer.watts = 0;
  assert.deepEqual(page.errors.map(String), []);
});

test('Ride without a workout clears it; Test your FTP (the profile) opens the test on the Workouts page', async () => {
  await page.until(() => !$('setup').hidden, 4000, 'back on the menu');
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  await page.until(() => !$('wkChosen').hidden, 4000, 'the workout still chosen');
  $('wkChosen').querySelector('[data-wk-clear]').click();
  assert.equal($('wkChosen').hidden, true);
  assert.equal($('wkOpen').hidden, false);
  $('homeLink').click();
  $('hpFtp').click();
  await page.until(() => $('wkDlg').open, 4000, 'the FTP test');
  assert.equal($('setup').dataset.view, 'workouts');
  assert.match($('wkDlg').textContent, /FTP test[\s\S]*20 min all out[\s\S]*Velodrome/);
  $('wkDlg').close();
  assert.deepEqual(page.errors.map(String), []);
});
