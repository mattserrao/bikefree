// [1.26.0] The Routes screen's list view (js/app/route-list.js): every route, sorted by its headings, filtered, picked.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp();
const { $ } = page;
const doc = page.window.document;
after(() => page.restore());
const rows = () => [...$('rlRows').querySelectorAll('.rl-row')];
const names = () => rows().map((r) => r.querySelector('b').textContent);
const sortBy = (k) => $('rlHead').querySelector(`[data-sort="${k}"]`).click();
const { routeFacts, minutesOf } = await import('../js/app/route-browser.js');
const { settings } = await import('../js/app/core.js');
const factsShown = () => { const by = new Map(routeFacts().map((f) => [f.id, f])); return rows().map((r) => by.get(r.dataset.id)); };
const rising = (v) => v.every((x, i) => !i || x == null || v[i - 1] <= x);

test('List replaces the globe and the rows of cards, and is remembered', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  assert.equal($('routeList').hidden, true, 'the globe / map first');
  $('routesView').querySelector('[data-rview="list"]').click();
  assert.equal($('routeList').hidden, false);
  assert.ok(doc.querySelector('.setup-grid').classList.contains('as-list'));
  assert.ok(rows().length >= 120, `${rows().length} rows`);
  assert.equal(settings.routesView, 'list');
  assert.match($('rlCount').textContent, /^\d+ routes · times at 150 W, 75% of your FTP$/);
  assert.ok(!names().includes('Endless'));
});

test('each heading sorts; a second tap turns it round', () => {
  for (const [k, of] of [['length', (f) => f.km], ['climb', (f) => f.climb], ['diff', (f) => f.score], ['time', (f) => minutesOf(f)]]) {
    sortBy(k);
    const up = factsShown().map(of);
    assert.ok(up.filter((v) => v != null).length >= 126, `${k}: known for every built-in route`);
    assert.ok(rising(up), k);
    sortBy(k);
    assert.ok(rising(factsShown().map(of).filter((v) => v != null).reverse()), `${k}, reversed`);
  }
  assert.equal(names()[0], "Alpe d'Huez · Tour Stage 19", 'the longest ride');
  sortBy('az');
  const n = names(); assert.deepEqual(n, [...n].sort((a, b) => a.localeCompare(b)));
});

test('search, a country and a map narrow it', () => {
  const pick = (v) => { const s = $('rlFilter').querySelector('[data-f="region"]'); s.value = v; s.dispatchEvent(new page.window.Event('change', { bubbles: true })); };
  pick('spain');
  assert.deepEqual(names(), ['Angliru', 'Jaizkibel', 'Madrid', 'Sa Calobra']);
  pick('map:builtin-graph-outwest');
  assert.equal(rows().length, 11);
  pick('all');
  const q = $('rlFilter').querySelector('.rb-q');
  q.value = 'stelv'; q.dispatchEvent(new page.window.Event('input', { bubbles: true }));
  assert.deepEqual(names(), ['Stelvio']);
  assert.equal($('rlFilter').querySelector('.rb-q'), q, 'the box keeps its focus');
  q.value = 'nowhere'; q.dispatchEvent(new page.window.Event('input', { bubbles: true }));
  $('rlRows').querySelector('[data-rb-clear]').click();
  assert.ok(rows().length >= 126);
});

test('a row picks its route (a scenic one, then a city map\'s); the times follow your FTP', async () => {
  for (const [id, title] of [['builtin-park-siena', /Siena/], [rows().find((r) => /^builtin-graph-(?!lv)/.test(r.dataset.id)).dataset.id, /./]]) {
    rows().find((r) => r.dataset.id === id).click();
    await page.until(() => page.loading.previewRoute?.itemId === id && !$('pvAside').classList.contains('is-empty'), 8000, id);
    assert.match($('pvTitle').textContent, title);
    assert.deepEqual(rows().filter((r) => r.classList.contains('on')).map((r) => r.dataset.id), [id]);
  }
  rows().find((r) => r.classList.contains('on')).click();
  await page.until(() => $('pvAside').classList.contains('is-empty'), 4000, 'a second tap closes it');
  assert.equal(rows().filter((r) => r.classList.contains('on')).length, 0);
  const f = routeFacts().find((x) => x.item.routeId === 'angliru'), before = minutesOf(f), was = settings.ftp;
  settings.ftp = 300; assert.ok(minutesOf(f) < before * 0.8); settings.ftp = was;
  $('routesView').querySelector('[data-rview="globe"]').click();
  assert.equal($('routeList').hidden, true);
  assert.equal(settings.routesView, 'globe');
  assert.deepEqual(page.errors.map(String), []);
});

test('on a narrow screen a route opens under its own row, another closes it, and it closes', async () => {
  page.window.happyDOM.setViewport({ width: 390, height: 844 });
  $('routesView').querySelector('[data-rview="list"]').click();
  const open = () => $('pvAside').parentElement.querySelector(':scope > .rl-row')?.dataset.id;
  for (const id of ['builtin-park-siena', 'builtin-park-madrid']) {
    rows().find((r) => r.dataset.id === id).click();
    await page.until(() => page.loading.previewRoute?.itemId === id && !$('pvAside').classList.contains('rl-loading'), 8000, id);
    assert.equal(open(), id);
  }
  sortBy('length');
  assert.equal(open(), 'builtin-park-madrid', 'still under its row after a sort');
  rows().find((r) => r.classList.contains('on')).click();
  assert.equal(open(), undefined);
  $('routesView').querySelector('[data-rview="globe"]').click();
  assert.equal($('pvAside').parentElement, doc.querySelector('.setup-grid'), 'its own column again');
  assert.deepEqual(page.errors.map(String), []);
});
