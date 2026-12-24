// [home, 14 Dec 2026] The home screen above the menu (js/app/home.js): it opens first; the profile, devices with the demo
// under them, achievements, kit, fitness (coming soon), settings; Routes · Workouts · Races; the breadcrumb and the logo
// home; Free ride's tab hidden; the race setup out of Ride options; the Colombia map's wider frame.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp();
const { $ } = page;
const doc = page.window.document;
after(() => page.restore());

test('the app opens on the home screen: you, your devices (the demo under them) and the three ways to ride', async () => {
  assert.equal($('setup').dataset.view, 'home');
  assert.equal($('crumb').hidden, true);
  assert.ok($('hub').contains($('devicesSec')), 'the pairing card on the home screen');
  assert.equal($('devicesSec').hidden, false);
  assert.ok($('hub').contains($('demoBtn')), 'the demo under the devices');
  assert.equal(doc.querySelector('header #demoBtn'), null, 'not in the header');
  assert.match($('demoLabel').textContent, /No trainer\? Ride the demo/);
  assert.match($('hpAcct').textContent, /^Saved on this device/, '[1.5.1] accounts: no longer "coming soon"');
  assert.match(doc.querySelector('.hp-fit').textContent, /coming soon/, '[1.1.0] Fitness: a small line');
  assert.deepEqual([...doc.querySelectorAll('.hub-mode')].map((b) => b.dataset.view), ['routes', 'races']);   // ([workouts on routes] Workouts is an option on a route)
  assert.equal($('hubSettings'), null, '[menu tidy] no Settings card: it is in the header');
  assert.match(doc.querySelector('.hub-mode[data-view="routes"] img').getAttribute('src'), /goingtothesun\.webp$/);
  assert.match(doc.querySelector('.hub-mode[data-view="races"] img').getAttribute('src'), /picodeaguila\.webp$/);
  assert.equal(doc.querySelector('.hub-mode[data-view="routes"] small').textContent, 'Select a single route to ride');
  await page.until(() => /of \d+ earned/.test($('hubAchCount').textContent), 4000, 'the achievements count');
  await page.until(() => /Level \d+/.test($('hpFacts').textContent), 4000, 'the level');
  assert.deepEqual(page.errors.map(String), []);
});

test('Routes, Workouts and Races one level down: the breadcrumb, and the logo back home', () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  assert.equal($('setup').dataset.view, 'routes');
  assert.equal($('crumb').hidden, false);
  assert.equal($('crumbName').textContent, 'Routes');
  assert.equal(doc.querySelector('.ride-tab[data-mode="route"]').getAttribute('aria-selected'), 'true');
  assert.equal(doc.querySelector('.ride-tab[data-mode="free"]').hidden, true, 'Free ride hidden for now');
  assert.equal($('raceSeg'), null, 'no race in Ride options');
  assert.ok($('pacerSeg'), 'the pacer stays on the route preview');
  $('homeLink').click();
  assert.equal($('setup').dataset.view, 'home');
  doc.querySelector('.hub-mode[data-view="races"]').click();
  assert.equal($('crumbName').textContent, 'Races');
  assert.ok($('rvRoutes').querySelectorAll('button[data-id]').length > 5, 'the routes a race can run on');
  assert.ok(!$('rvRoutes').querySelector('[data-id="builtin-endless"]'), 'not Endless');
  $('homeLink').click();
  assert.deepEqual(page.errors.map(String), []);
});

