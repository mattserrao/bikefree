// Figures kit (js/world/toolbox/life/figures): baked clips up to date, triangle budgets, rig sanity.
import test from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { buildClipsModule } from '../tools/build_figures.mjs';
import { figureStats, plainPerson, cyclistGeometry, dogGeometry, CLIP, CLIP_META, posedFigure, randomLook } from '../js/world/toolbox/life/figures/people.js';
import { vehicleStats, VEHICLE_KINDS } from '../js/world/toolbox/life/figures/vehicles.js';
import { BONES } from '../js/world/toolbox/life/figures/clips.js';

test('figures/clips.js is baked from rig.js (run npm run figures)', () => {
  assert.strictEqual(readFileSync(new URL('../js/world/toolbox/life/figures/clips.js', import.meta.url), 'utf8'), buildClipsModule());
});

test('people stay inside their triangle budgets', () => {
  const s = figureStats();
  // (every piece of the wardrobe counted: nobody wears them all, and only the nearest six are drawn at the first level)
  assert.ok(s.personHi <= 3500 && s.personMid <= 1200 && s.personLo <= 320 && s.personFar <= 140, JSON.stringify(s));
  assert.ok(s.dog <= 300 && s.stroller <= 350, `dog ${s.dog}, stroller ${s.stroller}`);
});

test('vehicles stay inside their triangle budgets', () => {
  const hi = vehicleStats('hi'), lo = vehicleStats('lo');
  // ([vehicles and people plan, 21 Dec] the vehicle library's models: up to about 3,000 near (owner's choice), under 320 at the far level)
  for (const k of ['sedan', 'hatch', 'suv', 'pickup', 'van', 'taxi', 'camper']) assert.ok(hi[k] <= 3300, `${k}: ${hi[k]}`);
  for (const k of ['sedan', 'hatch', 'suv']) assert.ok(lo[k] < 320, `parked ${k}: ${lo[k]}`);
  assert.strictEqual(Object.keys(hi).length, VEHICLE_KINDS.length);
});

test('every vertex is skinned to a real bone', () => {
  for (const g of [plainPerson('hi'), plainPerson('lo'), plainPerson('far'), cyclistGeometry('hi'), dogGeometry()]) {
    const a = g.attributes.aSkin;
    for (let i = 0; i < a.count; i++) {
      assert.ok(a.getX(i) >= 0 && a.getX(i) < BONES && a.getY(i) >= 0 && a.getY(i) < BONES, 'bone index');
      assert.ok(a.getZ(i) >= 0 && a.getZ(i) <= 1, 'weight');
    }
  }
});

test('standing and walking figures keep their feet on the ground', () => {
  let s = 7; const rand = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const look = randomLook(rand, { kids: 0 }); look.h = 1; look.g = 1;
  for (const name of ['idle', 'look', 'walk', 'stroll', 'cheer', 'photo']) {
    for (const frame of [0, 6, 12, 18]) {
      const g = posedFigure(look, CLIP[name], { frame, lod: 'lo' }), p = g.attributes.position;
      let min = Infinity; for (let i = 0; i < p.count; i++) min = Math.min(min, p.getY(i));
      assert.ok(min > -.06 && min < .09, `${name} frame ${frame}: lowest point ${min.toFixed(3)} m`);
    }
  }
  assert.ok(CLIP_META[CLIP.walk].stride > 1 && CLIP_META[CLIP.jog].stride > CLIP_META[CLIP.walk].stride);
});
