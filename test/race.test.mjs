// [features, 12 Dec 2026] Races against bot riders (js/race/): drafting (the CdA cut against the gap and the line), the
// field's power from your FTP × the difficulty, the lanes (no one rides through anyone, the user included; out to pass and
// back in), placings at the finish, and the draft reaching the trainer (js/session.js riderParams: SIM and ERG lighter,
// a workout's ERG target untouched).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DRAFT, draftCut, draftFor } from '../js/race/draft.js';
import { makeField, DIFFICULTY, FIELD_SPREAD, teamCount, clampSize } from '../js/race/field.js';
import { BIKE_M, WIDTH_M, overlaps, overlapping, corridorClear, passingLane, laneX, resolve } from '../js/race/lanes.js';
import { Race } from '../js/race/race.js';
import { stepSpeed, DEFAULTS, simGradeForGear, ergTargetForBike, GEAR_RATIOS } from '../js/physics.js';
import { Session } from '../js/session.js';

// ---------- drafting ----------
test('drafting: ~32 % right on the wheel, easing off with the gap to nothing at 3 m', () => {
  assert.equal(draftCut(0.3), DRAFT.maxCut);
  assert.equal(draftCut(0.5), DRAFT.maxCut);
  assert.ok(draftCut(0.5) >= 0.25 && draftCut(0.5) <= 0.35);
  let last = Infinity;
  for (let g = 0.5; g <= 3.01; g += 0.25) { const c = draftCut(g); assert.ok(c <= last + 1e-12, `falls with the gap (${g} m)`); last = c; }
  assert.ok(draftCut(1.75) > 0.1 && draftCut(1.75) < 0.22, `half-way: ${draftCut(1.75)}`);
  assert.equal(draftCut(3), 0);
  assert.equal(draftCut(10), 0);
});

test('drafting: in line gets it all, beside gets none; a bunch shelters more (capped)', () => {
  assert.equal(draftCut(0.5, 0.2), DRAFT.maxCut);
  assert.ok(draftCut(0.5, 0.7) < DRAFT.maxCut && draftCut(0.5, 0.7) > 0);
  assert.equal(draftCut(0.5, 1.2), 0);
  const me = { s: 0, x: 0 };
  const one = draftFor(me, [me, { s: DRAFT.bikeM + 0.5, x: 0 }]);
  assert.ok(Math.abs(one - DRAFT.maxCut) < 1e-9);
  const bunch = [me, { s: DRAFT.bikeM + 0.5, x: 0 }, { s: 4, x: -0.7 }, { s: 5, x: 0.7 }, { s: 6.5, x: 0 }, { s: 8, x: -0.7 }, { s: 9, x: 0.7 }];
  const b = draftFor(me, bunch);
  assert.ok(b > one && b <= DRAFT.maxTotal, `a bunch: ${b}`);
  assert.equal(draftFor(me, [me, { s: -1, x: 0 }]), 0, 'a rider behind gives nothing');
});

test('drafting: the same power goes faster on a wheel', () => {
  let v1 = 0, v2 = 0;
  for (let i = 0; i < 400; i++) { v1 = stepSpeed(v1, 200, 0, 0.25, DEFAULTS); v2 = stepSpeed(v2, 200, 0, 0.25, { ...DEFAULTS, cda: DEFAULTS.cda * (1 - draftCut(0.5)) }); }
  assert.ok(v2 > v1 * 1.08, `${v1.toFixed(2)} → ${v2.toFixed(2)} m/s`);
});