test('[france] Routes: the painted map on top, a row of cards a region; a card opens its route, the map bar goes back', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  const rows = () => [...$('routeCarousels').querySelectorAll('.tc-region')], names = (r) => [...$('routeCarousels').querySelectorAll(`[data-region="${r}"] .tc-card b`)].map((b) => b.textContent);
  await page.until(() => rows().length >= 7, 4000, 'the rows');
  assert.deepEqual(rows().map((r) => r.dataset.region), ['france', 'italy', 'colombia', 'andes', 'spain', 'japan', 'greece', 'nz', 'norway', 'alps', 'safrica', 'australia', 'patagonia', 'morocco', 'canaries', 'vietnam', 'iceland', 'eafrica', 'brazil', 'britain', 'hawaii', 'taiwan', 'mannin', 'belgium', 'romania', 'canada', 'pakistan', 'kyrgyzstan', 'srilanka', 'emirates', 'montenegro', 'us', 'brumes', 'other', 'mine'], '([globe] the countries first, then the home island)');
  assert.ok($('placeMap').classList.contains('at-home'), "no WebGL here, so no globe: Côte des Brumes' map on top, as before");
  assert.deepEqual(names('france'), ['Roubaix', 'Mont Ventoux', "Alpe d'Huez", 'Paris', 'Col du Tourmalet']);
  assert.deepEqual(names('andes'), ['Valle Sagrado', 'Machu Picchu', 'Death Road', 'Salar de Uyuni']);
  assert.deepEqual(names('spain'), ['Jaizkibel', 'Sa Calobra', 'Angliru', 'Madrid']);
  assert.deepEqual(names('nz'), ['Aoraki / Mount Cook', 'Crown Range', 'Milford Road', 'Queenstown']);
  assert.deepEqual(names('morocco'), ['Merzouga', 'Dadès Gorge', 'Tizi n’Tichka', 'Marrakech']);
  assert.deepEqual([names('hawaii'), names('taiwan'), names('mannin')], [['Haleakalā'], ['Wuling Pass'], ['Snaefell Mountain']]); assert.ok(names('italy').includes('Stelvio'));
  assert.deepEqual(names('patagonia'), ['Torres del Paine', 'Fitz Roy', 'Cerro Castillo', 'Ushuaia']);
  assert.deepEqual(names('australia'), ['Twelve Apostles', 'Silverton', 'Falls Creek', 'Sydney']);
  assert.deepEqual(names('safrica'), ['Cape Point', 'Franschhoek Pass', 'Swartberg Pass', 'Chapman’s Peak']);
  assert.deepEqual(names('alps'), ['Tremola', 'Furka Pass', 'Grossglockner', 'Lavaux']);
  assert.deepEqual(names('norway'), ['Atlantic Road', 'Trollstigen', 'Dalsnibba', 'Lofoten']);
  assert.deepEqual(names('greece'), ['Santorini', 'Meteora', 'Mount Olympus', 'Athens']);
  assert.deepEqual(names('japan'), ['Shimanami Kaidō', 'Kyoto', 'Mount Fuji', 'Tokyo']);
  assert.deepEqual(names('italy'), ['Cipressa e Poggio', 'Siena', 'Ghisallo', 'Venice and Burano', 'Tre Cime', 'Stelvio', 'Amalfi Coast']);
  assert.ok(['Osnabrück', 'Velodrome', 'Endless'].every((n) => names('other').includes(n)), names('other').join());
  assert.ok(names('brumes').length > 10 && names('us').includes('Central Park'));
  $('routeCarousels').querySelector('[data-id="builtin-park-siena"]').click();
  assert.equal($('pmName').textContent, 'Siena');
  assert.equal($('pmBack').hidden, false);
  assert.ok($('routeCarousels').querySelector('[data-id="builtin-park-siena"]').classList.contains('on'));
  $('routeCarousels').querySelector('[data-place="builtin-graph-outwest"]').click();
  assert.equal($('placePanel').hidden, false, "a city's routes under its map");
  $('pmBack').click();
  await page.until(() => $('placeMap').classList.contains('at-home'), 4000, 'back to Côte des Brumes');
  assert.equal($('placePanel').hidden, true);
  $('homeLink').click();
  assert.deepEqual(page.errors.map(String), []);
});

test('[1.0.1] the big cards\' live lines, and the demo without "(holds 15 mph)"', async () => {
  await page.until(() => $('hmRoutesLive').textContent && $('hmRacesLive').textContent, 4000, 'the live lines');
  assert.match($('hmRoutesLive').textContent, /^(Featured|Last ride) · /);
  assert.match($('hmRacesLive').textContent, /^(New|Under way) · /);
  assert.equal(doc.querySelectorAll('.hub-mode[data-view="routes"] .hm-pics img').length, 4);
  assert.doesNotMatch($('demoLabel').textContent, /mph/);
});

test('Endless is a card in Other, and it opens Endless', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  $('routeCarousels').querySelector('[data-place="endless"]').click();
  await page.until(() => /Endless/.test($('pvTitle').textContent || ''), 4000, 'Endless previewed');
  $('pmBack').click(); $('homeLink').click();
  assert.deepEqual(page.errors.map(String), []);
});

