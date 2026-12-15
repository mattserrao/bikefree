// [11 Dec] The leaderboards with an online account set up (js/app/leaderboard-ui.js, js/app/account-ui.js), driven in the
// page (test/dom-app.mjs) against stubbed Supabase replies: per segment all-time and this month (the two views), who has
// the most achievements on the map (the counts function), the signed-out note; and the account box offers the magic link
// (its request checked).
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

globalThis.BIKEFREE_SUPABASE = { url: 'https://lb.supabase.co', anonKey: 'anon-test' };
const lb = (names) => names.map(([name, s], i) => ({ segment_id: 'x', user_id: `u${i}`, display_name: name, elapsed_s: s, effort_id: `e${i}`, started_at: '2026-12-03T10:00:00Z', rank: i + 1 }));
const otp = [];
const page = await bootApp({
  files: {
    'routes/cities/index.json': { cities: [] },
    '/rest/v1/segment_leaderboard': lb([['Ann', 301.2], ['Bob', 330], ['Cy', 402.4]]),
    '/rest/v1/segment_leaderboard_month': lb([['Bob', 335.5]]),
    '/rest/v1/rpc/achievement_counts': [{ user_id: 'u1', display_name: 'Bob', unlocked: 12, rank: 1 }, { user_id: 'u0', display_name: 'Ann', unlocked: 7, rank: 2 }],
    '/auth/v1/otp': () => { otp.push(1); return '{}'; },
    // [1.5.1] sign-up with a password, and the sync tables (empty account)
    '/auth/v1/signup': () => { otp.push('signup'); return JSON.stringify({ access_token: `x.${Buffer.from(JSON.stringify({ sub: 'u-ann', email: 'ann@example.com', exp: 4e9 })).toString('base64url')}.y`, refresh_token: 'r', expires_in: 3600, user: { id: 'u-ann', email: 'ann@example.com' } }); },
    '/rest/v1/sync_kv': () => { otp.push('kv'); return '[]'; },
    '/rest/v1/sync_rides': () => '[]',
  },
});
const { $ } = page;
after(() => { page.restore(); delete globalThis.BIKEFREE_SUPABASE; });

test('the leaderboards from Supabase: all time, this month, and the achievement counts', async () => {
  assert.deepEqual(page.errors.map(String), [], 'errors while booting');
  assert.ok(!page.fetched.some((p) => /rest\/v1/.test(p)), 'no request until the screen is opened');
  $('achBtn').click();
  $('lbBtn').click();
  await page.until(() => $('leaderboard').open && /Ann/.test($('lbTable').textContent) && /Bob/.test($('lbAch').textContent), 8000, 'the leaderboard filled');
  const cells = (el) => [...el.querySelectorAll('tbody tr')].map((r) => [...r.children].map((c) => c.textContent.trim()).join(' '));
  const rows = cells($('lbTable'));
  assert.equal(rows.length, 3);
  assert.match(rows[0], /^1 Ann 5:01\.2/);
  assert.match(rows[2], /^3 Cy 6:42\.4/);
  assert.deepEqual(cells($('lbAch')).map((r) => r.replace(/ \/ \d+$/, '')), ['1 Bob 12', '2 Ann 7']);
  assert.match($('lbNote').textContent, /Sign in/, 'signed out: a note to sign in');
  assert.ok(page.fetched.includes('/rest/v1/segment_leaderboard'));
  assert.ok(page.fetched.includes('/rest/v1/rpc/achievement_counts'));
  $('leaderboard').querySelector('[data-period="month"]').click();
  await page.until(() => !/Ann/.test($('lbTable').textContent) && /Bob/.test($('lbTable').textContent), 4000, 'this month');
  assert.match($('lbTable').textContent, /5:35\.5/);
  assert.ok(page.fetched.includes('/rest/v1/segment_leaderboard_month'));
  $('leaderboard').close(); $('achievements').close();
});

test('[1.5.2] signed out with no profile yet, the profile card\'s button is Sign in: it opens the sign-in and create-account options', async () => {
  await page.until(() => $('hpEdit').textContent === 'Sign in', 4000, 'the button says Sign in');
  $('hpEdit').click();
  await page.until(() => $('acctDlg').open && $('acctDlgBody').querySelector('#acctEmail'), 4000, 'the account dialog');
  assert.ok($('acctIn') && $('acctUp') && $('acctForgot'), 'sign in, create account, forgot password');
  assert.equal($('acctBody').innerHTML, '', 'one box at a time');
  $('acctDlgLocal').click();
  await page.until(() => !$('acctDlg').open && $('profileDlg')?.open !== false, 4000, 'on this device only: the profile editor');
  for (const d of page.document.querySelectorAll('dialog[open]')) d.close();
});

test('[1.5.1] the account box: create an account with an email and a password, then import this device\'s profile to sync it', async () => {
  $('settingsBtn').click();
  assert.match($('acctBody').textContent, /keeps your rides, progress and kit in sync/);
  $('acctEmail').value = 'ann@example.com'; $('acctPw').value = 'short';
  $('acctUp').click();
  await page.until(() => /at least 8/.test($('acctMsg').textContent), 4000, 'too short a password refused');
  $('acctPw').value = 'a good password';
  $('acctUp').click();
  await page.until(() => /Which rider is this account/.test($('acctBody').textContent), 4000, 'signed in: pick the profile');
  assert.ok(otp.includes('signup'));
  const imp = $('acctBody').querySelector('[data-import]');
  assert.ok(imp && /Import/.test(imp.textContent));
  assert.ok($('acctFromAcct'), 'or a new profile from the account');
  $('settings').close();
  assert.deepEqual(page.errors.map(String), []);
});
