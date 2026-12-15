// [1.6.1] Home polish: the profile card opens your profile; next unlock beside the rider kit; no Rides button (the
// last-ride card flips open into the recent rides, All rides at its end); a flag as your profile icon; a tour stage on part
// of its route (a climb or sprint, between two landmarks, your own stretch) and the velodrome's laps; Team practice in
// Ride options.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $ } = page;
const doc = page.window.document;
after(() => page.restore());
const change = (el, v) => { el.value = v; el.dispatchEvent(new page.window.Event('change', { bubbles: true })); };

test('the profile card opens your profile; no Rides button; next unlock sits beside the rider kit', async () => {
  assert.equal($('historyBtn'), null);
  $('hpFacts').click();
  await page.until(() => $('profileDlg').open, 3000, 'the profile');
  $('profileDlg').close();
  const order = [...$('hubKit').parentElement.children].map((c) => c.id);
  assert.deepEqual(order, ['hubLast', 'hubAch', 'hubNext', 'hubKit']);
  assert.deepEqual(page.errors.map(String), []);
});

test('a flag as your icon: picked in the profile, saved, drawn in the avatars', async () => {
  $('profileBtn').click();
  assert.equal($('pdIconNow').textContent, 'Initials');
  $('pdFlagPick').querySelector('[data-flag="IT"]').click();
  assert.ok($('pdAvatar').querySelector('svg'), 'the dialog shows it at once');
  assert.equal($('pdIconNow').textContent, 'Italy');
  const f = $('profileDlg').querySelector('form');
  f.elements.pname.value = 'Flag Test';
  $('profileDlg').close('save');
  await page.until(() => $('pAvatar').querySelector('svg') && $('hpAvatar').querySelector('svg'), 3000, 'the header and home avatars');
  assert.equal(page.bike.profiles.active.flag, 'IT');
  assert.ok($('pAvatar').classList.contains('has-flag'));
  assert.deepEqual(page.errors.map(String), []);
});

test('the last-ride card flips open into the recent rides; All rides opens the saved rides', async () => {
  const store = await import('../js/store.js');
  const now = Date.now();
  for (let k = 0; k < 3; k++) {
    await store.saveRide({ id: `poli-${k}`, name: `Test ride ${k}`, mode: 'route', itemId: 'builtin-park-bigsur', startedAt: now - k * 864e5, profileId: page.bike.profiles.active.id,
      summary: { distanceM: 12000 + k * 1000, timerS: 1800, avgPower: 180, ascentM: 140, avgSpeed: 7 }, samples: [] });
  }
  $('homeLink').click();
  await page.until(() => !$('hubLast').hidden && /tap for recent rides/.test($('hubLast').textContent), 5000, 'the last ride');
  $('hubLast').querySelector('.ls-name').click();
  await page.until(() => doc.querySelector('.rr-flip'), 2000, 'flipped open');
  const cards = doc.querySelectorAll('.rr-flip .rr-card');
  assert.equal(cards.length, 3);
  assert.match(cards[0].textContent, /Test ride 0/);
  assert.match(cards[0].textContent, /avg W/);
  assert.match(cards[0].textContent, /mph|km\/h/);
  assert.ok(cards[0].querySelector('canvas.rr-map[data-trace="builtin-park-bigsur"]'), 'its route map');
  $('rrAll').click();
  await page.until(() => $('history').open, 3000, 'the saved rides');
  assert.equal(doc.querySelector('.rr-flip'), null);
  $('history').close();
  assert.deepEqual(page.errors.map(String), []);
});

test('tour stages: your own stretch, between two landmarks, a climb or sprint; the velodrome in laps', async () => {
  doc.querySelector('.hub-mode[data-view="races"]').click();
  doc.querySelector('[data-rtab="build"]').click();
  await page.until(() => $('tbList')?.querySelector('[data-id="builtin-park-bigsur"]'), 4000, 'the builder');
  $('tbList').querySelector('[data-id="builtin-park-bigsur"]').click();
  const sel = () => $('rvBuild').querySelector('[data-tb-kind="0"]');
  assert.equal(sel().value, 'whole');
  change(sel(), 'custom');
  await page.until(() => $('rvBuild').querySelector('#tbPartEd0 canvas[data-prof]'), 8000, 'the profile to drag');
  await page.until(() => /Your own|\d/.test($('rvBuild').querySelector('.tb-part-sum')?.textContent || ''), 3000, 'its length');
  change(sel(), 'section');
  await page.until(() => $('rvBuild').querySelector('#tbPartEd0 [data-from]') || /too few/.test($('rvBuild').querySelector('#tbPartEd0')?.textContent || ''), 8000, 'the landmarks');
  // the velodrome: laps
  $('tbAdd')?.click();
  await page.until(() => $('tbList')?.querySelector('[data-id="builtin-velodrome"]'), 4000, 'the list again');
  $('tbList').querySelector('[data-id="builtin-velodrome"]').click();
  await page.until(() => $('rvBuild').querySelector('[data-tb-laps="1"]'), 2000, 'the laps');
  change($('rvBuild').querySelector('[data-tb-laps="1"]'), '20');
  assert.match($('rvBuild').querySelector('.tb-stage:nth-child(2)').textContent, /20 laps/);
  $('tbSave').click();
  const mine = JSON.parse(page.window.localStorage.getItem(`bikefree.tours.v1.${page.bike.profiles.active.id}`)).mine.at(-1);
  assert.equal(mine.stages[1].laps, 20);
  assert.equal(mine.stages[0].part.kind, 'section');
  assert.deepEqual(page.errors.map(String), []);
});

test('Team practice sits in Ride options', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  await page.until(() => page.loading.previewRoute && $('pvTitle').dataset.full, 8000, 'a route');
  assert.ok($('rideOpts').contains($('pvTeam')));
  $('tpOn').click();
  assert.match($('rideOptsSum').textContent, /team practice/);
  $('tpOn').click();
  assert.deepEqual(page.errors.map(String), []);
});

test('a velodrome stage: a bunch race over its laps', async () => {
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  const { startRaceOn } = await import('../js/app/races-view.js');
  assert.equal(await startRaceOn('builtin-velodrome', { laps: 3 }), true);
  await page.until(() => page.bike.race && $('loadScreen').hidden, 8000, 'the race on the boards');
  const lap = page.bike.session.route.total;
  assert.ok(Math.abs(page.bike.race.finishM - 3 * lap) < 1, `${page.bike.race.finishM} vs 3 × ${lap}`);
  await page.pedal(3, { kph: 35, rpm: 90, watts: 220 });
  assert.ok(page.bike.race.bots.length > 3);
  $('pauseBtn').click();
  // (the arena's own world isn't faked here: it falls back without WebGL)
  assert.deepEqual(page.errors.map(String).filter((e) => !/WebGL|precision/.test(e)), []);
});
