// [11 Dec] A ride's segment efforts and achievements are provisional (js/data/ride-journal.js, owner on discarded rides:
// "Remove them"), driven in the page (test/dom-app.mjs): a ride's records wait under its id while it's ridden; Discard
// drops them (nothing reaches the data layer), Save commits them (the effort with its splits, the unlock with the ride's
// id); and a ride whose save fails keeps them with its recovery copy.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $, idb } = page;
const { session, profiles } = page.bike;
after(() => page.restore());
const { rideJournal } = await import('../js/app/segments-ui.js');
const { dataStore } = await import('../js/data/index.js');

async function rideAndRecord(effortS) {
  if (!$('routeCards').querySelector('.rcard[data-id="builtin-park-bigsur"]')) $('pmBack')?.click();
  $('routeCards').querySelector('.rcard[data-id="builtin-park-bigsur"]').click();
  await page.until(() => { const r = page.menu.routeCache.get('builtin-park-bigsur'); return r && page.loading.previewRoute === r && $('pvTitle').dataset.full === r.name; }, 8000, 'Big Sur');
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  $('startBtn').click();
  await page.until(() => $('loadScreen').hidden, 8000, 'the loading screen');
  await page.pedal(5);
  const rid = session.recorder.startedAt, u = profiles.active.id;
  assert.ok(rid != null, 'the ride is recorded');
  // (what segments-ui keeps as the ride passes a segment and unlocks an achievement)
  rideJournal.addEffort(rid, { userId: u, segmentId: 'bigsur-test-seg', map: 'bigsur', elapsedS: effortS, splits: [10, 20] });
  rideJournal.unlock(rid, u, 'bigsur-test-ach');
  assert.deepEqual(rideJournal.rides(), [String(rid)]);
  assert.ok(!(await dataStore().getSegmentEfforts(u, 'bigsur-test-seg')).some((e) => e.rideId === rid), 'provisional: not in the store yet');
  return { rid, u };
}
async function finishWith(button) {
  $('pauseBtn').click();
  await page.until(() => !$('pauseOverlay').hidden, 2000, 'the pause card');
  $('finishBtn').click();
  assert.ok($('summary').open);
  $(button).click();
  await page.until(() => !$('setup').hidden, 4000, 'back on the menu');
}

test('discarded: the ride\'s segment times and achievements are dropped', async () => {
  assert.deepEqual(page.errors.map(String), [], 'errors while booting');
  const { u } = await rideAndRecord(300);
  await finishWith('sumDiscard');
  await page.until(() => !rideJournal.rides().length, 2000, 'the journal emptied');
  assert.equal(await dataStore().getBest(u, 'bigsur-test-seg'), null);
  assert.deepEqual((await dataStore().getAchievements(u)).filter((a) => a.achievementId === 'bigsur-test-ach'), []);
});

test('saved: committed with the ride (the effort and its splits, the unlock with the ride\'s id)', async () => {
  const { rid, u } = await rideAndRecord(280);
  await finishWith('sumSave');
  await page.until(() => !rideJournal.rides().length, 4000, 'the journal committed');
  const best = await dataStore().getBest(u, 'bigsur-test-seg');
  assert.equal(best.elapsedS, 280); assert.deepEqual(best.splits, [10, 20]); assert.equal(best.rideId, rid);
  const ach = (await dataStore().getAchievements(u)).find((a) => a.achievementId === 'bigsur-test-ach');
  assert.ok(ach?.unlockedAt); assert.equal(ach.rideId, rid);
});

test('a save that fails: the records wait with the recovery copy', async () => {
  const { rid } = await rideAndRecord(260);
  idb.abortIf = (t) => t.scope.includes('tracks');
  await finishWith('sumSave');
  idb.abortIf = null;
  await page.settle(50);
  assert.deepEqual(rideJournal.rides(), [String(rid)], 'kept for the next start\'s recovery');
  // the next start: the recovery copy saved → its records committed too
  const { settleUnfinishedRides } = await import('../js/app/segments-ui.js');
  await settleUnfinishedRides(rid);
  assert.deepEqual(rideJournal.rides(), []);
  assert.ok((await dataStore().getSegmentEfforts(profiles.active.id, 'bigsur-test-seg')).some((e) => e.rideId === rid && e.elapsedS === 260));
  assert.deepEqual(page.errors.map(String).filter((e) => !/Could not save ride/.test(e)), []);   // (the failed save is logged as an error)
});