test('[1.0.2] Routes opens with no route picked: the preview is the prompt until one is clicked; another place empties it again', async () => {
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  await page.until(() => $('pvAside').classList.contains('is-empty'), 4000, 'the empty preview');
  assert.equal($('pvEmpty').hidden, false);
  assert.equal($('cityList').querySelector('.city-row.on'), null, 'no route marked in the list');
  await page.until(() => $('cityList').querySelector('.city-row-btn, [data-id]'), 4000, 'the routes listed');
  ($('cityList').querySelector('.city-row-btn') || $('cityList').querySelector('[data-id]')).click();
  await page.until(() => !$('pvAside').classList.contains('is-empty'), 4000, 'a route picked');
  $('routeCarousels').querySelector('[data-place="builtin-graph-outwest"]').click();
  await page.until(() => $('pvAside').classList.contains('is-empty'), 4000, "empty again on a city's card");
  $('pmBack').click();
  $('homeLink').click();
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  assert.ok($('pvAside').classList.contains('is-empty'), 'and on coming back to Routes');
  $('homeLink').click();
  assert.deepEqual(page.errors.map(String), []);
});

test('[1.0.2] a short circuit raced in laps: Circuit de Kerbrume, 3 laps (its card says so; the race is three laps long)', async () => {
  doc.querySelector('.hub-mode[data-view="races"]').click();
  doc.querySelector('[data-rtab="tours"]').click();
  await page.until(() => $('rvTours').querySelector('[data-tour="tour-kerbrume"]'), 4000, 'the tours');
  if ($('startBtn').disabled) { $('trainerBtn').click(); await page.until(() => !$('startBtn').disabled, 4000, 'the trainer'); }
  $('rvTours').querySelector('[data-tour="tour-kerbrume"]').click();   // ([1.2.0] the card flips open: its stages and Start)
  const f = doc.querySelector('.tf[data-tour="tour-kerbrume"]');
  assert.match(f.textContent, /Circuit de Kerbrume · 3 laps/);
  f.querySelector('[data-tf-go]').click();
  await page.until(() => page.bike.race && $('loadScreen').hidden, 10000, 'stage 1 loaded');
  const r = page.bike.session.route, lap = r.netRide && !r.netOpen ? r.lapM : r.total;
  assert.ok(Math.abs(page.bike.race.finishM - 3 * lap) < 1, `${page.bike.race.finishM} vs 3 × ${lap}`);
  assert.deepEqual(page.errors.map(String), []);
});

test('[1.0.2] your last ride (its numbers; Ride it again picks its route)', async () => {
  $('homeLink').click();
  const route = page.loading.previewRoute;
  await page.bike.store.saveRide({ id: 'r-last-test', startedAt: Date.now() - 3600e3, name: route.name, mode: 'route', itemId: route.itemId,
    summary: { distanceM: 18500, timerS: 2700, ascentM: 420, avgPower: 205 }, samples: [], events: [], laps: [] });
  doc.querySelector('.hub-mode[data-view="routes"]').click();
  $('homeLink').click();
  await page.until(() => !$('hubLast').hidden, 4000, 'the last ride');
  assert.match($('hubLast').textContent, new RegExp(route.name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
  assert.match($('hubLast').textContent, /205\s*avg W/);
  $('lsAgain').click();
  await page.until(() => $('setup').dataset.view === 'routes' && !$('pvAside').classList.contains('is-empty'), 4000, 'its route picked on Routes');
  assert.equal(page.loading.previewRoute, route);
  $('homeLink').click();
  assert.deepEqual(page.errors.map(String), []);
});

test('[globe declutter] the rows by continent: one-route countries share a row, the unnamed rows follow', async () => {
  const { rowsByContinent } = await import('../js/app/route-carousels.js');
  const row = (key, n) => ({ key, name: key, cards: Array.from({ length: n }, (_, i) => ({ id: `${key}${i}` })) });
  const out = rowsByContinent([row('france', 5), row('belgium', 1), row('romania', 1), row('taiwan', 1), row('japan', 4), row('canada', 0), row('mine', 0)],
    [{ name: 'Europe', regions: ['france', 'belgium', 'romania'] }, { name: 'Asia', regions: ['japan', 'taiwan'] }, { name: 'North America', regions: ['canada'] }]);
  assert.deepEqual(out.map((r) => [r.key, r.name, r.cards.length]), [['france', 'france', 5], ['belgium romania', 'More of Europe', 2], ['japan', 'japan', 4], ['taiwan', 'taiwan', 1], ['mine', 'mine', 0]]);
});