// ---------- the field ----------
test('the field: its average power is your FTP × the difficulty, spread ±16 % around it', () => {
  for (const [difficulty, { mult }] of Object.entries(DIFFICULTY)) for (const size of [5, 12, 40]) {
    const f = makeField({ size, difficulty, ftp: 250, seed: 9 });
    assert.equal(f.bots.length, size - 1, 'you are one of the field');
    const mean = f.bots.reduce((t, b) => t + b.baseW, 0) / f.bots.length;
    assert.ok(Math.abs(mean - 250 * mult) < 1e-6, `${difficulty} ${size}: mean ${mean}`);
    const lo = Math.min(...f.bots.map((b) => b.baseW)), hi = Math.max(...f.bots.map((b) => b.baseW));
    assert.ok(lo >= 250 * mult * (1 - FIELD_SPREAD) - 1e-6 && hi <= 250 * mult * (1 + FIELD_SPREAD) + 1e-6);
    if (size >= 12) assert.ok(hi - lo > 250 * mult * FIELD_SPREAD, 'actually spread');
    for (const b of f.bots) { assert.ok(b.cp > b.baseW && b.wPrime > 0 && b.stamina >= 0.6 && b.stamina <= 1); assert.ok(b.climber >= 0 && b.climber <= 1 && b.sprinter >= 0 && b.sprinter <= 1); }
  }
  assert.ok(DIFFICULTY.easy.mult < DIFFICULTY.medium.mult && DIFFICULTY.medium.mult < DIFFICULTY.hard.mult);
  assert.deepEqual(makeField({ seed: 4 }).bots.map((b) => b.name), makeField({ seed: 4 }).bots.map((b) => b.name), 'seeded');
  assert.equal(clampSize(2), 5); assert.equal(clampSize(99), 40);
});

test('the field: teams — 3 to 5 in colours, each with a leader (yours: you), a sprinter and domestiques', () => {
  for (const size of [5, 20, 40]) {
    const f = makeField({ size, mode: 'teams', seed: 2 });
    assert.equal(f.teams.length, teamCount(size));
    assert.ok(f.teams.length >= 3 && f.teams.length <= 5);
    assert.equal(f.teams[0].leader, 'you');
    for (const b of f.bots) { assert.ok(b.team != null); assert.equal(b.hue, f.teams[b.team].hue); }
    for (const t of f.teams.slice(1)) if (t.members.length) assert.equal(f.bots.filter((b) => b.team === t.id && b.role === 'leader').length, 1);
    if (size === 40) assert.ok(f.bots.some((b) => b.role === 'domestique') && f.bots.some((b) => b.role === 'sprinter'));
  }
});

// ---------- the lanes ----------
test('lanes: overlap is both along and across; a corridor is clear or not; out to the clear side to pass', () => {
  assert.ok(overlaps({ s: 0, x: 0 }, { s: 1, x: 0.3 }));
  assert.ok(!overlaps({ s: 0, x: 0 }, { s: BIKE_M, x: 0 }));
  assert.ok(!overlaps({ s: 0, x: 0 }, { s: 0.5, x: WIDTH_M }));
  const me = { id: 'b1', s: 0, x: 0, lane: 0 };
  const ahead = { id: 'b2', s: 2.5, x: 0 }, left = { id: 'b3', s: 0.5, x: laneX(-1) };
  assert.ok(!corridorClear(me, [me, ahead, left], -1));
  assert.ok(corridorClear(me, [me, ahead, left], 1));
  assert.equal(passingLane(me, [me, ahead, left], -1), 1, 'the left shut: out to the right');
  assert.equal(passingLane(me, [me, ahead], -1), -1, 'left first');
  const pushed = [{ id: 'you', s: 0, x: 0 }, { id: 'b1', s: 1, x: 0 }, { id: 'b2', s: 2.5, x: 0.1 }];
  resolve(pushed, pushed[0]);
  assert.deepEqual(overlapping(pushed), []);
  assert.equal(pushed[0].s, 0, 'the user is never moved');
});

function runRace({ size = 40, mode = 'ffa', difficulty = 'medium', userW = 200, seconds = 1200, seed = 3, grade = () => 0, finishM = 30000, check = null } = {}) {
  const field = makeField({ size, mode, difficulty, ftp: 200, riderKg: 75, seed });
  const race = new Race({ field, startLineM: 40, finishM, gradeAt: grade, params: { ...DEFAULTS, riderKg: 75 }, seed });
  let s = 0, v = 0;
  const p = { ...DEFAULTS, riderKg: 75 };
  for (let t = 0; t < seconds; t += 0.25) {
    const w = typeof userW === 'function' ? userW(t) : userW;
    v = stepSpeed(v, w, grade(s), 0.25, { ...p, cda: p.cda * (1 - race.userDraft) });
    s += v * 0.25;
    race.step(0.25, { s, v, power: w });
    check?.(race, t);
    if (race.done) break;
  }
  return race;
}

