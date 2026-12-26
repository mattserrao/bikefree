// What the Erie Canal treatment added to the toolbox: a canal boat drawn by mules. [eriecanal treatment, 25 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { boatAt, teamAt } from '../js/world/toolbox/life/tow-boat.js';

const c = { fromM: 100, toM: 900, leadM: 16, bowM: 12, team: { count: 2, aheadM: 15, gapM: 3.6 } };
test('the boat keeps ahead of the rider between its two metres, and never goes back', () => {
  assert.equal(boatAt(c, 0), 100); assert.equal(boatAt(c, 400), 416); assert.equal(boatAt(c, 2000), 900); let was = 0; for (let s = 0; s < 1200; s += 7) { const m = boatAt(c, s); assert.ok(m >= was); was = m; }
});
test('the mules walk one behind the other, ahead of the bow', () => { const T = teamAt(c, 400); assert.equal(T.length, 2); assert.ok(T[0] > 412 && Math.abs(T[1] - T[0] - 3.6) < 1e-9); });
test('only the Erie Canal has one', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && f !== 'eriecanal.json')) assert.doesNotMatch(readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8'), /"towBoat"/, f); });
test('the canal over the aqueduct raises no bank under it; the boat has a driver and harnessed mules', () => {
  const S = JSON.parse(readFileSync(new URL('../routes/scenes/eriecanal.json', import.meta.url))), over = S.streams.filter((s) => s.raise === false); assert.equal(over.length, 1); assert.ok(/aqueduct/.test(over[0].name)); assert.equal(S.towBoat[0].team.kind, 'towMule'); assert.equal(S.towBoat[0].team.driver, 'ec_driver');
});
