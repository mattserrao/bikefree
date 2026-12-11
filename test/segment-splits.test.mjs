// Split times along a segment effort (js/segments.js, 11 Dec 2026, owner: "split times"): the tracker records the times
// at k / n of the way (every ~100 m, 10–50 of them), the live gap to a best follows the best's own splits, and an older
// effort without splits still works (its time prorated over the distance).
import test from 'node:test';
import assert from 'node:assert/strict';
import { SegmentTracker, localFrame, liveGap, timeAt, splitCount } from '../js/segments.js';
import { normEffort } from '../js/data/contract.js';
import { toEffortRow, fromEffortRow } from '../js/data/supabase-adapter.js';

const LAT0 = 44.3, LON0 = -3.5;
const F = localFrame(LAT0, LON0);
const ll = (x, y) => [LAT0 + y / (F.xy(LAT0 + 1, LON0).y), LON0 + x / (F.xy(LAT0, LON0 + 1).x)];
const line = (L) => { const path = []; for (let x = 0; x <= L; x += 10) path.push(ll(x, 0)); return { id: 'a', name: 'a', kind: 'climb', map: 't', start: path[0], end: path[path.length - 1], lengthM: L, path }; };

/** Ride x from x0 to x1 in 0.25 s ticks at speed(x) m/s. */
function ride(tr, x0, x1, speed) {
  const ev = [];
  let x = x0, t = 0, d = 0;
  while (x < x1) {
    const [la, lo] = ll(x, 2);
    ev.push(...tr.update({ lat: la, lon: lo, distM: d, timeS: t, power: 200 }));
    const v = speed(x); x += v * 0.25; d += v * 0.25; t += 0.25;
  }
  return ev;
}

test('splitCount: every ~100 m, 10 to 50 of them', () => {
  assert.equal(splitCount(400), 10);
  assert.equal(splitCount(2000), 20);
  assert.equal(splitCount(9000), 50);
});

test('the tracker records the splits: a fast first half, a slow second one', () => {
  const tr = new SegmentTracker([line(1000)], { frame: F });
  // 10 m/s to halfway, 5 m/s after: 50 s + 100 s
  const fin = ride(tr, -100, 1100, (x) => (x < 500 ? 10 : 5)).find((e) => e.type === 'finish');
  assert.ok(fin, 'finished');
  assert.ok(Math.abs(fin.elapsedS - 150) < 1, `150 s, got ${fin.elapsedS}`);
  assert.equal(fin.splits.length, splitCount(1000) - 1);   // (9: at 100, 200 … 900 m)
  assert.ok(Math.abs(fin.splits[4] - 50) < 1, `halfway at 50 s, got ${fin.splits[4]}`);   // 500 m
  assert.ok(Math.abs(fin.splits[0] - 10) < 1, `100 m at 10 s, got ${fin.splits[0]}`);
  assert.ok(Math.abs(fin.splits[8] - 130) < 1, `900 m at 130 s, got ${fin.splits[8]}`);
  assert.ok(fin.splits.every((s, i) => i === 0 || s > fin.splits[i - 1]), 'increasing');
});

test('the live gap: from the best\'s splits; an effort without splits: prorated (as before)', () => {
  const best = { elapsedS: 150, splits: [10, 20, 30, 40, 50, 70, 90, 110, 130] };
  // halfway at 60 s: 10 s behind the best's own 50 s there (prorated would say 75 s: 15 s ahead)
  assert.equal(liveGap(best, 0.5, 60), 10);
  assert.equal(liveGap({ elapsedS: 150 }, 0.5, 60), -15);
  assert.equal(timeAt(best, 0.25), 25);   // (between the 200 m and 300 m splits)
  assert.equal(timeAt(best, 1), 150);
  assert.equal(timeAt(best, 0), 0);
  assert.equal(liveGap(best, 0, 5), null);
  assert.equal(liveGap(null, 0.5, 60), null);
  // a broken splits list (not numbers) is ignored: prorated
  assert.equal(timeAt({ elapsedS: 100, splits: [1, 'x'] }, 0.5), 50);
});

test('splits are kept by the contract and round-trip through Supabase\'s row', () => {
  const e = normEffort({ userId: 'u', segmentId: 's', elapsedS: 100, splits: [10, 20] });
  assert.deepEqual(e.splits, [10, 20]);
  assert.equal(normEffort({ userId: 'u', segmentId: 's', elapsedS: 100 }).splits, null);
  const row = toEffortRow({ ...e, id: 'e1' });
  assert.deepEqual(row.splits, [10, 20]);
  assert.deepEqual(fromEffortRow({ ...row, splits: ['10', '20'] }).splits, [10, 20]);
  assert.equal(fromEffortRow({ ...row, splits: null }).splits, null);
});