test('lanes: in a 40-rider race nobody ever rides through anybody — the user included, surging and stopping', () => {
  // a rolling course with a climb, the user surging, easing and stopping
  const grade = (m) => (m % 4000 > 2500 && m % 4000 < 3300 ? 6 : m % 4000 >= 3300 ? -3 : 0.5 * Math.sin(m / 300));
  const userW = (t) => (t % 240 < 30 ? 450 : t % 240 > 200 && t % 240 < 215 ? 0 : 190);
  let worst = 0, lateral = 0;
  for (const mode of ['ffa', 'teams']) {
    const prev = new Map();
    runRace({ mode, grade, userW, seconds: 900, seed: mode === 'ffa' ? 5 : 6, check: (race) => {
      const o = overlapping(race.riders);
      worst = Math.max(worst, o.length);
      for (const b of race.bots) { const q = prev.get(b.id); if (q != null && Math.abs(b.x - q) > 0.001) lateral++; prev.set(b.id, b.x); }
    } });
  }
  assert.equal(worst, 0, 'no overlaps');
  assert.ok(lateral > 100, `riders move across to pass (${lateral} lateral steps)`);
});

test('a rider who pulls out to pass comes back into the line it left', () => {
  // a strong rider behind a slow one: out, past, back in
  const field = makeField({ size: 5, seed: 1, ftp: 200 });
  const race = new Race({ field, startLineM: 0, finishM: 50000, params: DEFAULTS });
  race.phase = 'race'; race.t0 = 0;
  const [fast, slow, ...rest] = race.bots;
  rest.forEach((b, i) => { b.s = -500 - 10 * i; b.x = laneX(-4); b.lane = b.home = -4; });
  Object.assign(slow, { s: 105, x: laneX(1), lane: 1, home: 1, v: 6, baseW: 80, cp: 90 });
  Object.assign(fast, { s: 100, x: laneX(1), lane: 1, home: 1, v: 9, baseW: 300, cp: 330 });
  let out = false, back = false;
  for (let t = 0; t < 120 && !back; t += 0.25) {
    race.step(0.25, { s: 95, v: 0, power: 0 });   // (the user standing behind them)
    if (Math.abs(fast.x - laneX(1)) > 0.3) out = true;
    if (out && fast.s > slow.s + BIKE_M && Math.abs(fast.x - laneX(1)) < 1e-6) back = true;
    assert.deepEqual(overlapping(race.riders), []);
  }
  assert.ok(out, 'pulled out'); assert.ok(back, 'back in, ahead of it');
});

test('placings: the race runs to the finish; everyone placed once, by time; the user\'s place; a strong user wins, a weak one doesn\'t', () => {
  const strong = runRace({ size: 20, userW: 320, finishM: 8000, seconds: 3000 });
  assert.ok(strong.done, 'everyone finished');
  const r = strong.result();
  assert.equal(r.field, 20);
  assert.deepEqual(r.rows.map((x) => x.place), Array.from({ length: 20 }, (_, i) => i + 1));
  for (let i = 1; i < r.rows.length; i++) assert.ok(r.rows[i].time >= r.rows[i - 1].time);
  assert.ok(r.rows.every((x) => !x.projected));
  assert.ok(r.place <= 3, `a 320 W rider in a 160 W field: ${r.place} (a wheel-sucker may still out-sprint you)`);
  const weak = runRace({ size: 20, userW: 110, finishM: 8000, seconds: 3000 }).result();
  assert.ok(weak.place > 10, `a 110 W rider: ${weak.place}`);
  // the user stopping short: a DNF, the others' times projected
  const dnf = runRace({ size: 10, userW: (t) => (t < 60 ? 200 : 0), finishM: 8000, seconds: 300 }).result();
  assert.equal(dnf.place, null);
  assert.ok(dnf.rows.some((x) => x.projected));
});

test('a race: the rolling start holds the grid round the user until the start line, then the clock starts', () => {
  const field = makeField({ size: 15, seed: 8 });
  const race = new Race({ field, startLineM: 50, finishM: 5000, params: DEFAULTS });
  for (let t = 0; t < 4; t += 0.25) race.step(0.25, { s: 0, v: 0, power: 0 });
  assert.equal(race.phase, 'neutral');
  assert.ok(race.bots.every((b) => Math.abs(b.s - b.gridDs) < 0.5), 'nobody leaves while you stand');
  let s = 0;
  for (let t = 0; t < 20 && race.phase === 'neutral'; t += 0.25) { s += 4 * 0.25; race.step(0.25, { s, v: 4, power: 150 }); }
  assert.equal(race.phase, 'race');
  assert.ok(Math.abs(race.raceT) < 0.3);
  assert.ok(race.bots.every((b) => Math.abs(b.s - s) < 20), 'together at the line');
});

