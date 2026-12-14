// Stage races ([home, 14 Dec 2026], owner: "1-4 stages … Big XP points and jerseys"; docs/races-plan.md §3). Pure: the app
// (js/app/tours-ui.js) keeps a tour's state and runs each stage as a race (js/race/race.js, the same seeded field).
//
//   courseCheckpoints(eleAt, startM, finishM)  the stage's climbs (their summits, categorised) and its intermediate sprint,
//                                             in ridden metres from the start: [{ m, kind: 'climb' | 'sprint', cat, double, name }]
//   newTour(def, setup)                       a tour's state: { id, name, stages, setup, seed, stage: 0, gc, points, kom,
//                                             team, stageWins, results, fatigue, formK, done }
//   scoreStage(tour, stage)                   one stage's result into the tour (stage: { rows: [{ id, isUser, name, team,
//                                             finishT, place }], checkpoints: [{ kind, cat, double, order: [ids] }], fatigue,
//                                             formK }) → the stage's summary
//   standings(tour, kind)                     'gc' | 'points' | 'kom' | 'team': [{ id, name, team, value }] best first
//   jerseys(tour)                             { lider, puntos, montana, equipo } the holders (rider ids; equipo: a team id)

export const BONUS = { finish: [10, 6, 4], sprint: [3, 2, 1] };   // seconds off the overall time
export const POINTS = { finish: [25, 20, 16, 14, 12, 10, 8, 6, 4, 2], sprint: [6, 4, 2] };
// mountains points by category (the climb's gain × its average grade, m·%: HC ≥ 8,000 … cat 4 below 800)
export const KOM = { HC: [20, 15, 12, 10, 8, 6, 4, 2], 1: [10, 8, 6, 4, 2, 1], 2: [5, 3, 2, 1], 3: [2, 1], 4: [1] };
export const CAT_SCORE = [['HC', 8000], [1, 4000], [2, 2000], [3, 800], [4, 0]];
/** [brumes tours] a tour's bot fatigue: the share of it slept off before each stage, and the weakest a bot can be left. */
export const FATIGUE_REST = 0.5, FATIGUE_FLOOR = 0.93;
export const JERSEYS = { lider: 'Leader', puntos: 'Points', montana: 'Mountains', equipo: 'Best team' };   // ([menu tidy, 14 Dec] English names; the ids stay)
export const JERSEY_KIT = {   // (worn in the race: the holder's colours — invented, no real race's)
  lider: { a: '#e6b422', b: '#7a5a0e', p: '#fbf7ea', pattern: 'plain' },
  puntos: { a: '#2fa84f', b: '#16602b', p: '#16602b', pattern: 'plain' },
  montana: { a: '#f6f6f2', b: '#d11f2a', p: '#d11f2a', pattern: 'polka' },
};

export function catOf(gainM, avgPct) {
  const s = gainM * avgPct;
  for (const [c, min] of CAT_SCORE) if (s >= min) return c;
  return 4;
}

/**
 * The stage's checkpoints from its profile (eleAt(m): elevation at ridden metre m). Climbs: a rise of 40 m or more over 800 m
 * or more at 3 % or more, from a low to a summit (a drop of 25 m or more, or the finish, ends it); a summit within 300 m of
 * the finish is a summit finish (double points); 1.5 km without gaining ends one too. The sprint: the end of the flattest kilometre between 35 % and 75 % of the
 * stage (none on a stage under 4 km).
 */
export function courseCheckpoints(eleAt, startM, finishM) {
  const L = finishM - startM, step = 25, out = [];
  if (!(L > 0)) return out;
  const n = Math.floor(L / step), e = [];
  for (let i = 0; i <= n; i++) e.push(eleAt(startM + i * step));
  // (a little smoothing: 100 m)
  const sm = e.map((_, i) => { let t = 0, k = 0; for (let j = Math.max(0, i - 2); j <= Math.min(n, i + 2); j++) { t += e[j]; k++; } return t / k; });
  let lo = 0, hi = 0;
  const close = (end) => {
    const gain = sm[hi] - sm[lo], len = (hi - lo) * step;
    if (gain >= 40 && len >= 800 && (gain / len) * 100 >= 3) {
      const avg = (gain / len) * 100, m = hi * step;
      out.push({ m, kind: 'climb', cat: catOf(gain, avg), double: L - m <= 300, gainM: Math.round(gain), lengthM: len, avgPct: +avg.toFixed(1) });
    }
    lo = hi = end;
  };
  for (let i = 1; i <= n; i++) {
    if (sm[i] > sm[hi]) hi = i;
    // (not climbing yet — under 5 m above the low: the low moves on with the flat or the descent)
    if (sm[hi] - sm[lo] < 5 && sm[i] <= sm[lo] + 1) { lo = hi = i; continue; }
    if (sm[hi] - sm[i] >= 25 || (hi > lo && (i - hi) * step >= 1500)) close(i);   // (a drop, or a long plateau, ends a climb)
  }
  if (hi > lo) close(n);
  // the sprint
  if (L >= 4000) {
    const w = Math.round(1000 / step);
    let best = null;
    for (let i = Math.floor(n * .35); i + w <= Math.floor(n * .75); i++) {
      const g = Math.abs(sm[i + w] - sm[i]);
      if (!best || g < best.g) best = { i, g };
    }
    if (best) out.push({ m: (best.i + w) * step, kind: 'sprint', cat: null, double: false });
  }
  return out.sort((a, b) => a.m - b.m);
}

