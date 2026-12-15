// [1.3.2] Your team (its code, your team in the field: its name, code and teammates' kit) and the ghost's arithmetic
// (a best ride's track read both ways and thinned; a segment's PB read from its splits).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { makeField, codeOf, cleanCode, TEAM_KITS } from '../js/race/field.js';
import { thin, metresAt, timeAtMetres, fracAt } from '../js/ghost.js';
import { timeAt } from '../js/segments.js';
import { resolveKit } from '../js/kit/catalog.js';

test('a team\'s code: three letters of its name (a word with three), upper case; typed: letters only', () => {
  assert.equal(codeOf('Atelier Brumes'), 'ATE');
  assert.equal(codeOf('Le Équipe Côtière'), 'EQU');
  assert.equal(codeOf('X'), 'XXX');
  assert.equal(cleanCode('a1b!c d'), 'ABC');
  assert.equal(cleanCode('é'), 'E');
  assert.ok(TEAM_KITS.every((t) => /^[A-Z]{3}$/.test(t.code)), 'every team its code');
});

test('your team in the field: team 0 takes its name and code, your teammates its kit; the others as before; a free-for-all: no teams', () => {
  const kit = resolveKit({ jersey: 'jersey-schoeller' });
  const f = makeField({ size: 18, mode: 'teams', seed: 4, userTeam: { name: 'Atelier Brumes', code: 'ATB', kit } });
  assert.equal(f.teams[0].name, 'Atelier Brumes'); assert.equal(f.teams[0].code, 'ATB'); assert.ok(f.teams[0].mine);
  const mates = f.bots.filter((b) => b.team === 0);
  assert.ok(mates.length >= 2 && mates.every((b) => b.kit?.jersey?.logo === 'schoeller' && b.css === kit.jersey.a));
  assert.ok(f.bots.filter((b) => b.team !== 0).every((b) => !b.kit && b.css));
  assert.equal(f.teams[1].name, TEAM_KITS[1].name);
  const plain = makeField({ size: 18, mode: 'teams', seed: 4 });
  assert.deepEqual(plain.bots.map((b) => [b.id, b.team, Math.round(b.baseW)]), f.bots.map((b) => [b.id, b.team, Math.round(b.baseW)]), 'the same field, only dressed');
  const ffa = makeField({ size: 10, mode: 'ffa', seed: 4, userTeam: { name: 'Atelier Brumes', code: 'ATB', kit } });
  assert.equal(ffa.teams.length, 0);
});

test('the ghost: a track read at a time and at a distance (the same curve both ways), thinned with its ends; a PB read from its splits', () => {
  const tr = [[0, 0], [10, 50], [20, 120], [30, 150]];
  assert.equal(metresAt(tr, 5), 25); assert.equal(metresAt(tr, 25), 135); assert.equal(metresAt(tr, 99), 150); assert.equal(metresAt(tr, -1), 0);
  assert.equal(timeAtMetres(tr, 25), 5); assert.equal(timeAtMetres(tr, 135), 25); assert.equal(timeAtMetres(tr, 999), 30);
  for (const t of [3, 11, 18.5, 29]) assert.ok(Math.abs(timeAtMetres(tr, metresAt(tr, t)) - t) < 1e-9);
  const long = Array.from({ length: 5000 }, (_, i) => [i, i * 7]);
  const th = thin(long, 900);
  assert.equal(th.length, 900); assert.deepEqual(th[0], long[0]); assert.deepEqual(th.at(-1), long.at(-1));
  const pb = { elapsedS: 120, splits: [20, 45, 80] };   // (four quarters: fast, then slower)
  for (const f of [0.1, 0.25, 0.6, 0.9]) assert.ok(Math.abs(fracAt(pb, timeAt(pb, f)) - f) < 1e-4, `frac ${f}`);
  assert.equal(fracAt(pb, 500), 1); assert.equal(fracAt(null, 5), 0);
});
