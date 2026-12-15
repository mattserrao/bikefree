// [1.6.0] Team Practice in the app (js/app/practice-ui.js): the route options' switch (its target and vs-team under it, the
// workout line hidden), Start rides it (the team's watts set the speed, the draft, the calls), the HUD, the summary.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp();
const { $ } = page;
const doc = page.window.document;
const { session } = page.bike;
after(() => page.restore());
const key = (k) => doc.body.dispatchEvent(new page.window.KeyboardEvent('keydown', { key: k, bubbles: true }));

test('the switch on the route options: its target and vs-team once on; the workout line goes', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  await page.until(() => page.loading.previewRoute && $('pvTitle').dataset.full, 8000, 'a route in the preview');
  assert.equal($('pvTeam').hidden, false);
  assert.equal($('tpMore').hidden, true);
  assert.equal($('pvWk').hidden, false);
  $('tpOn').click();
  assert.equal($('tpMore').hidden, false);
  assert.equal($('tpPct').value, '90');
  assert.equal($('pvWk').hidden, true, 'no workout with a practice');
  $('tpVs').click();
  assert.match($('tpSub').textContent, /You \+ 3 teammates/);
  assert.deepEqual(page.errors.map(String), []);
});

test('Start rides it: the team\'s watts set the speed, Swap puts you on the front, the summary', async () => {
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  $('startBtn').click();
  await page.until(() => $('loadScreen').hidden && !$('rideScreen').hidden, 8000, 'the ride loaded');
  const { currentPractice } = await import('../js/app/practice-ui.js');
  const tp = currentPractice();
  assert.ok(tp, 'a practice');
  assert.ok(tp.rival, 'vs a team');
  await page.pedal(6, { kph: 30, rpm: 90, watts: 100 });
  assert.ok(session.teamPowerW > 100, `the team's average over your 100 W: ${session.teamPowerW}`);
  assert.ok(session.draft > 0.2, 'on a wheel');
  assert.equal($('hRace').hidden, false);
  assert.match($('hRace').textContent, /2nd in line/);
  key('1');
  assert.equal(tp.leader.isUser, true);
  await page.pedal(4, { kph: 30, rpm: 90, watts: 200 });
  assert.equal(session.draft, 0, 'the front: full resistance');
  assert.match($('hRace').textContent, /On the front/);
  key('2');
  assert.equal(tp.pct, 0.95);
  $('pauseBtn').click();
  await page.until(() => !$('pauseOverlay').hidden, 2000, 'the pause card');
  $('finishBtn').click();
  await page.until(() => $('summary').open, 2000, 'the summary');
  assert.match($('sumRace').textContent, /Team practice · vs .+ m (up|down)/);
  assert.deepEqual(page.errors.map(String), []);
});
