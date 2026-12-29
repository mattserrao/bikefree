// [home, 14 Dec 2026] Stage races (PR B): checkpoints from a stage's profile, the overall with time bonuses, points and
// mountains, the best team, the jerseys; the same field each stage, tired; your team's plan, your role and your calls; tour
// XP and tour kit.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { courseCheckpoints, catOf, newTour, scoreStage, standings, jerseys, gcGaps, BONUS, KOM, FATIGUE_FLOOR } from '../js/race/stage-race.js';
import { TOURS } from '../js/race/tours.js';
import { makeField } from '../js/race/field.js';
import { Race } from '../js/race/race.js';
import { rideAward, XP } from '../js/xp.js';
import { kitFacts, unlockedKit } from '../js/kit/catalog.js';
import { stepSpeed, DEFAULTS } from '../js/physics.js';

test('checkpoints: a climb found, categorised, a summit finish doubled; a sprint on the flat middle', () => {
  // flat 0–6 km, a 7 % climb 6–10 km (280 m), flat 10–14 km, then a 9 % summit finish 14–20 km (540 m)
  const ele = (m) => (m < 6000 ? 100 : m < 10000 ? 100 + (m - 6000) * 0.07 : m < 14000 ? 380 : 380 + (Math.min(m, 20000) - 14000) * 0.09);
  const cps = courseCheckpoints(ele, 0, 20000);
  const climbs = cps.filter((c) => c.kind === 'climb');
  assert.equal(climbs.length, 2);
  assert.ok(Math.abs(climbs[0].m - 10000) < 200, `first summit ${climbs[0].m}`);
  assert.equal(climbs[0].double, false);
  assert.equal(climbs[1].double, true, 'a summit finish');
  assert.equal(climbs[1].cat, catOf(540, 9));
  assert.equal(catOf(1100, 7.6), 'HC'); assert.equal(catOf(200, 5), 3); assert.equal(catOf(100, 5), 4);
  const sprint = cps.find((c) => c.kind === 'sprint');
  assert.ok(sprint && sprint.m >= 7000 && sprint.m <= 15000, `sprint at ${sprint?.m}`);
  assert.deepEqual(courseCheckpoints(() => 10, 0, 3000), [], 'a short flat stage: none');
});

test('scoring: bonuses off the overall, points, mountains, the best team, the jerseys and the gaps', () => {
  const t = newTour(TOURS.find((x) => x.id === 'vuelta-al-valle'), { size: 6, mode: 'teams', difficulty: 'medium', seed: 7 });
  const rows = [
    { id: 'b1', name: 'A', team: 1, finishT: 1000 }, { id: 'you', name: 'You', team: 0, isUser: true, finishT: 999 },
    { id: 'b2', name: 'B', team: 1, finishT: 1010 }, { id: 'b3', name: 'C', team: 0, finishT: 1100 }, { id: 'b4', name: 'D', team: 1, finishT: 1200 }, { id: 'b5', name: 'E', team: 0, finishT: 1300 },
  ];
  scoreStage(t, { rows, checkpoints: [{ kind: 'sprint', order: ['you', 'b2'] }, { kind: 'sprint', order: ['you', 'b1'] }, { kind: 'climb', cat: 'HC', double: true, order: ['b2', 'b1'] }] });
  assert.equal(t.gc.b1, 1000 - BONUS.finish[1] - BONUS.sprint[1]);
  assert.equal(t.gc.you, 999 - BONUS.finish[0] - 2 * BONUS.sprint[0], 'finish and sprint bonuses');
  assert.equal(standings(t, 'gc')[0].id, 'you', 'you lead the overall');
  assert.equal(t.kom.b2, KOM.HC[0] * 2);
  assert.equal(t.points.you, 25 + 6 + 6);
  assert.equal(t.points.b1, 20 + 4);
  const J = jerseys(t);
  assert.deepEqual(J, { lider: 'you', puntos: 'you', montana: 'b2', equipo: 1 });
  assert.equal(gcGaps(t).you, 0); assert.ok(gcGaps(t).b1 > 0);
  assert.equal(t.stage, 1); assert.equal(t.done, false);
  scoreStage(t, { rows, checkpoints: [] });
  assert.equal(t.done, true);
});

test('the same field each stage: the same riders, those who went deep a little weaker', () => {
  const a = makeField({ size: 12, mode: 'teams', seed: 42, ftp: 220 }), b = makeField({ size: 12, mode: 'teams', seed: 42, ftp: 220, fatigue: { b3: 0.96 } });
  assert.deepEqual(a.bots.map((x) => x.name), b.bots.map((x) => x.name));
  assert.ok(Math.abs(b.bots.find((x) => x.id === 'b3').cp - a.bots.find((x) => x.id === 'b3').cp * 0.96) < 1e-9);
  assert.equal(b.bots.find((x) => x.id === 'b4').cp, a.bots.find((x) => x.id === 'b4').cp);
});

