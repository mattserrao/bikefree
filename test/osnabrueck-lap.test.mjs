// [osnabrueck] The lollipop lap (catalog "lapLoop" + "retrace": js/routes.js): the lake loop, the stick east, the loop
// round the Schoeller works, and the stick ridden back. The way back maps onto the stick (out = mirrorM − s), the leg
// is the whole lap, and the menu measures it as one 28 km lap (not the 16.65 km to the turn: that made it "Hilly").
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildCatalogRoute } from '../js/routes.js';
import { finishDistanceM, legSpan, haversine } from '../js/gpx.js';
import { legLength, startPosition } from '../js/route-plan.js';
import { bootApp } from './dom-app.mjs';

const json = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const index = json('routes/parks/index.json');
const item = { ...index.find((r) => r.id === 'osnabrueck'), routeId: 'osnabrueck' };
const lap = json('tools/osnabrueck/lap.json');   // the build's own numbers (tools/build_osnabrueck.py)
const route = buildCatalogRoute(readFileSync(new URL('../routes/parks/osnabrueck.gpx', import.meta.url), 'utf8'), item);
const at = (s) => { const i = Math.max(0, Math.min(route.dist.length - 1, Math.round(s / 10))); return { lat: route.lat[i], lon: route.lon[i] }; };
/** The way out's metre for a lap metre (js/world/world.js: the rider's `out`). */
const outOf = (s) => (route.turnS && s > route.turnS ? (route.mirrorM ?? route.total) - s : s);

test('buildCatalogRoute with retrace: a closed lap, its turn at the end of the east loop, the mirror on the stick', () => {
  assert.ok(route.lapLoop && route.closed, 'a lap loop');
  assert.ok(route.total > 28400 && route.total < 28700, `the lap is 28.5 km (with the Hauptbahnhof detour) (${route.total})`);
  assert.equal(route.turnIdx, Math.round(item.retrace.turnM / 10));
  assert.equal(route.turnS, route.dist[route.turnIdx]);
  assert.ok(Math.abs(route.turnS - item.retrace.turnM) <= 10);
  assert.deepEqual(route.retrace, { loopM: item.retrace.loopM });
  const ideal = 2 * route.turnS - item.retrace.loopM;
  assert.ok(Number.isFinite(route.mirrorM) && Math.abs(route.mirrorM - ideal) <= 20, `mirrorM ${route.mirrorM} within 20 m of 2·turnS − loopM (${ideal})`);
  // no there-and-back mirroring: the GPX's own lap
  assert.ok(!route.mirrored && !route.outAndBack);
});

test('the leg, its span and the finish: the whole lap', () => {
  assert.equal(legLength(route), route.total);
  for (const s of [0, 5000, route.turnS - 10, route.turnS + 10, 25000]) assert.deepEqual(legSpan(route, s), [0, route.total], `legSpan at ${s}`);
  assert.equal(finishDistanceM(route, 0), route.total);
  assert.ok(Math.abs(finishDistanceM(route, 10000) - (route.total - 10000)) < 1e-6);
  assert.ok(Math.abs(finishDistanceM(route, route.turnS + 100) - (route.total - route.turnS - 100)) < 1e-6, 'past the turn: on to the finish, not a second leg');
  // a start chip on the lap: never "the way back" — reverse lands where forward does
  assert.equal(startPosition(route, { offsetM: 3000 }), 3000);
  assert.equal(startPosition(route, { reverse: true, offsetM: 3000 }), 3000);
});

test('the way out mapping: the turn maps onto itself, the finish onto the lake loop\'s end at J1', () => {
  assert.equal(outOf(route.turnS), route.turnS);
  const end = outOf(route.total);
  assert.ok(Math.abs(end - lap.lakeM) <= 20, `out(total) ${end} at the lake loop's end (${lap.lakeM})`);
  assert.ok(haversine(at(end), at(0)) < 25, 'the lake loop\'s end is J1, where the lap starts');
  // along the way back the rider is on the stick's line (the other lane): within a few metres of the way out's point
  let worst = 0;
  for (let s = route.turnS + 30; s < route.total - 30; s += 97) worst = Math.max(worst, haversine(at(s), at(outOf(s))));
  assert.ok(worst < 15, `the way back retraces the stick (worst ${worst.toFixed(1)} m)`);
  // just past the turn the way back starts at J2, where the east loop began
  assert.ok(Math.abs(outOf(route.turnS + 10) - (route.turnS - item.retrace.loopM)) <= 30);
});

// the menu, in a DOM (test/dom-app.mjs): the card's tags, its line, and the route options
const page = await bootApp({ files: { 'routes/cities/index.json': { ...json('routes/cities/index.json'), cities: [] } } });
after(() => page.restore());

test('the menu: a lollipop lap is measured by its whole lap (not "Hilly"), and has no Forward/Reverse', async () => {
  const it = page.menu.routeItems.find((r) => r.id === 'builtin-park-osnabrueck');
  assert.ok(it, 'Osnabrück is in the menu');
  const tags = page.menu.goalTags(it);
  // ≈ 255 m over 28.5 km ≈ 9 m/km: neither flat (< 6) nor hilly (≥ 12); under 30 km: not long
  assert.ok(!tags.includes('hilly'), `tags ${tags}`);
  assert.ok(!tags.includes('flat') && !tags.includes('short') && !tags.includes('long'), `tags ${tags}`);
  const hh = page.menu.routeItems.find((r) => r.id === 'builtin-park-hetchhetchy');
  if (hh) assert.ok(!page.menu.goalTags(hh).includes('short'), 'Hetch Hetchy: a 29 km lap');
  // the preview and the route options: a lap, one way round
  const { $ } = page;
  const card = () => { if (!$('routeCards').querySelector('.rcard[data-id="builtin-park-osnabrueck"]')) $('pmBack')?.click(); return $('routeCards').querySelector('.rcard[data-id="builtin-park-osnabrueck"]'); };
  assert.doesNotMatch(card().querySelector('.rtags')?.textContent || '', /Hilly/);
  card().click();
  await page.until(() => { const r = page.menu.routeCache.get('builtin-park-osnabrueck'); return r && page.loading.previewRoute === r && $('pvTitle').dataset.full === r.name; }, 15000, 'Osnabrück in the preview');
  assert.ok($('dirSeg').hidden, 'no Forward/Reverse on a lap loop');
  assert.match($('pvFacts').textContent, /(28\.5 ?km|17\.7 ?mi) lap/, 'the whole lap (the test DOM is en-US: miles)');
  assert.doesNotMatch($('startStops').textContent, /Far end/);
  assert.doesNotMatch($('rideOptsSum').textContent, /Forward|Reverse/);
});
