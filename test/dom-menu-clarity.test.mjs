// [1.1.0, 14 Dec 2026] Menu clarity: the shared route browser (filters in Routes, Single race, the tour builder), rows
// that only select (one Start), Settings in tabs applied at once (its Graphics tab the pause card's), the home screen's one
// profile prompt, and the achievements' filter.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp();
const { $ } = page;
const doc = page.window.document;
const { session } = page.bike;
after(() => page.restore());

test('home: one profile prompt (the card), no banner; Fitness a line', async () => {
  await page.until(() => /Create your profile|Edit profile/.test($('hpEdit').textContent), 4000, 'the profile card');
  assert.equal(getComputedStyleOf($('welcome')), true, 'the welcome banner hidden');
  assert.match(doc.querySelector('.hp-fit').textContent, /coming soon/);
  assert.equal($('hubFit'), null);
  assert.ok($('hubAch').closest('.hub-row2') && $('hubKit').closest('.hub-row2'), 'achievements and kit beside the next unlock');
});
function getComputedStyleOf(el) { return !!el && (el.hidden || /welcome/.test(el.className)); }

test('Routes: the filter bar narrows the list; rows only select (no Ride / Options in a row)', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  await page.until(() => $('cityList').querySelectorAll('.city-row-btn').length > 10, 6000, 'the Côte des Brumes routes');
  const all = $('cityList').querySelectorAll('.city-row-btn').length;
  assert.equal($('cityList').querySelector('[data-ride], [data-options]'), null, 'no Ride / Options in the rows');
  $('routeFilter').querySelector('[data-f="hills"] [data-v="mountain"]').click();
  await page.until(() => $('cityList').querySelectorAll('.city-row-btn').length < all, 4000, 'fewer routes');
  for (const r of $('cityList').querySelectorAll('.city-row-btn')) assert.match(r.textContent, /Mountain/);
  $('routeFilter').querySelector('[data-f="hills"] [data-v="any"]').click();
  await page.until(() => $('cityList').querySelectorAll('.city-row-btn').length === all, 4000, 'all again');
  $('cityList').querySelector('.city-row-btn').click();
  await page.until(() => !$('pvAside').classList.contains('is-empty'), 4000, 'the picked route in the preview (its Start the one Start)');
  $('homeLink').click();
  assert.deepEqual(page.errors.map(String), []);
});

test('Single race: the same rows, a region filter (Colombia: KM18 and Pico de Águila)', async () => {
  doc.querySelector('.hub-mode[data-view="races"]').click();
  doc.querySelector('[data-rtab="single"]').click();
  await page.until(() => $('rvFilter').querySelector('select[data-f="region"]'), 4000, 'the filter bar');
  const sel = $('rvFilter').querySelector('select[data-f="region"]');
  sel.value = 'colombia'; sel.dispatchEvent(new page.window.Event('change', { bubbles: true }));
  await page.until(() => $('rvRoutes').querySelectorAll('.rb-row').length === 2, 4000, 'two Colombian routes');
  assert.match($('rvRoutes').textContent, /KM18/);
  assert.match($('rvRoutes').textContent, /Pico de Águila/);
  sel.value = 'all'; sel.dispatchEvent(new page.window.Event('change', { bubbles: true }));
  $('homeLink').click();
});

test('Settings: in tabs, applied at once (no Save); the pause card opens its Graphics tab', async () => {
  $('settingsBtn').click();
  assert.equal($('settings').open, true);
  assert.deepEqual([...$('settings').querySelectorAll('[data-stab]')].map((b) => b.dataset.stab), ['ride', 'display', 'graphics', 'sound', 'advanced']);
  const f = $('settings').querySelector('form').elements;
  f.hillFeel.value = '75'; f.hillFeel.dispatchEvent(new page.window.Event('change', { bubbles: true }));
  const { settings } = await import('../js/app/core.js');
  assert.equal(settings.hillFeel, 75, 'applied while the dialog is open');
  assert.equal($('settings').querySelector('button[value="save"]'), null, 'no Save');
  f.hillFeel.value = '50'; f.hillFeel.dispatchEvent(new page.window.Event('change', { bubbles: true }));
  $('settings').close();
  $('pSettingsBtn').click();
  assert.equal($('settings').open, true);
  assert.equal($('settings').querySelector('[data-spane="graphics"]').hidden, false, 'on Graphics');
  assert.ok($('settings').querySelector('[data-spane="graphics"] #pQuality'), 'the pause card\'s graphics live here');
  $('settings').close();
  assert.deepEqual(page.errors.map(String), []);
});

test('Achievements: To do / Earned filter; locked kit says how to earn it', async () => {
  $('achBtn').click();
  await page.until(() => $('achList').querySelector('.ach'), 6000, 'the achievements');
  $('achShow').querySelector('[data-v="done"]').click();
  assert.ok([...$('achList').querySelectorAll('.ach')].every((a) => a.hidden || a.classList.contains('on')));
  $('achShow').querySelector('[data-v="all"]').click();
  $('achievements').close();
  $('hubKitName').click();   // ([1.5.2] the card itself: no Change link)
  await page.until(() => $('kitGrid').querySelector('.kit-item.locked .lock'), 4000, 'the kit');
  assert.doesNotMatch($('kitGrid').querySelector('.kit-item.locked .lock').textContent, /^🔒 Locked$/);
  assert.deepEqual(page.errors.map(String), []);
});
