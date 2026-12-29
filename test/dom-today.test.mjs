// [1.26.0] "Today's ride" on the home screen (js/app/today.js): its three cards, what they suggest, and Ride now.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { bootApp } from './dom-app.mjs';

const page = await bootApp();
const { $ } = page;
after(() => page.restore());
const { easySpin, somewhereNew, GENTLE, NEW_RIDES } = await import('../js/app/today.js');
const { routeFacts, minutesOf } = await import('../js/app/route-browser.js');
const { FLAGS } = await import('../js/app/flags.js');
const { settings } = await import('../js/app/core.js');
const keys = () => [...$('hubCont').querySelectorAll('.td-slide')].map((s) => s.dataset.slide);

test('a new rider: three gentle rides, saying why; arrows and dots', async () => {
  await page.until(() => keys().length === 3, 6000, 'the rides');
  assert.deepEqual(keys(), ['gentle0', 'gentle1', 'gentle2']);
  assert.match($('hubCont').textContent, /A good first ride\s*Central Park/);
  for (const x of GENTLE) { const f = routeFacts().find((r) => r.item.routeId === x[0]); assert.ok(minutesOf(f) <= 40 && f.steep <= 4 && f.pic, `${x[0]}: ${minutesOf(f)} min, ${f.steep} %`); }
  const on = () => [...$('hubCont').querySelectorAll('.td-dots button')].findIndex((b) => b.classList.contains('on'));
  assert.equal(on(), 0);
  $('hubCont').querySelector('[data-td="-1"]').click(); assert.equal(on(), 2, 'round the back');
  $('hubCont').querySelector('[data-td-to="0"]').click(); assert.equal(on(), 0);
  $('hubCont').querySelector('[data-today-see]').click(); assert.match($('routeDlg').textContent, /Central Park/); $('routeDlg').close();
});

test('a few rides in: the easy spin, a tour to start, somewhere new', async () => {
  for (let k = 0; k < NEW_RIDES; k++) await page.bike.store.saveRide({ id: `t-${k}`, name: 'Paris', mode: 'route', itemId: 'builtin-park-paris', startedAt: Date.now() - k * 864e5, profileId: page.bike.profiles.active.id, summary: { distanceM: 9000, timerS: 1800, ascentM: 40, avgPower: 150 }, samples: [] });
  page.document.dispatchEvent(new page.window.Event('bf:home'));
  await page.until(() => keys()[0] === 'easy', 6000, 'the suggestions');
  assert.deepEqual(keys(), ['easy', 'tour', 'new']);
  assert.match($('hubCont').textContent, /Suggested for today[\s\S]*A tour to start[\s\S]*Somewhere new/);
  await page.until(() => $('homeRows').querySelector('[data-row="climbs"]'), 4000, 'the long climbs');
});

test('the easy spin is flat and about half an hour, every day and at any FTP', () => {
  const was = settings.ftp, seen = new Set();
  for (const ftp of [80, 120, 200, 300, 420]) {
    settings.ftp = ftp;
    for (let d = 0; d < 20; d++) { const x = easySpin(routeFacts(), d); assert.ok(x, `${ftp} W`); assert.ok(x.min >= 26 && x.min <= 34, `${ftp} W: ${x.f.name} ${x.min}`); assert.ok(x.f.steep <= 4); seen.add(x.f.id); }
  }
  settings.ftp = was;
  assert.ok(seen.size >= 10, `${seen.size} different routes`);
});

test('somewhere new: a country not ridden; all ridden, a route that is not', () => {
  const facts = routeFacts(), all = new Set(FLAGS.map((f) => f.code));
  for (let d = 0; d < 40; d++) assert.ok(somewhereNew(facts, new Set(), [], d).min <= 75);
  const left = new Set(all); left.delete('JP');
  const x = somewhereNew(facts, left, [], 3);
  assert.equal(x.flag.code, 'JP'); assert.equal(x.f.cc, 'JP');
  const last = new Set(all); last.delete('AT'); assert.equal(somewhereNew(facts, last, [], 1).flag.code, 'AT', 'a long one, when it is the last');
  const y = somewhereNew(facts, all, facts.slice(1).map((f, i) => ({ itemId: f.id, startedAt: 1000 + i })), 5);
  assert.equal(y.flag, null); assert.ok(y.f);
});

test('Ride now: straight onto the road, to a finish line; your own choices as they were', async () => {
  const length = JSON.stringify(settings.rideLength ?? null);
  $('trainerBtn').click();
  await page.until(() => $('hubCont').querySelector('[data-today="easy"]:not([data-pair])'), 6000, 'the trainer paired');
  const want = easySpin();
  $('hubCont').querySelector('[data-today="easy"]').click();
  await page.until(() => page.bike.session.route && !$('rideScreen').hidden && $('loadScreen').hidden, 15000, 'the ride');
  const s = page.bike.session, m = want.cutM || want.f.km * 1000 * want.laps;
  assert.equal(page.bike.race, null, 'not a race');
  assert.ok(Math.abs(s.routeFinishM - m) < 200, `finish at ${s.routeFinishM}, want ${m}`);
  assert.equal(JSON.stringify(settings.rideLength ?? null), length);
  assert.ok(minutesOf(want.f) > 0);
  assert.deepEqual(page.errors.map(String), []);
});