test('teams: domestiques pace their leader, someone goes clear early, and the sprint comes at the end', () => {
  const kinds = new Set();
  const race = runRace({ size: 30, mode: 'teams', userW: 175, finishM: 15000, seconds: 3000, grade: (m) => 0.3 * Math.sin(m / 700), seed: 4,
    check: (r) => { for (const b of r.bots) kinds.add(b.state); } });
  assert.ok(kinds.has('pull'), 'pulling'); assert.ok(kinds.has('break'), 'a break'); assert.ok(kinds.has('sprint'), 'a sprint');
  assert.ok(race.result().teams.length >= 3);
});

// ---------- the trainer ----------
function session(shiftMode) {
  const trainer = Object.assign(new EventTarget(), { connected: true, demo: false, busy: false, reconnecting: false, lastDataAt: 0, data: { powerW: 200, cadenceRpm: 90, speedKph: 30 },
    sent: [], setGrade(g) { this.sent.push(['sim', g]); }, setErgWatts(w) { this.sent.push(['erg', w]); } });
  const ride = Object.assign(new EventTarget(), { vibrate() {} });
  const s = new Session({ trainer, ride, hr: null, log: () => {}, settings: { riderKg: 75, bikeKg: 9, shiftMode, difficulty: 100, hillFeel: 50, realRatio: 2.4, startGear: 14, ftp: 200, haptics: false } });
  s.stopClock();
  return { s, trainer };
}
test('the user\'s draft lightens the trainer: SIM a lower grade, ERG a lower gear target; a workout\'s ERG target is untouched', () => {
  const p = { ...DEFAULTS, riderKg: 75 };
  // the physics the session sends from
  const sim0 = simGradeForGear(90, GEAR_RATIOS[13], 2.4, 1, p), sim1 = simGradeForGear(90, GEAR_RATIOS[13], 2.4, 1, { ...p, cda: p.cda * 0.7 });
  assert.ok(sim1 < sim0, `SIM ${sim0} → ${sim1} %`);
  const erg0 = ergTargetForBike(90, GEAR_RATIOS[13], 1, 10, p), erg1 = ergTargetForBike(90, GEAR_RATIOS[13], 1, 10, { ...p, cda: p.cda * 0.7 });
  assert.ok(erg1 < erg0 * 0.85, `ERG ${erg0} → ${erg1} W`);
  // the session: riderParams carries the cut, physicsParams (the pacer, the plan) doesn't
  const { s } = session('sim');
  assert.equal(s.riderParams().cda, s.physicsParams().cda);
  s.draft = 0.3;
  assert.ok(Math.abs(s.riderParams().cda - DEFAULTS.cda * 0.7) < 1e-9);
  assert.equal(s.physicsParams().cda, DEFAULTS.cda);
  // the trainer gets less in both modes
  for (const mode of ['sim', 'erg']) {
    const a = session(mode), b = session(mode);
    for (const x of [a, b]) { x.s.speedMps = 10; x.s.cadence = 90; x.s._fresh = true; x.s.shapedGrade = 1; x.s.pedalGrade = 1; }
    b.s.draft = 0.3;
    a.s._control(10000, a.s.riderParams(), 1, null, 0.25);
    b.s._control(10000, b.s.riderParams(), 1, null, 0.25);
    assert.ok(b.s.target.value < a.s.target.value, `${mode}: ${a.s.target.value} → ${b.s.target.value}`);
  }
  // a workout's ERG step: the same watts drafting or not
  const w = session('erg');
  w.s.mode = 'workout'; w.s.workout = { segments: [{ start: 0, duration: 600, kind: 'erg', from: 0.8, to: 0.8, unit: 'ftp', label: 'Z2' }] }; w.s.segIndex = 0; w.s._fresh = true;
  w.s._control(10000, w.s.riderParams(), 1, null, 0.25);
  const t0 = w.s.target.value;
  w.s.draft = 0.35; w.s._lastSent = null;
  w.s._control(20000, w.s.riderParams(), 1, null, 0.25);
  assert.equal(w.s.target.value, t0);
  assert.equal(w.s.target.source, 'workout');
});
