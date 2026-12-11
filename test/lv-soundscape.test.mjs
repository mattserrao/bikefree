// Long Valley's soundscape [11 Dec 2026] (js/world/toolbox/landmarks/longvalley/soundscape.js): the pure parts — the
// sources heard by distance on the grid, the bells' strokes from the ride's clock, the wind bed from the shared gusts —
// and its sources built from the map's hero data (no Web Audio in node: the tick stays silent and cheap).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fall, windPush, windBedLevel, clockHour, KEY_HOUR, bellCount, bellsAt, hours, panOf, SourceGrid, resample, soundscapeModels, SOUND_CELL_M } from '../js/world/toolbox/landmarks/longvalley/soundscape.js';
import { makeProjection } from '../js/world/toolbox/core/geo.js';

const R = (p) => new URL(`../${p}`, import.meta.url);

test('soundscape: fall-off and pan', () => {
  assert.equal(fall(0, 100), 1); assert.equal(fall(100, 100), 0); assert.equal(fall(150, 100), 0); assert.equal(fall(50, 100), .25);
  // camera right = +x: a source to the east is on the right, to the west on the left, ahead/behind centred
  assert.ok(panOf(100, 0, 0, 0, 1, 0) > .6); assert.ok(panOf(-100, 0, 0, 0, 1, 0) < -.6);
  assert.ok(Math.abs(panOf(0, -100, 0, 0, 1, 0)) < 1e-9); assert.equal(panOf(1, 1, 0, 0, 1, 0), 0);
});

test('soundscape: the grid hears the loudest source of each kind, within its radius only', () => {
  const g = new SourceGrid();
  g.add('bell', 0, 0, 1600, 1, { f: 330 });
  g.add('bell', 900, 0, 1600, .5);
  g.add('fountain', 10, 0, 45);
  g.add('fountain', 600, 0, 45);
  g.add('surf', SOUND_CELL_M - 5, 0, 300);   // (its disc reaches into the cells round it)
  const out = g.hear(30, 0);
  assert.equal(out.bell.s.f, 330); assert.ok(Math.abs(out.bell.l - fall(30, 1600)) < 1e-12);
  assert.equal(out.fountain.x, 10); assert.ok(out.fountain.l > .3);
  assert.ok(out.surf.l > 0);
  g.hear(1200, 0, out);   // (out reused: kinds not heard drop to 0)
  assert.equal(out.fountain.l, 0); assert.equal(out.bell.x, 900, 'the quieter bell, much nearer, is the louder there'); assert.ok(out.surf.l === 0);
  g.hear(-SOUND_CELL_M * 3 - 1, 0, out);   // a cell the surf's disc doesn't reach
  assert.equal(out.surf.l, 0);
  assert.equal(g.add('x', NaN, 0, 10), null);
  // resampled lines: points every step
  const pts = resample([{ x: 0, z: 0 }, { x: 100, z: 0 }, { x: 100, z: 50 }], 40);
  assert.deepEqual(pts.map((p) => [Math.round(p.x), Math.round(p.z)]), [[0, 0], [40, 0], [80, 0], [100, 20]]);
});

test('soundscape: the bells strike the hour from the ride\'s clock, 7:00 to 21:00', () => {
  assert.equal(clockHour(0), 6); assert.equal(clockHour(1), 22); assert.equal(clockHour(.375), 12); assert.equal(clockHour(2), 22);
  assert.deepEqual([0, 1, 7, 11.9, 12, 12.5, 13, 18, 21, 23.99].map(bellCount), [12, 1, 7, 11, 12, 12, 1, 6, 9, 11]);
  assert.deepEqual([6, 6.99, 7, 12, 21, 21.9, 22].map(bellsAt), [false, false, true, true, true, true, false]);
  assert.ok(!bellsAt(KEY_HOUR.night)); assert.ok(bellsAt(KEY_HOUR.midday));
  assert.equal(hours(12, 8, 22), 1); assert.equal(hours(5, 8, 22), 0); assert.equal(hours(8, 8, 22), .5);
});

