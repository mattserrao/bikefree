// [menu clean-up, 29 Dec 2026] The landing page (js/app/landing.js): a new rider, a rider confirmed, someone else signing in.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

globalThis.BIKEFREE_SUPABASE = { url: 'https://acct.supabase.co', anonKey: 'k' };
const page = await bootApp({ files: { 'routes/cities/index.json': { cities: [] } } });
const { $ } = page, P = page.bike.profiles, card = $('gateCard');
after(() => page.restore());
// (the account's server: signs anyone in, with an empty account)
const jwt = (o) => `h.${Buffer.from(JSON.stringify(o)).toString('base64url')}.s`, repo = globalThis.fetch, asked = [];
globalThis.fetch = async (u, o = {}) => {
  const url = String(u?.url ?? u); if (!url.startsWith('https://acct.supabase.co')) return repo(u, o);
  asked.push(url); const body = o.body ? JSON.parse(o.body) : null, ok = (j) => new Response(JSON.stringify(j), { status: 200 });
  if (url.includes('/auth/')) return body?.password === 'wrong-password' ? new Response(JSON.stringify({ msg: 'Invalid login credentials' }), { status: 400 })
    : ok({ access_token: jwt({ sub: `u-${body.email}`, email: body.email, exp: Date.now() / 1000 + 3600 }), refresh_token: 'r', expires_in: 3600, user: { id: `u-${body.email}`, email: body.email } });
  return ok([]);
};
const fill = (o) => { for (const [k, v] of Object.entries(o)) card.querySelector(`[name=${k}]`).value = v; card.querySelector('form').dispatchEvent(new page.window.Event('submit', { bubbles: true, cancelable: true })); };
const { openLanding } = await import('../js/app/landing.js');

test('a new device: create, sign in or ride without an account; then a name and a weight', async () => {
  assert.equal($('gate').hidden, false); assert.equal($('setup').inert, true);
  assert.match(card.textContent, /Create account[\s\S]*Sign in[\s\S]*Ride without an account/);
  card.querySelector('.gt-more[data-to=you]').click();
  fill({ name: 'Sam', kg: '165' });
  await page.until(() => $('gate').hidden, 2000, 'in');
  assert.equal(P.all.length, 1); assert.equal(P.active.name, 'Sam'); assert.ok(Math.abs(P.active.weightKg - 74.84) < .02); assert.equal($('setup').inert, false);
});
test('someone new is told what bikefree is; coming back is one screen', async () => {
  const gate = $('gate'), more = $('gateMore');
  openLanding(); assert.equal(gate.classList.contains('tell'), false);
  card.querySelector('.gt-more[data-to=new]').click(); assert.equal(gate.classList.contains('tell'), true);
  assert.match(more.textContent, /routes on six continents[\s\S]*Works with most smart trainers[\s\S]*What you need/);
  assert.doesNotMatch(more.textContent, /zwift/i);
  assert.ok(more.querySelectorAll('.lp-rt').length >= 10); assert.match(more.querySelector('.lp-rt').textContent, /Tokyo.*(mi|km)/);
  await page.until(() => !$('lpPass').hidden, 2000, 'the stamps'); assert.equal(more.querySelectorAll('.lp-stamps .p-stamp').length, 10);
  more.querySelector('.lp-end [data-to=signin]').click(); assert.equal(card.dataset.state, 'signin');   // (the buttons at the foot are the ones at the top)
  assert.ok(card.querySelector('[data-to=new]')); card.querySelector('[data-to=new]').click();
  assert.ok(card.querySelector('[data-demo]'));
  card.querySelector('[data-to=who]').click(); assert.equal(gate.classList.contains('tell'), false);
  card.querySelector('[data-rider]').click(); await page.until(() => gate.hidden, 2000, 'in');
});
test('coming back: the rider is confirmed, not assumed', async () => {
  openLanding();
  assert.match(card.textContent, /Sam[\s\S]*This device only[\s\S]*Continue/);
  card.querySelector('[data-rider]').click();
  await page.until(() => $('gate').hidden, 2000, 'in');
});
test('someone else signs in: asked if they are a rider here, else a rider of their own; then both are offered with their accounts', async () => {
  openLanding(); card.querySelector('.gt-more').click(); card.querySelector('[data-to=signin]').click();
  fill({ email: 'alex@example.com', pw: 'wrong-password' });
  await page.until(() => /Invalid login/.test($('gtErr')?.textContent || ''), 2000, 'the reason');
  fill({ email: 'alex@example.com', pw: 'right-password' });
  await page.until(() => card.dataset.state === 'which', 3000, 'is one of these you?');
  assert.match(card.textContent, /Sam/);
  card.querySelector('.gt-more[data-link]').click();
  await page.until(() => card.dataset.state === 'you', 4000, 'their name');
  fill({ name: 'Alex', kg: '150' });
  await page.until(() => $('gate').hidden, 2000, 'in');
  assert.deepEqual(P.all.map((p) => p.name).sort(), ['Alex', 'Sam']); assert.equal(P.active.name, 'Alex');
  openLanding();
  assert.match(card.textContent, /Alex[\s\S]*alex@example\.com/);
  card.querySelectorAll('.gt-rider')[1].click();
  await page.until(() => $('gate').hidden, 2000, 'Sam, no password asked');
  assert.equal(P.active.name, 'Sam');
});
test('a rider whose account isn\'t the one signed in is asked for it, and can ride anyway', async () => {
  const { account } = await import('../js/app/account-ui.js'), { remember } = await import('../js/app/riders.js');
  assert.equal(account().signedIn, true);
  remember(P.active.id, 'sam@example.com');
  openLanding(); card.querySelector(`[data-rider="${P.active.id}"]`).click();
  assert.equal(card.dataset.state, 'signin'); assert.equal(card.querySelector('[name=email]').value, 'sam@example.com');
  fill({ email: 'sam@example.com', pw: 'right-password' });
  await page.until(() => $('gate').hidden, 4000, 'in, with no question');
  assert.equal(P.active.name, 'Sam'); assert.equal(account().linked.profileId, P.active.id);
  assert.deepEqual(page.errors.map(String), []);
});
