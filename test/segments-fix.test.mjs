// [segments fix, 11 Dec 2026] The audit's fixes in js/segments.js: a stop counts on the clock (the ride's elapsed time),
// the "GO" state between the start line and the confirmation, the start's exact metre on a route's line, and the
// segment a junction's way on leads onto.
import test from 'node:test';
import assert from 'node:assert/strict';
import { SegmentTracker, localFrame, segmentsOnLine, segmentOnTraversal } from '../js/segments.js';

const LAT0 = 44.3, LON0 = -3.5, F = localFrame(LAT0, LON0);
const ll = (x, y) => [LAT0 + y / F.xy(LAT0 + 1, LON0).y, LON0 + x / F.xy(LAT0, LON0 + 1).x];
const line = (x0, x1, step = 10) => { const p = []; for (let x = x0; x <= x1; x += step) p.push(ll(x, 0)); return p; };
const def = { id: 's', name: 'S', kind: 'climb', map: 't', start: ll(0, 0), end: ll(500, 0), lengthM: 500, path: line(0, 500) };

/** Ride east along y = 0 from x0 to x1 at v m/s; a stop of stopS seconds at stopX (the elapsed clock keeps going). */
function ride(tr, x0, x1, { v = 8, stopX = null, stopS = 0 } = {}) {
  const ev = []; let t = 0, d = 0, stopped = false, sawGo = false;
  for (let x = x0; x <= x1; x += v * 0.25) {
    if (stopX != null && !stopped && x >= stopX) { stopped = true; for (let k = 0; k < stopS * 4; k++) { t += 0.25; ev.push(...tr.update({ lat: ll(x, 0)[0], lon: ll(x, 0)[1], distM: d, timeS: t })); } }
    ev.push(...tr.update({ lat: ll(x, 0)[0], lon: ll(x, 0)[1], distM: d, timeS: t }));
    if (tr.starting.length) sawGo = true;
    d += v * 0.25; t += 0.25;
  }
  return { ev, sawGo };
}

test('a stop on a segment counts on its clock (elapsed time, not moving time)', () => {
  const plain = ride(new SegmentTracker([def]), -100, 600).ev.find((e) => e.type === 'finish');
  const stop = ride(new SegmentTracker([def]), -100, 600, { stopX: 250, stopS: 30 }).ev.find((e) => e.type === 'finish');
  assert.ok(plain && stop);
  assert.ok(Math.abs(stop.elapsedS - plain.elapsedS - 30) < 0.6, `${stop.elapsedS} vs ${plain.elapsedS} + 30`);
});

test('between the start line and the confirmation the tracker reports the start as starting (GO)', () => {
  const tr = new SegmentTracker([def]);
  const { ev, sawGo } = ride(tr, -100, 20);
  assert.ok(sawGo, 'starting seen');
  assert.equal(ev.filter((e) => e.type === 'start').length, 0);
  assert.equal(tr.starting[0].seg.id, 's');
  assert.ok(tr.starting[0].elapsedS > 2 && tr.starting[0].elapsedS < 3.5, `${tr.starting[0].elapsedS}`);
  ride(tr, 21, 60);
  assert.equal(tr.starting.length, 0);
  assert.equal(tr.active.length, 1);
});

test("a route's start metre is the start line's, not the first point near it", () => {
  const pts = []; for (let x = -300, m = 0; x <= 700; x += 20, m += 20) pts.push({ lat: ll(x, 0)[0], lon: ll(x, 0)[1], m });
  const [hit] = segmentsOnLine([def], pts);
  assert.ok(hit);
  assert.ok(Math.abs(hit.fromM - 300) < 1.5, `${hit.fromM}`);
});

test('the segment a junction arm leads onto, either way along its edge', () => {
  const defs = [{ id: 'a', edges: [{ edge: 'e7', dir: '+', fromM: 120, toM: 900 }] }, { id: 'b', edges: [{ edge: 'e9', dir: '-', fromM: 800, toM: 100 }] }];
  assert.deepEqual(segmentOnTraversal(defs, { e: { id: 'e7', len: 1000 }, dir: 1 }), { def: defs[0], inM: 120 });
  assert.equal(segmentOnTraversal(defs, { e: { id: 'e7', len: 1000 }, dir: -1 }), null);
  assert.equal(segmentOnTraversal(defs, { e: { id: 'e9', len: 1000 }, dir: -1 }).inM, 200);
  assert.equal(segmentOnTraversal(defs, { e: { id: 'e3', len: 1000 }, dir: 1 }), null);
});
