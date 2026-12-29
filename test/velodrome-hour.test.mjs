// The Hour record (js/velodrome/hour.js, js/session.js): the clock counts down and never stops, a 3-2-1 standing start, the gap to your best hour,
// the pace, the calls, the hall's light. [hour record, 28 Dec 2026]
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { HOUR, HourRide, bestAt, countOf, hourHeat, clockText } from '../js/velodrome/hour.js';
import { showFor, nextFlash, SHOW } from '../js/velodrome/show.js';
import { bandWords } from '../js/world/velodrome/band.js';
import { Session, STAND_S } from '../js/session.js';
import { makeVelodromeRoute } from '../js/velodrome/track.js';

const ride = (h, v, from = 0, to = HOUR.s + 1) => { const out = []; for (let t = from + .25; t <= to; t += .25) out.push(...h.update(t, h.m + v * (t - h.t))); return out; };

test('an even hour: each call once and in order, then its distance at sixty minutes exactly', () => {
  const h = new HourRide(), out = ride(h, 10);
  assert.deepEqual(out.map((e) => e.text || e.id), [...HOUR.calls.map((c) => c[1]), 'over']);
  assert.ok(Math.abs(h.score() - 36000) < 1e-3); assert.equal(h.track.length, 361); assert.ok(Math.abs(h.track[180] - 18000) < 1e-3);
  assert.deepEqual(h.update(3700, 40000), []); assert.ok(Math.abs(h.score() - 36000) < 1e-3, 'riding on adds nothing');
});
test('against your best: its own track where it has one, even pace where it has not; past it is called once, before the end', () => {
  const slowStart = Array.from({ length: 361 }, (_, i) => (i <= 180 ? i * 80 : 14400 + (i - 180) * 120));   // 28.8 km/h, then 43.2
  assert.equal(bestAt({ m: 36000 }, 1800), 18000); assert.equal(bestAt({ m: 36000, track: slowStart }, 1800), 14400); assert.equal(bestAt(null, 5), null);
  const h = new HourRide({ m: 35000 }), out = ride(h, 10); assert.equal(out.filter((e) => e.id === 'past').length, 1); assert.ok(out.findIndex((e) => e.id === 'past') < out.findIndex((e) => e.id === 'over'));
  const b = new HourRide({ m: 36000, track: slowStart }); ride(b, 9, 0, 1800); assert.ok(Math.abs(b.gapM() - 1800) < 1);
  assert.equal(ride(new HourRide({ m: 37000 }), 10).filter((e) => e.id === 'past').length, 0);
});
test('the pace: nothing at first, then what the last five minutes lead to', () => {
  const h = new HourRide(); ride(h, 10, 0, 100); assert.equal(h.projected(), null); ride(h, 10, 100, 1800); assert.ok(Math.abs(h.projected() - 36000) < 1);
  ride(h, 5, 1800, 2100); assert.ok(Math.abs(h.projected() - (18000 + 1500 + 5 * 1500)) < 20);
});
test('a jump in the clock fills the way and does not read out every call it passed', () => {
  const h = new HourRide(); ride(h, 10, 0, 60); assert.deepEqual(h.update(3590, 35900), []); assert.equal(h.track.length, 360); assert.ok(Math.abs(h.track[200] - 20000) < 1);
});
test('the clock and the last ten seconds', () => {
  assert.equal(clockText(3600), '60:00'); assert.equal(clockText(59.2), '1:00'); assert.equal(clockText(0), '0:00');
  assert.equal(countOf(3589), null); assert.equal(countOf(3590), 10); assert.equal(countOf(3599.5), 1); assert.equal(countOf(3600), null);
});
test('the hall builds: calm at first, full in the last minutes, no camera flashes before the last one', () => {
  assert.equal(hourHeat(300), 0); assert.equal(hourHeat(3300), 1); let was = -1;
  for (let t = 0; t < 3540; t += 60) { const w = showFor({ event: true, heat: hourHeat(t) }); assert.equal(w.mood, 'calm'); assert.ok(w.gala >= was); was = w.gala; assert.equal(nextFlash(w), null); }
  assert.equal(was, SHOW.last.gala); assert.equal(showFor({ togo: 1, heat: 1 }).mood, 'last');
});
test('the band of light: the clock, the pace, the gap, your best', () => {
  assert.deepEqual(bandWords({ band: { clock: '30:00', pace: '35.1 km', gap: '−40 m', behind: true, best: '35.40 km' } }).map((q) => q.slice(0, 2).join(' ').trim()), ['30:00', 'ON PACE 35.1 km', 'GAP −40 m', 'BEST 35.40 km']);
});

const track = await makeVelodromeRoute(), open = []; after(() => { for (const s of open) s.stopClock(); });
function at() {
  const trainer = Object.assign(new EventTarget(), { connected: true, demo: false, lastDataAt: Infinity, data: { powerW: 0, cadenceRpm: 0, speedKph: 0 }, setErgWatts: async () => {}, setGrade: async () => {} });
  const s = new Session({ trainer, ride: Object.assign(new EventTarget(), { vibrate() {} }), hr: new EventTarget(), log() {}, settings: { riderKg: 75, bikeKg: 9, ftp: 200, difficulty: 100, startGear: 12 } });
  s.stopClock(); open.push(s); s.setRoute(track, 0); s.trackEvent = 'hour';
  return { s, pedal: (w) => Object.assign(trainer.data, { powerW: w, cadenceRpm: w ? 90 : 0 }), ticks: (n) => { for (let i = 0; i < n; i++) s._tick(); } };
}
test('the standing start: your first stroke starts 3-2-1, you stand still until GO, then the clock runs whatever you do', () => {
  const { s, pedal, ticks } = at(); ticks(8); assert.ok(s.standing && !s.running && s.standLeft == null, 'waits for you');
  pedal(250); ticks(1); assert.equal(Math.ceil(s.standLeft), 3); ticks(STAND_S * 4 - 2); assert.ok(!s.running && s.speedMps === 0 && s.distanceM === 0 && !s.rideS);
  pedal(0); ticks(1); assert.ok(s.running && s.clockRuns, 'GO'); ticks(20); assert.equal(s.rideS, 5, 'also with no stroke since');
  pedal(200); ticks(40); s.pause(); const m = s.distanceM; ticks(40); assert.equal(s.rideS, 25); assert.equal(s.distanceM, m); s.holdResume = true; ticks(4); assert.equal(s.rideS, 26, 'nor does the summary stop it');
});
test('called off when you leave for the menu; other rides start as ever', () => {
  const { s, pedal, ticks } = at(); pedal(200); ticks(2); s.autoStart = false; ticks(1); assert.equal(s.standLeft, null); ticks(20); assert.ok(!s.running && !s.clockRuns);
  const b = at(); b.s.trackEvent = null; b.pedal(200); b.ticks(1); assert.ok(b.s.running && !b.s.standing);
});
