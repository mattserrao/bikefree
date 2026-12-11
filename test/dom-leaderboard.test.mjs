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

test('the account box: signed out, it sends a magic link to the address typed', async () => {
  $('settingsBtn').click();
  assert.match($('acctBody').textContent, /Sign in to put your times on the leaderboards/);
  $('acctEmail').value = 'ann@example.com';
  $('acctIn').click();
  await page.until(() => /Check your email/.test($('acctMsg').textContent), 4000, 'the link sent');
  assert.equal(otp.length, 1);
  $('settings').close();
  assert.deepEqual(page.errors.map(String), []);
});