function ride(field, { seconds = 300, userW = 170, opts = {}, calls = {} } = {}) {
  const race = new Race({ field, startLineM: 20, finishM: 30000, params: { ...DEFAULTS, riderKg: 75 }, seed: 5, ...opts });
  const p = { ...DEFAULTS, riderKg: 75 }, ev = [];
  let s = 0, v = 0;
  for (let t = 0; t < seconds; t += 0.25) {
    v = stepSpeed(v, userW, 0, 0.25, { ...p, cda: p.cda * (1 - race.userDraft) }); s += v * 0.25;
    race.step(0.25, { s, v, power: userW });
    const c = calls[Math.round(t * 4) / 4]; if (c) ev.push({ call: c, text: race.call(c) });
    ev.push(...race.takeEvents());
  }
  return { race, ev };
}

test('your role: as a domestique your team has a bot leader, and the result names its place', () => {
  const f = makeField({ size: 15, mode: 'teams', seed: 3, ftp: 200, userRole: 'domestique' });
  assert.equal(f.userRole, 'domestique');
  assert.ok(f.bots.some((b) => b.team === 0 && b.role === 'leader'));
  assert.notEqual(f.teams[0].leader, 'you');
  const { race } = ride(f, { seconds: 60 });
  assert.equal(race.user.role, 'domestique');
  assert.equal(race._leaderOf(0).id, f.teams[0].leader);
  const res = race.result();
  assert.equal(res.role, 'domestique'); assert.ok(res.leaderPlace >= 1);
});

test('your calls: your team pulls, chases, attacks for you, sits in (team races only)', () => {
  const f = makeField({ size: 20, mode: 'teams', seed: 9, ftp: 200 });
  const { race, ev } = ride(f, { seconds: 200, calls: { 60: 'pull', 90: 'chase', 140: 'attack', 170: 'sitin' } });
  const said = ev.filter((e) => e.call).map((e) => e.text);
  assert.ok(said.every(Boolean), `every call answered: ${JSON.stringify(said)}`);
  assert.ok(ev.some((e) => e.kind === 'call' && /sits in/.test(e.text)));
  assert.ok(race._sitIn > race.raceT, 'sitting in for a while');
  assert.equal(ride(makeField({ size: 10, seed: 1 }), { seconds: 40, calls: { 30: 'pull' } }).ev.find((e) => e.call).text, null, 'free-for-all: no team to call');
});

test('stage checkpoints in a race: every rider\'s order kept; fatigue reported for the next stage', () => {
  const f = makeField({ size: 10, mode: 'ffa', seed: 4, ftp: 200 });
  const { race } = ride(f, { seconds: 240, opts: { checkpoints: [{ m: 500, kind: 'sprint' }] } });
  assert.equal(race.checkpoints[0].order.length, 10, 'all ten over the line');
  const fat = race.fatigue();
  assert.equal(Object.keys(fat).length, 9);
  assert.ok(Object.values(fat).every((x) => x > 0.94 && x <= 1));
});

test('tour XP and kit: the stage × 1.25, the tour\'s end, a jersey kept unlocks its kit, a tour won its jersey', () => {
  const single = rideAward({ race: { place: 1, field: 20, difficulty: 'medium' } }).xp;
  const stage = rideAward({ race: { place: 1, field: 20, difficulty: 'medium', stage: 0, tourId: 'vuelta-al-valle' } }).xp;
  assert.equal(stage, Math.round(single * XP.race.stage));
  const a = rideAward({ tour: { id: 'vuelta-al-valle', name: 'Vuelta al Valle', stages: 2, gcPlace: 1, jerseys: [{ id: 'lider', name: 'Leader' }, { id: 'montana', name: 'Mountains' }], teamWin: true } });
  assert.equal(a.xp, 2 * (XP.tour.finish + XP.tour.gc[0] + 2 * XP.tour.jersey + XP.tour.team), '[1.2.1] per stage');
  const u = unlockedKit(kitFacts({ awards: [a] }));
  for (const id of ['jersey-lider', 'jersey-montana', 'jersey-tour-valle']) assert.ok(u.has(id), id);
  assert.ok(!u.has('jersey-puntos') && !u.has('jersey-tour-alpine'));
  const dom = rideAward({ race: { place: 9, field: 20, difficulty: 'medium', role: 'domestique', leaderPlace: 1 } });
  assert.ok(dom.items.some((i) => i.kind === 'domestique' && i.xp === XP.race.domestique.base + 9 * XP.race.domestique.perPlace));
});

