// What the Skaneateles Lake treatment added to the toolbox: boats that keep a rider company, fires round a shore, pavements and fireworks without city blocks. [skaneateles treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { laneAt, onCourse } from '../js/world/toolbox/life/lake-fleet.js';

test('the mail boat keeps off the shore, whatever the bays do', () => {
  const S = JSON.parse(readFileSync(new URL('../routes/scenes/skaneateles.json', import.meta.url))), c = S.lakeFleet.pace[0];
  for (let s = c.fromM; s <= c.toM; s += 25) { const i = (s - c.shoreFromM) / c.shoreStepM, k = Math.floor(i), shore = c.shore[k] + (c.shore[k + 1] - c.shore[k]) * (i - k); assert.ok(laneAt(c, s) > shore + 20, `${s}: ${laneAt(c, s)} m, shore ${shore}`); assert.ok(Math.abs(laneAt(c, s + 25) - laneAt(c, s)) < 25, `${s}: no jump`); }
  assert.equal(laneAt({ lat: 70 }, 3), 70);
});
test('the sailing boats go round their course without a jump', () => {
  const c = { longM: 600, wideM: 130, mps: 3.4 }; for (let k = 0; k < 8; k++) { let a = onCourse(0, k, 8, c); for (let t = .5; t < 700; t += .5) { const b = onCourse(t, k, 8, c); assert.ok(Math.hypot(b.u - a.u, b.v - a.v) < 6, `boat ${k} at ${t}`); a = b; } }
});
test('only routes that ask have them', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && f !== 'skaneateles.json')) { const t = readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8'); if (!t.includes('bikefree-scene-1')) continue; const S = JSON.parse(t); assert.ok(!S.lakeFleet && !S.shoreFires, f); if (!S.cityBlocks) assert.ok(!S.avenue && !S.fireworks, f); }
});
