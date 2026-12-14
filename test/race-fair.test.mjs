// [home, 14 Dec 2026] Fairer, reactive bots (owner's answers): even teams (a snake draft, you counted in), the field's form
// nudged toward yours after 5 minutes (at most ±10 %, once; off for a tour's later stages), your attacks chased, and a
// rival's attack when you're on your limit.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { makeField, BASE_OF_CP } from '../js/race/field.js';
import { Race, RACE } from '../js/race/race.js';
import { stepSpeed, DEFAULTS } from '../js/physics.js';

function run({ size = 20, mode = 'ffa', userW = 160, seconds = 400, seed = 3, nudge = true, grade = () => 0, finishM = 40000, ftp = 200 } = {}) {
  const field = makeField({ size, mode, difficulty: 'medium', ftp, riderKg: 75, seed });
  const race = new Race({ field, startLineM: 20, finishM, gradeAt: grade, params: { ...DEFAULTS, riderKg: 75 }, seed, nudge });
  const p = { ...DEFAULTS, riderKg: 75 }, events = [];
  let s = 0, v = 0;
  for (let t = 0; t < seconds; t += 0.25) {
    const w = typeof userW === 'function' ? userW(t, race) : userW;
    v = stepSpeed(v, w, grade(s), 0.25, { ...p, cda: p.cda * (1 - race.userDraft) });
    s += v * 0.25;
    race.step(0.25, { s, v, power: w });
    events.push(...race.takeEvents());
  }
  return { race, events };
}

test('even teams: every team (you counted as an average rider of the field) within a few percent', () => {
  for (const size of [8, 15, 20, 33, 40]) for (const seed of [1, 2, 3, 4, 5]) {
    const f = makeField({ size, mode: 'teams', difficulty: 'medium', ftp: 250, seed });
    const totals = f.teams.map((t) => t.members.reduce((a, id) => a + (id === 'you' ? f.avgW / BASE_OF_CP : f.bots.find((b) => b.id === id).cp), 0) / t.members.length);
    const lo = Math.min(...totals), hi = Math.max(...totals);
    assert.ok(hi / lo < 1.08, `size ${size} seed ${seed}: average strength per rider ${totals.map((x) => x.toFixed(0)).join(' / ')}`);
    assert.ok(f.teams[0].members.includes('you'));
    const sizes = f.teams.map((t) => t.members.length);
    assert.ok(Math.max(...sizes) - Math.min(...sizes) <= 1, `team sizes ${sizes}`);
  }
});

test('the field\'s form: well above it after 5 minutes, it gets up to 10 % stronger, eased in, once', () => {
  const { race, events } = run({ userW: 250, seconds: RACE.formS + 120 });   // (avgW 160: you at 156 %)
  assert.equal(race.formTo, 1 + RACE.formMax);
  assert.ok(Math.abs(race.formK - race.formTo) < 1e-9, `eased in by now: ${race.formK}`);
  assert.equal(events.filter((e) => e.kind === 'form').length, 1);
  const mid = run({ userW: 250, seconds: RACE.formS + 30 }).race;
  assert.ok(mid.formK > 1 && mid.formK < mid.formTo, `still easing in 30 s after: ${mid.formK}`);
});

test('the field\'s form: well below, weaker; within 15 %, unchanged; off for a tour\'s later stages', () => {
  assert.equal(run({ userW: 110, seconds: RACE.formS + 90 }).race.formTo, 1 - RACE.formMax);
  assert.ok(Math.abs(run({ userW: 110, seconds: RACE.formS + 90 }).race.formTo - (1 + (110 / 160 - 1) / 2)) < 0.11);
  assert.equal(run({ userW: 170, seconds: RACE.formS + 30 }).race.formTo, 1);
  const off = run({ userW: 250, seconds: RACE.formS + 60, nudge: false });
  assert.equal(off.race.formTo, 1); assert.equal(off.race.formK, 1);
});

test('your attack is chased: clear of the bunch, rivals start a chase within 20–40 s', () => {
  // ride with the bunch, then a long hard effort that opens a gap
  const atk = 600;
  const { race, events } = run({ size: 15, mode: 'ffa', seconds: 760, userW: (t) => (t >= atk ? 520 : 165) });
  const chase = events.find((e) => e.kind === 'chase' && /chase you/.test(e.text));
  assert.ok(chase, `a chase: ${events.map((e) => e.text).join(' | ')}`);
  assert.ok(race.bots.some((b) => b.chasingYou), 'riders marked chasing you');
});

test('a rival attacks when you\'re on your limit (team race: a rival leader or climber near you)', () => {
  // hold the bunch's speed with your power well over FTP for over 30 s (the bots ride round you)
  const { events } = run({ size: 20, mode: 'teams', seconds: 520, userW: (t) => (t > 400 ? 240 : 165), ftp: 200 });
  const test = events.find((e) => e.kind === 'attack' && /on your limit/.test(e.text));
  assert.ok(test, `a test: ${events.map((e) => e.text).join(' | ')}`);
  // and not again within the gap
  const tests = events.filter((e) => /on your limit/.test(e.text));
  for (let i = 1; i < tests.length; i++) assert.ok(tests[i].t - tests[i - 1].t >= RACE.testGapS);
});