test('the prebuilt tours: the four, then the Côte des Brumes ones ([brumes tours]); Les 21 Virages starts at Le Bourg-d\'Oisans', () => {
  assert.deepEqual(TOURS.map((t) => t.id), ['tour-kerbrume', 'tour-pic', 'tour-braise', 'tour-dunes', 'grand-tour-brumes', 'corsa-quattro-terre', 'vuelta-al-valle', 'vuelta-condores', 'vuelta-altiplano', 'vuelta-cuatro-vientos', 'kaze-tour', 'tour-of-the-gods', 'tour-long-white-cloud', 'tour-of-the-fjords', 'tour-high-passes', 'tour-cape', 'tour-southern-cross', 'tour-fin-del-mundo', 'tour-dragon', 'tour-ice-ash', 'tour-rift', 'tour-americas', 'tour-isles', 'tour-fire-islands', 'tour-atlas', 'tour-world-classics', 'tour-circuits', 'tour-new-roads', 'tour-rockies', 'tour-silk-road', 'tour-desert-tea-tundra', 'tour-fall-colors', 'tour-water-cities', 'tour-legendes', 'alpine', 'west-coast', 'upstate-ny', 'canyon-country', 'tour-of-lights']);
  assert.ok(TOURS.filter((t) => !t.grand).every((t) => t.stages.length >= 1 && t.stages.length <= 4));
  const grand = TOURS.find((t) => t.grand);
  assert.equal(grand.stages.length, 8, 'the grand tour: 8 stages (the builder\'s 4-stage limit is for your own)');
  assert.ok(TOURS.every((t) => t.region && t.image), 'each in a region, with a picture');
  const alpe = TOURS.find((t) => t.id === 'alpine').stages[1];
  assert.equal(alpe.item, 'builtin-park-alpedhuez'); assert.equal(alpe.startM, 111020);
});

test('[circuits] closed tracks only, each with its laps; a tour already under way keeps the stages it began with when the list grows', async () => {
  const { stagesNow } = await import('../js/race/tours.js'), t = TOURS.find((x) => x.id === 'tour-circuits');
  assert.deepEqual(t.stages.map((s) => [s.item, s.laps]), [['builtin-park-monaco', 6], ['builtin-park-monza', 2], ['builtin-park-lasvegas', 3]]);
  const begun = { ...t, stages: [t.stages[0], t.stages[2]].map((s) => ({ ...s })) }, run = newTour(begun, { size: 6, mode: 'teams', difficulty: 'medium', seed: 3 }); run.stage = 1;
  const now = stagesNow({ active: structuredClone(run), mine: [] }).active; assert.deepEqual(now.stages, run.stages); assert.equal(now.stage, 1);
});

test('[brumes tours] bot fatigue is capped over a long tour: half of it slept off each stage, never below the floor', () => {
  const t = newTour(TOURS.find((x) => x.grand), { size: 6, mode: 'teams', difficulty: 'medium', seed: 3 });
  const rows = [{ id: 'you', name: 'You', team: 0, isUser: true, finishT: 1000 }, { id: 'b1', name: 'A', team: 1, finishT: 1001 }];
  for (let i = 0; i < 8; i++) scoreStage(t, { rows, checkpoints: [], fatigue: { b1: 0.95 } });
  assert.ok(t.fatigue.b1 >= FATIGUE_FLOOR, `${t.fatigue.b1}`);
  assert.ok(t.fatigue.b1 > 0.9, 'not 0.95^8 (0.66)');
  assert.equal(t.done, true);
});

test('[brumes tours] the grand tour: its XP for 8 stages, its jersey, the finisher\'s socks; the pearl frame needs all five won', () => {
  const fin = (id, name, gcPlace, grand = false) => rideAward({ tour: { id, name, gcPlace, stages: grand ? 8 : 2, jerseys: [], ...(grand ? { grand: true } : {}) } });
  const g = fin('grand-tour-brumes', 'Grand Tour des Brumes', 5, true), plain = fin('tour-pic', 'Tour du Pic', 5);
  assert.equal(g.xp, 4 * plain.xp, '[1.2.1] 8 stages: four times a 2-stage tour');
  let u = unlockedKit(kitFacts({ awards: [g] }));
  assert.ok(u.has('socks-brumes') && !u.has('jersey-tour-grand') && !u.has('frame-brumes'));
  const wins = ['tour-kerbrume', 'tour-pic', 'tour-braise', 'tour-dunes'].map((id) => fin(id, id, 1));
  u = unlockedKit(kitFacts({ awards: [...wins] }));
  assert.ok(['jersey-tour-kerbrume', 'jersey-tour-pic', 'jersey-tour-braise', 'jersey-tour-dunes'].every((k) => u.has(k)));
  assert.ok(!u.has('frame-brumes'), 'not without the grand tour');
  u = unlockedKit(kitFacts({ awards: [...wins, fin('grand-tour-brumes', 'Grand Tour des Brumes', 1, true)] }));
  assert.ok(u.has('jersey-tour-grand') && u.has('frame-brumes'));
});
