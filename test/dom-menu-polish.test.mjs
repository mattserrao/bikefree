// [1.6.2] The menu polish (the review of 15 Dec; the plan: claude/menu-polish-plan-2026-12-15.md): one close (×) and one
// title style on the dialogs; the version in Settings › Advanced; the account's local-only line only when it applies, Sign
// out on its own row; a demo ride's XP not shown as earned; the profile's rides count opens the saved rides; one
// achievements dropdown, the milestones in your units; "Countries ridden"; a race's Start pairs the trainer; the pause card's
// labels; the home's Devices card near the top until paired (a phone).
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $ } = page;
const doc = page.window.document;
const { session } = page.bike;
const { settings } = await import('../js/app/core.js');
after(() => page.restore());

test('dialogs: × to close (no Done or Close at the foot); the version in Settings › Advanced', async () => {
  for (const id of ['settings', 'kitDlg', 'acctDlg', 'history', 'achievements', 'leaderboard']) {
    assert.ok($(id).querySelector('form > .dlg-x'), `${id}: ×`);
    const foot = [...$(id).querySelectorAll('.dialog-actions button')].map((b) => b.textContent.trim());
    assert.ok(!foot.includes('Done') && !foot.includes('Close'), `${id}: ${foot}`);
  }
  assert.ok($('settings').querySelector('[data-spane="advanced"] #ver'), 'the version in Advanced');
  assert.match($('ver').textContent, /^bikefree v\d+\.\d+\.\d+$/);
  $('settingsBtn').click();
  assert.equal($('settings').open, true);
  $('settings').querySelector('.dlg-x').click();
  await page.until(() => !$('settings').open, 2000, 'closed by ×');
});

test('the account: "set up a profile on this device only" only for someone with no profile', async () => {
  const { openAccount } = await import('../js/app/account-ui.js');
  const P = page.bike.profiles;
  P.update(P.active.id, { name: '' });
  openAccount();
  assert.equal($('acctDlgLocal').closest('p').hidden, false, 'no profile yet: offered');
  $('acctDlg').close();
  P.update(P.active.id, { name: 'Polish Test' });
  openAccount();
  assert.equal($('acctDlgLocal').closest('p').hidden, true, 'a named profile: not offered');
  $('acctDlg').close();
});

test('the sign-in line is a button; the profile\'s rides count opens the saved rides', async () => {
  assert.equal($('hpAcct').tagName, 'BUTTON');
  $('profileBtn').click(); $('hpEdit').click();
  await page.until(() => $('pdStats').firstElementChild, 3000, 'the stats');
  assert.equal($('pdStats').firstElementChild.getAttribute('role'), 'button');
  $('pdStats').firstElementChild.click();
  await page.until(() => $('history').open && !$('profileDlg').open, 3000, 'the saved rides');
  $('history').close();
});

test('achievements: one dropdown; the milestones in your units; no flags until one is earned', async () => {
  settings.units = 'imperial';
  $('achBtn').click();
  await page.until(() => $('achList').querySelector('.ach-grid'), 6000, 'the achievements');
  assert.equal($('achJump'), null, 'no "Go to…"');
  assert.ok($('achCat').querySelector('option[value^="place:"]'), 'places in the one dropdown');
  const text = $('achList').textContent;
  assert.match(text, /\b60 mi\b/, '100 km as a round figure in miles');
  assert.match(text, /ft in all/, 'the climbs in feet');
  assert.doesNotMatch(text, /\d km\b/);
  $('achievements').close();
  $('profileBtn').click(); $('hpEdit').click();
  await page.until(() => $('pdFlags').hidden, 3000, 'no flags yet');
  $('profileDlg').close();
});

test('a race\'s Start with no trainer pairs it (not a dead button); the Devices card near the top until paired', async () => {
  assert.equal(doc.body.classList.contains('trainer-on'), false);
  doc.querySelector('.hub-mode[data-view="races"]').click();
  doc.querySelector('[data-rtab="single"]').click();
  await page.until(() => $('rvStart'), 3000, 'the Start');
  assert.equal($('rvStart').disabled, false);
  assert.ok($('rvStart').hasAttribute('data-pair'));
  assert.match($('rvStart').textContent, /Pair your trainer/);
  $('rvStart').click();
  await page.until(() => page.bike.trainer.connected || $('setup').dataset.view === 'home', 4000, 'pairing (or the Devices card)');
  if (!page.bike.trainer.connected) { $('trainerBtn').click(); await page.until(() => page.bike.trainer.connected, 4000, 'paired'); }
  await page.until(() => doc.body.classList.contains('trainer-on'), 2000, 'the body knows');
  assert.equal(page.bike.race ?? null, null, 'pairing didn\'t start a race');
});

test('a demo ride\'s XP shown as not counted; the pause card\'s labels', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  await page.until(() => page.loading.previewRoute && $('pvTitle').dataset.full, 8000, 'a route');
  $('startBtn').click();
  await page.until(() => $('loadScreen').hidden && !$('rideScreen').hidden, 8000, 'the ride');
  await page.pedal(4, { kph: 30, rpm: 90, watts: 150 });
  session.demoSpeedMps = 6.7;   // (counted as a demo ride, as the Demo switch does)
  $('pauseBtn').click();
  await page.until(() => !$('pauseOverlay').hidden, 2000, 'paused');
  assert.equal($('restartBtn').textContent, 'Restart route');
  assert.match($('menuBtn').textContent, /^Leave/);
  $('finishBtn').click();
  await page.until(() => $('summary').open, 3000, 'the summary');
  assert.ok($('sumXp').querySelector('.xp-head.xp-demo .xp-plus s'), 'struck through');
  assert.ok($('sumSave').classList.contains('primary') && !$('sumDownload').classList.contains('primary'));
  session.demoSpeedMps = null;
  assert.deepEqual(page.errors.map(String).filter((e) => !/WebGL|precision/.test(e)), []);
});