export function newTour(def, setup) {
  return { id: def.id, name: def.name, stages: def.stages.map((s) => ({ ...s })), setup: { ...setup }, seed: setup.seed ?? (Date.now() % 100000),
    stage: 0, gc: {}, points: {}, kom: {}, team: {}, names: {}, teams: {}, stageWins: {}, results: [], fatigue: {}, formK: 1, done: false, startedAt: Date.now() };
}

const add = (o, k, v) => { o[k] = (o[k] || 0) + v; };

/** One stage's result into the tour; returns the stage's summary. */
export function scoreStage(tour, stage) {
  const rows = stage.rows.slice().sort((a, b) => a.finishT - b.finishT);
  const bonus = {};
  rows.forEach((r, i) => {
    tour.names[r.id] = r.name; if (r.team != null) tour.teams[r.id] = r.team;
    if (i < BONUS.finish.length) add(bonus, r.id, BONUS.finish[i]);
    if (i < POINTS.finish.length) add(tour.points, r.id, POINTS.finish[i]);
    if (tour.points[r.id] == null) tour.points[r.id] = 0;
    if (tour.kom[r.id] == null) tour.kom[r.id] = 0;
  });
  for (const c of stage.checkpoints || []) {
    const order = c.order || [];
    if (c.kind === 'sprint') order.forEach((id, i) => { if (i < BONUS.sprint.length) add(bonus, id, BONUS.sprint[i]); if (i < POINTS.sprint.length) add(tour.points, id, POINTS.sprint[i]); });
    else { const pts = KOM[c.cat] || KOM[4]; order.forEach((id, i) => { if (i < pts.length) add(tour.kom, id, pts[i] * (c.double ? 2 : 1)); }); }
  }
  for (const r of rows) add(tour.gc, r.id, Math.max(0, r.finishT - (bonus[r.id] || 0)));
  // the team: its three best times on the stage, added up
  const byTeam = {};
  for (const r of rows) if (r.team != null) (byTeam[r.team] ||= []).push(r.finishT);
  for (const [t, ts] of Object.entries(byTeam)) if (ts.length >= 3) add(tour.team, t, ts.sort((a, b) => a - b).slice(0, 3).reduce((x, y) => x + y, 0));
  const winner = rows[0];
  if (winner) add(tour.stageWins, winner.id, 1);
  // ([brumes tours, 14 Dec] owner: bot fatigue capped so it can't build across a long tour) half of the old tiredness is
  // slept off before the new stage's is added, and no bot ends up weaker than FATIGUE_FLOOR of its form
  if (stage.fatigue) for (const [id, f] of Object.entries(stage.fatigue)) {
    const prev = tour.fatigue[id] ?? 1, rested = prev + (1 - prev) * FATIGUE_REST;
    tour.fatigue[id] = +Math.max(FATIGUE_FLOOR, Math.min(1, rested * f)).toFixed(4);
  }
  if (stage.formK != null && tour.stage === 0) tour.formK = stage.formK;
  const user = rows.find((r) => r.isUser);
  const summary = { stage: tour.stage, winner: winner?.id, winnerName: winner?.name, userPlace: user ? rows.indexOf(user) + 1 : null, field: rows.length, bonus: bonus.you || 0 };
  tour.results.push(summary);
  tour.stage++;
  tour.done = tour.stage >= tour.stages.length;
  return summary;
}

/** A classification, best first. */
export function standings(tour, kind = 'gc') {
  if (kind === 'team') {
    const counted = Object.entries(tour.team);
    return counted.map(([t, v]) => ({ id: t, team: +t, value: v })).sort((a, b) => a.value - b.value);
  }
  const src = kind === 'gc' ? tour.gc : kind === 'points' ? tour.points : tour.kom;
  const list = Object.entries(src).map(([id, value]) => ({ id, name: tour.names[id] || id, team: tour.teams[id] ?? null, value }));
  return kind === 'gc' ? list.sort((a, b) => a.value - b.value) : list.sort((a, b) => b.value - a.value || (tour.gc[a.id] ?? 1e9) - (tour.gc[b.id] ?? 1e9));
}

/** The jerseys' holders now: the leader of each classification (none for points or mountains still at 0). */
export function jerseys(tour) {
  const g = standings(tour, 'gc')[0], p = standings(tour, 'points')[0], k = standings(tour, 'kom')[0], t = standings(tour, 'team')[0];
  return { lider: g?.id ?? null, puntos: p && p.value > 0 ? p.id : null, montana: k && k.value > 0 ? k.id : null, equipo: t ? t.team : null };
}

/** Seconds behind the overall leader for each rider (the race's GC-aware tactics). */
export function gcGaps(tour) {
  const l = standings(tour, 'gc'), lead = l[0]?.value ?? 0;
  return Object.fromEntries(l.map((r) => [r.id, r.value - lead]));
}
