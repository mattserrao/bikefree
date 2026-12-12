// Drafting ([features, 12 Dec 2026], owner: "a rider within ~0.5–3 m behind another (and roughly in line laterally) gets
// a CdA reduction (~25–35 % close behind, falling off with gap; more in a bunch)"). Pure: the race (js/race/race.js) works
// out every rider's cut each step; the user's goes to the session (js/session.js `draft`), which lightens the trainer's
// resistance through the same physics that sets it (SIM grade, ERG gear target) — as Zwift does.
//
// Positions: `s` metres along the course (a rider's centre), `x` metres across it (+ right).

export const DRAFT = {
  bikeM: 1.75,       // a bike's length: the wheel gap is the centres' distance less this
  fullGapM: 0.5,     // the full cut up to this wheel gap…
  endGapM: 3,        // …easing to none at this one
  maxCut: 0.32,      // CdA cut right on a wheel (−32 %)
  inLineM: 0.45,     // laterally: the full cut within this of the wheel's line (the wake is wider than the bike)…
  offLineM: 1.1,     // …none past this (beside, not behind)
  bunchAheadM: 10,   // a bunch: the riders within this ahead…
  bunchWidthM: 1.6,  // …and this either side
  bunchPer: 0.03,    // + this per extra rider in the bunch ahead…
  bunchMax: 0.12,    // …up to this
  maxTotal: 0.42,    // never more than −42 % (deep in a big bunch)
};

const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

/** The CdA cut (0–maxCut) from one rider `gapM` (wheel gap, m) ahead and `lateralM` off your line. */
export function draftCut(gapM, lateralM = 0, D = DRAFT) {
  if (!(gapM > -D.bikeM * 0.5) || gapM >= D.endGapM) return 0;   // (overlapping wheels count as on the wheel)
  const along = 1 - smooth(D.fullGapM, D.endGapM, gapM);
  const across = 1 - smooth(D.inLineM, D.offLineM, Math.abs(lateralM));
  return D.maxCut * along * across;
}

/**
 * The cut for rider `me` ({ s, x }) among `others` ([{ s, x }], `me` may be in it): the best single wheel, plus a bunch's
 * extra shelter when sitting in (more riders ahead close by), capped at maxTotal. → 0–maxTotal.
 */
export function draftFor(me, others, D = DRAFT) {
  let best = 0, bunch = 0;
  for (const o of others) {
    if (o === me) continue;
    const ds = o.s - me.s;
    if (!(ds > 0) || ds > D.bunchAheadM) continue;
    const dx = o.x - me.x;
    if (Math.abs(dx) < D.bunchWidthM) bunch++;
    const c = draftCut(ds - D.bikeM, dx, D);
    if (c > best) best = c;
  }
  if (best <= 0) return 0;
  const extra = Math.min(D.bunchMax, D.bunchPer * Math.max(0, bunch - 1)) * (best / D.maxCut);
  return Math.min(D.maxTotal, best + extra);
}