test('soundscape: the wind bed follows bfWindAt (wind.js) at the camera', () => {
  // the GLSL, by hand, at a few points
  const glsl = (x, z, t, dx, dz, k) => {
    const l = Math.hypot(dx, dz), ux = dx / l, uz = dz / l, along = x * ux + z * uz, across = x * -uz + z * ux;
    const front = .5 + .5 * Math.sin(along * .05 - t * .3 + Math.sin(across * .013 + t * .05) * 2.);
    return Math.hypot(ux, uz) * (.35 + .65 * front ** 3) * k;
  };
  for (const [x, z, t] of [[0, 0, 0], [123, -456, 7.5], [-3000, 2500, 1234.5]]) assert.ok(Math.abs(windPush(x, z, t, .8, .6, 1) - glsl(x, z, t, .8, .6, 1)) < 1e-12);
  let lo = 9, hi = 0;
  for (let i = 0; i < 2000; i++) { const p = windPush(i * 3.7, i * -1.3, i * .05); lo = Math.min(lo, p); hi = Math.max(hi, p); }
  assert.ok(lo >= .35 - 1e-9 && lo < .37, `lo ${lo}`); assert.ok(hi <= 1 + 1e-9 && hi > .95, `hi ${hi}`);
  assert.ok(Math.abs(windPush(10, 20, 3, .8, .6, .5) - windPush(10, 20, 3) * .5) < 1e-12, 'the night\'s half wind');
  assert.ok(windBedLevel(1) > windBedLevel(.35)); assert.ok(windBedLevel(1, 1500) > windBedLevel(1, 0)); assert.ok(windBedLevel(1, 9000) < .15);
});

test('soundscape: its sources come from the map\'s hero data', () => {
  const json = JSON.parse(readFileSync(R('routes/cities/longvalley-heroes.json'), 'utf8'));
  const map = JSON.parse(readFileSync(R('routes/cities/longvalley.json'), 'utf8'));
  const proj = makeProjection(map.origin.lat, map.origin.lon), local = (a, o) => proj.toLocal(a, o);
  const host = { heroJson: json, camera: null, disposables: new Set(), own(x) { this.disposables.add(x); return x; } };
  const S = soundscapeModels({ local, host, S: null, glows: [], L: {} });
  S.finish();
  assert.ok(host.lvSoundStats.sources > 300, JSON.stringify(host.lvSoundStats));
  assert.ok(host.lvSoundStats.bells >= 6, 'Kerbrume, Pommeraye, the villages on their boards');
  assert.equal(host.disposables.size, 1, 'the loops stopped with the map');
  // heard where they should be
  const at = (lat, lon) => local(lat, lon), G = host.lvSoundGrid;
  const near = (lat, lon) => { const q = at(lat, lon); const o = G.hear(q.x, q.z); return Object.fromEntries(Object.entries(o).filter(([, b]) => b.l > .01).map(([k, b]) => [k, b.l])); };
  const pomm = near(44.3339583, -3.3967404);   // Pommeraye's fountain
  assert.ok(pomm.fountain > .8 && pomm.bell > .5 && pomm.cafe > 0, JSON.stringify(pomm));
  const port = near(44.3171883, -3.4962345);   // the harbour
  assert.ok(port.gulls > .5, JSON.stringify(port));
  const lock = near(44.3290753, -3.4687073);   // Écluse 1
  assert.ok(lock.sluice > .5 && lock.lap > 0, JSON.stringify(lock));
  const vines = near(44.2768893, -3.3795932);   // a plot of the Vignes de la Vive
  assert.ok(vines.vines > .5, JSON.stringify(vines));
  const gorge = near(44.2866142, -3.4013621);   // the gorge's cows
  assert.ok(gorge.cows > .5, JSON.stringify(gorge));
  assert.ok(near(44.2791931, -3.4874484).surf > 0 || near(44.298643, -3.5136813).surf > .5, 'the cliffs\' surf');
  // tick: no camera → nothing; a camera with no Web Audio (node) → silent, no throw
  S.tick(0);
  const p = at(44.3339583, -3.3967404);
  host.camera = { position: { x: p.x, y: 400, z: p.z }, matrixWorld: { elements: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] } };
  host.world = { source: () => ({ paused: false }), rideDay: { f: .4 } };
  for (let i = 0; i < 40; i++) S.tick(i / 60, 1 / 60);
  S.setNight(1); S.tick(1);
});
