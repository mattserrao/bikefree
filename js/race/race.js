// A race against bot riders ([features, 12 Dec 2026], owner: "No live multiplayer (no server yet). Build offline races").
// Pure (no DOM, no three.js): js/app/race-ui.js steps it with the session's clock and draws it; the tests drive it alone.
//
//   const race = new Race({ field: makeField(…), startLineM, finishM, gradeAt, params, seed })
//   race.step(dt, { s, v, power })   the user's ridden metres (from the route's start), speed and power, after the session's step
//   race.userDraft                   the CdA cut the user rides in now (0–0.42: js/race/draft.js) → session.draft
//   race.standings()                 [{ id, name, team, isUser, s, finishT, place, gapS }] in race order
//   race.result()                    the placings at the end (unfinished riders' times projected): { place, field, rows, teams }
//
// Bots ride the user's physics (js/physics.js stepSpeed, as js/pacer.js's pacer), each its own power: its baseW on the
// flat (the field's spread: js/race/field.js), more up a climb (more for a climber), less down one; a W′-style reserve
// (spent above its threshold, refilled below it) that empties into a fade; its stamina fading its threshold over the race;
// the draft of the riders ahead (js/race/draft.js); the lanes (js/race/lanes.js: no one rides through anyone, the user
// included; a faster rider moves out to pass, a rider takes a wheel that's going its speed). Tactics, once a second:
// a breakaway early on, attacks on the climbs, (teams) domestiques pacing their leader and chasing a break, a lead-out
// for the sprint; then the sprint. A rolling start: the field holds its grid round the user until the user crosses the
// start line (the START arch), and the clock starts there.
import { stepSpeed, resistForce, DEFAULTS, DRIVETRAIN_LOSS } from '../physics.js';
import { draftFor } from './draft.js';
import { BIKE_M, WIDTH_M, LANE_MIN, LANE_MAX, laneX, nearestLane, blockerAhead, maxS, corridorClear, stepAcross, passingLane, resolve, lanesAt } from './lanes.js';
import { seeded } from './field.js';
import { turnCadence, cadenceFor, styleOf } from '../world/toolbox/core/pedal.js';

export const RACE = {
  farM: 400,            // bots further than this from the user step once a second (physics and tactics both)
  farDt: 1,
  tacticS: 1,           // tactics decided once a second
  fadeAtEnd: 0.15,      // a rider of stamina 0 has lost this much of its threshold by the finish (stamina 1: none)
  recoverS: 300,        // W′ refills from empty in about this long riding easy
  breakFrom: 0.06,      // the breakaway goes somewhere between these shares of the race…
  breakTo: 0.25,
  breakGoM: 80,         // …and the chase starts when it's this far up the road
  caughtM: 12,          // a break this close to the bunch is caught
  leadoutM: 1200,       // the lead-out starts this far from the line
  sprintM: 200,         // the sprint: from this far (+150 m for a pure sprinter)
  climbPct: 4,          // a climb, for attacks: the next 300 m averaging this or more
  maxAttacks: 2,        // at most this many riders attacking at once…
  attackGapS: 75,       // …and a new attack this long after the last at the soonest
  passBelow: 0.86,      // a rider in the bunch pulls out to pass only when the wheel ahead goes slower than this × its own solo pace
  hangOn: 1.12,
  // [home, 14 Dec] (owner: "Profile FTP + an in-race nudge") the field's form: after formS of racing, your average power
  // against the field's (avgW, your FTP × the difficulty): more than formOff above or below it and the field moves toward
  // you — half the difference, at most formMax — eased in over formEaseS. Once a race; off on a tour's later stages.
  formS: 300, formOff: 0.15, formMax: 0.1, formEaseS: 60,
  // (owner: "Chase your attacks") you this far clear of the bunch for chaseAfterS (20–40 s: sooner late in the race and
  // with a bigger gap): the rivals chase — two rival domestiques (teams), the two strongest with something left (free-for-all)
  clearM: 20, chaseAfterS: [20, 40],
  // (owner: "Rival's attacks on you") you well over your FTP (limitOver ×) for limitS, or fading on a climb (your last
  // 30 s down fadeDrop on the 30 s before, the road 4 %+): a rival leader or climber near you with reserve left attacks —
  // once every testGapS at most
  limitOver: 1.05, limitS: 30, fadeDrop: 0.15, testGapS: 150,         // …and on a wheel it will go up to this × its threshold to hold it (its reserve pays: then it's dropped)
};

const finite = (x, d = 0) => (Number.isFinite(x) ? x : d);

export class Race {
  /**
   * field: js/race/field.js makeField(); startLineM: the start line (ridden metres, the START arch); finishM: the finish
   * line (ridden metres); gradeAt(m) → % grade at ridden metre m; params: physics params (js/physics.js DEFAULTS: crr …;
   * each bot's own mass and CdA go on top); user: { name, kg }.
   */
  constructor({ field, startLineM = 0, finishM = 10000, gradeAt = () => 0, params = DEFAULTS, user = {}, seed = 1, nudge = true,
    checkpoints = [], gcGap = null, formK = 1, plan = 'protect', narrows = null, courseM = null }) {
    this.narrows = narrows; this.courseM = courseM || ((m) => m);      // ([philadelphia] where a street is too narrow for a bunch, in the route's own metres)
    this.field = field; this.mode = field.mode; this.difficulty = field.difficulty;
    this.startLineM = Math.max(0, startLineM); this.finishM = Math.max(this.startLineM + 100, finishM);
    this.gradeAt = (m) => finite(gradeAt(Math.max(0, m)));
    this.params = params;
    this.rand = seeded(seed * 7919 + 13);
    this.t = 0; this.t0 = null; this.phase = 'neutral';
    // ([home, 14 Dec] your role: the leader, or a domestique for a bot leader of your team — js/race/field.js userRole)
    this.user = { id: 'you', isUser: true, name: user.name || 'You', team: field.teams.length ? 0 : null, role: field.userRole === 'domestique' && field.teams.length ? 'domestique' : 'leader', s: 0, x: 0, v: 0, power: 0, finishT: null, draft: 0 };
    this.bots = field.bots.map((b) => ({ ...b, s: 0, x: 0, lane: 0, home: 0, v: 0, power: 0, cad: 0, wbal: b.wPrime, state: 'pack', until: 0, cool: 0,
      tactT: 0, acc: 0, finishT: null, draft: 0, gridDs: 0, deepS: 0 }));
    this.riders = [this.user, ...this.bots];
    this.breakAt = RACE.breakFrom + (RACE.breakTo - RACE.breakFrom) * this.rand();
    this.breakIds = null;    // the riders who went in the break (once)
    this.events = [];        // [{ t, kind, text }] for the HUD's ticker and the log (taken by takeEvents)
    // [home, 14 Dec] the field's form (1: as made), its target, your power so far; your attacks; the tests at your limit
    this.formK = formK; this.formTo = formK; this.formDone = !nudge; this._uJ = 0; this._uT = 0;
    // [home, 14 Dec] (PR B) a stage's checkpoints (js/race/stage-race.js courseCheckpoints: climbs' summits, the sprint) and who
    // crossed each in what order; the riders' overall gaps (s behind the leader: the tour's GC-aware tactics); your team's
    // plan ('protect' | 'sprint' | 'breakaway' | 'climber'); your calls' effects
    this.checkpoints = checkpoints.map((c) => ({ ...c, at: this.startLineM + c.m, order: [] }));
    this.gcGap = gcGap; this.plan = ['protect', 'sprint', 'breakaway', 'climber'].includes(plan) ? plan : 'protect'; this._sitIn = -1e9;
    this._clearT = null; this._overS = 0; this._testAt = -1e9; this._p30 = []; 
    this._grid();
  }

  /** The start grid round the user (at s 0, x 0): rows of up to 7 across, 2.3 m apart, the user in the second row. */
  _grid() {
    const lanes = [-3, -1, 1, -4, -2, 0, 2].filter((k) => k >= LANE_MIN && k <= LANE_MAX);
    const slots = [];
    for (let row = 0; slots.length < this.bots.length; row++) for (const k of lanes) if (!(row === 1 && k === 0)) slots.push({ ds: 2.3 - 2.3 * row, k });
    this.bots.forEach((b, i) => { const sl = slots[i]; b.gridDs = sl.ds; b.s = sl.ds; b.lane = b.home = sl.k; b.x = laneX(sl.k); });
  }

  get raceT() { return this.t0 == null ? 0 : this.t - this.t0; }
  get leaderS() { let m = -Infinity; for (const r of this.riders) if (r.s > m) m = r.s; return m; }
  /** The CdA cut the user rides in (0–0.42). */
  get userDraft() { return this.user.draft; }
  get done() { return this.user.finishT != null && this.bots.every((b) => b.finishT != null); }

  _event(kind, text) { this.events.push({ t: this.raceT, kind, text }); if (this.events.length > 40) this.events.shift(); }
  takeEvents() { const e = this.events; this.events = []; return e; }

  /** Advance dt seconds; `u`: the user after the session's own step ({ s: ridden metres, v: m/s, power: W }). */
  step(dt, u = {}) {
    if (!(dt > 0)) return;
    this.t += dt;
    const U = this.user, before = U.s;
    U.s = finite(u.s, U.s); U.v = Math.max(0, finite(u.v)); U.power = finite(u.power); U.x = 0;
    // the user moved first: a bot that was ahead of the user in its line stays ahead (it's nudged on, at the user's
    // speed) — the user is never held up or moved by a bot
    for (const b of this.bots) {
      if (b.s >= before && b.s < U.s + BIKE_M && Math.abs(b.x - U.x) < WIDTH_M) { b.s = U.s + BIKE_M; b.v = Math.max(b.v, U.v); }
    }
    if (this.phase === 'neutral' && U.s >= this.startLineM) { this.phase = 'race'; this.t0 = this.t; this._event('start', 'The race is on'); }
    this._finishLine(U, dt);
    // front to back: each rider kept off the ones ahead, already moved
    const order = this.bots.slice().sort((a, b) => b.s - a.s);
    const frac = Math.min(1, Math.max(0, (this.leaderS - this.startLineM) / (this.finishM - this.startLineM)));
    if (this.phase === 'race') this._breakaway(frac);
    this._breakUp = this.bots.some((b) => b.state === 'break') && !this.bots.some((b) => b.state === 'chase');
    for (const b of order) {
      const far = Math.abs(b.s - U.s) > RACE.farM;
      b.acc += dt;
      if (far && b.acc < RACE.farDt) continue;
      const h = b.acc; b.acc = 0;
      if (this.phase === 'race' && (b.tactT -= h) <= 0) { b.tactT = RACE.tacticS; this._tactics(b, frac); }
      this._stepBot(b, h, far);
    }
    resolve(this.riders, U);
    U.draft = draftFor(U, this.riders);
    if (this.phase === 'race') this._you(dt, frac);
    if (this.phase === 'race') {
      for (const c of this.checkpoints) if (c.order.length < this.riders.length) {
        const over = this.riders.filter((r) => r.s >= c.at && !c.order.includes(r.id)).sort((a, b) => b.s - a.s);
        for (const r of over) c.order.push(r.id);
      }
      for (const b of this.bots) if (b.finishT == null && ['break', 'attack', 'chase', 'leadout', 'sprint', 'pull'].includes(b.state)) b.deepS += dt;
    }
  }

  /** [home, 14 Dec] the team leader (you, or your team's bot leader when you ride as a domestique). */
  _leaderOf(team) {
    if (team === 0 && this.user.role === 'leader') return this.user;
    return this.bots.find((x) => x.team === team && x.role === 'leader') || (team === 0 ? this.user : null);
  }
  /** [home, 14 Dec] each bot's form for the next stage: those that went deep (breaks, attacks, chases, pulls, the sprint) a
   *  little weaker (up to 5 %, less for a rider of stamina) — js/race/stage-race.js keeps it in the tour. */
  fatigue() {
    return Object.fromEntries(this.bots.map((b) => [b.id, +(1 - Math.min(0.05, (b.deepS / 900) * 0.05) * (1.2 - 0.4 * b.stamina)).toFixed(4)]));
  }
  /** [home, 14 Dec] your call to your team (team races): 'attack' | 'chase' | 'pull' | 'sitin' → the ticker's line, or null. */
  call(kind) {
    if (this.mode !== 'teams' || this.phase !== 'race' || this.user.finishT != null) return null;
    const t = this.raceT, U = this.user, mates = this.bots.filter((b) => b.team === 0 && b.finishT == null);
    const near = (m) => Math.abs(m.s - U.s) < 60;
    const fresh = (a, b) => b.wbal / b.wPrime - a.wbal / a.wPrime;
    const doms = mates.filter((b) => b.role !== 'leader').sort(fresh);
    let text = null;
    if (kind === 'attack') {
      const b = U.role === 'domestique' ? mates.find((m) => m.role === 'leader' && near(m)) : doms.find((m) => near(m) && m.wbal > 0.3 * m.wPrime);
      if (b) { b.state = 'attack'; b.until = t + 20 + 10 * this.rand(); b.cool = b.until + 60; this._lastAttack = t; text = U.role === 'domestique' ? `Your leader ${b.name} attacks` : `${b.name} attacks for you`; }
    } else if (kind === 'chase') {
      const go = doms.filter((m) => m.wbal > 0.25 * m.wPrime).slice(0, 2);
      for (const b of go) { b.state = 'chase'; b.until = t + 60 + 30 * this.rand(); b.cool = b.until + 30; }
      if (go.length) text = `Your team chases`;
    } else if (kind === 'pull') {
      const b = doms.find((m) => near(m) && m.wbal > 0.25 * m.wPrime);
      if (b) { b.state = 'pull'; b.until = t + 90; b.cool = b.until + 30; text = `${b.name} pulls on the front`; }
    } else if (kind === 'sitin') {
      this._sitIn = t + 120;
      for (const b of mates) if (['pull', 'chase', 'attack', 'break'].includes(b.state)) { b.state = 'pack'; b.until = 0; b.cool = t + 120; }
      text = 'Your team sits in';
    }
    if (text) this._event('call', text);
    return text;
  }

  /** [home, 14 Dec] the field and you: its form against yours, your attacks chased, a rival's test when you're at your limit. */
  _you(dt, frac) {
    const U = this.user, t = this.raceT, ftp = this.field.ftp || this.field.avgW / 0.8;
    // the field's form
    if (!this.formDone) {
      this._uJ += U.power * dt; this._uT += dt;
      if (this._uT >= RACE.formS) {
        this.formDone = true;
        const ratio = this._uJ / this._uT / this.field.avgW;
        if (Math.abs(ratio - 1) > RACE.formOff) {
          this.formTo = 1 + Math.max(-RACE.formMax, Math.min(RACE.formMax, (ratio - 1) / 2));
          this._event('form', `The field adjusts to your form (${this.formTo > 1 ? '+' : ''}${Math.round((this.formTo - 1) * 100)} %)`);
        }
      }
    }
    if (this.formK !== this.formTo) {
      const step = (RACE.formMax / RACE.formEaseS) * dt;
      this.formK = Math.abs(this.formTo - this.formK) <= step ? this.formTo : this.formK + Math.sign(this.formTo - this.formK) * step;
    }
    if (U.finishT != null) return;
    // your attack: clear of the bunch (the first rider behind you that isn't in a break or attacking)
    const live = this.bots.filter((b) => b.finishT == null);
    const behind = live.filter((b) => b.s < U.s && b.state !== 'break' && b.state !== 'attack');
    const ahead = live.filter((b) => b.s > U.s + 2 && b.state !== 'break');
    const gap = !ahead.length && behind.length ? U.s - Math.max(...behind.map((b) => b.s)) : 0;
    if (gap > RACE.clearM) {
      this._clearT ??= t;
      const [lo, hi] = RACE.chaseAfterS, wait = hi - (hi - lo) * Math.min(1, frac + Math.max(0, gap - RACE.clearM) / 80);
      if (t - this._clearT >= wait && !live.some((b) => b.chasingYou)) {
        const pool = this.mode === 'teams'
          ? live.filter((b) => b.team !== 0 && b.role === 'domestique' && b.wbal > 0.4 * b.wPrime && U.s - b.s < 120)
          : live.filter((b) => b.wbal > 0.5 * b.wPrime && U.s - b.s < 120);
        const go = pool.sort((a, c) => c.cp * (c.wbal / c.wPrime) - a.cp * (a.wbal / a.wPrime)).slice(0, 2);
        for (const b of go) { b.state = 'chase'; b.until = t + 60 + 40 * this.rand(); b.cool = b.until + 60; b.chasingYou = true; }
        if (go.length) this._event('chase', this.mode === 'teams' ? `${this.field.teams[go[0].team]?.name || 'A team'} chase you` : `${go.map((b) => b.name).join(' and ')} chase you`);
      }
    } else {
      this._clearT = null;
      for (const b of live) if (b.chasingYou && b.state !== 'chase') b.chasingYou = false;
    }
    // a test when you're at your limit
    this._p30.push([t, U.power]);
    while (this._p30.length && this._p30[0][0] < t - 60) this._p30.shift();
    this._overS = U.power > ftp * RACE.limitOver ? this._overS + dt : Math.max(0, this._overS - dt * 2);
    const avg = (a, b) => { const xs = this._p30.filter(([tt]) => tt >= a && tt < b).map(([, p]) => p); return xs.length ? xs.reduce((x, y) => x + y, 0) / xs.length : null; };
    const climb = (this.gradeAt(U.s + 50) + this.gradeAt(U.s + 150)) / 2 >= 4;
    const now30 = avg(t - 30, t + 1), prev30 = avg(t - 60, t - 30);
    const fading = climb && now30 != null && prev30 != null && prev30 > 0.7 * ftp && now30 < prev30 * (1 - RACE.fadeDrop);
    if ((this._overS >= RACE.limitS || fading) && t - this._testAt > RACE.testGapS && frac < 0.97) {
      const near = live.filter((b) => Math.abs(b.s - U.s) < 30 && b.state !== 'attack' && b.state !== 'sprint' && b.wbal > 0.6 * b.wPrime
        && (b.role === 'leader' || b.climber > 0.6) && (this.mode !== 'teams' || b.team !== 0));
      const b = near.sort((x, y) => y.cp * (1 + y.climber) - x.cp * (1 + x.climber))[0];
      this._testAt = t; this._overS = 0;
      if (b) { b.state = 'attack'; b.until = t + 20 + 20 * this.rand(); b.cool = b.until + 90; this._lastAttack = t; this._event('attack', `${b.name} attacks — you're on your limit`); }
    }
  }

  _finishLine(r, h) {
    if (r.finishT != null || this.phase !== 'race' || r.s < this.finishM) return;
    const over = r.v > 0.1 ? Math.min(h, (r.s - this.finishM) / r.v) : 0;   // (when in the last step it crossed)
    r.finishT = Math.max(0, this.raceT - over);
    const place = r.fin = this.riders.filter((x) => x.finishT != null).length, last = this.riders.reduce((t, x) => (x !== r && x.finishT != null && x.finishT <= r.finishT && x.finishT > t ? x.finishT : t), -1); r.close = last >= 0 && r.finishT - last < .35;      // (fin, close: how he takes it, life/rider-manners.js)
    if (place === 1) this._event('win', `${r.isUser ? 'You win' : `${r.name} wins`}`);
    if (r.isUser) this._event('finish', `You finish ${place}${place === 1 ? 'st' : place === 2 ? 'nd' : place === 3 ? 'rd' : 'th'}`);
  }

  /** A bot's threshold now (its stamina fades it over the race). */
  _cp(b, frac) { return b.cp * this.formK * (1 - RACE.fadeAtEnd * (1 - b.stamina) * frac); }

  /** The power a bot wants now: its state's, on this grade, held back when its reserve is empty. */
  _want(b, g, frac) {
    const cp = this._cp(b, frac), base = b.baseW * cp / b.cp;
    const gf = g > 0 ? 1 + (0.05 + 0.15 * b.climber) * Math.min(g, 8) / 8 : g < -1.5 ? Math.max(0.2, 1 + 0.12 * (g + 1.5)) : 1;
    let P;
    switch (b.state) {
      // (pacing the leader: a little under threshold; easier with a break up the road and no chase on — the bunch lets it go)
      case 'pull': P = (b.hard ? cp * 1.04 : this._breakUp ? base * 1.02 : cp * 0.97) * Math.max(gf, 0.6); break;   // ([home, 14 Dec] hard: your 'climber' plan)
      case 'chase': P = cp * 1.03 * Math.max(gf, 0.6); break;
      case 'break': P = cp * (this.raceT - b.since < 120 ? 1.08 : 0.97) * Math.max(gf, 0.6); break;
      case 'attack': P = cp * (1.2 + 0.15 * b.aggression); break;
      case 'leadout': P = cp * 1.2; break;
      case 'sprint': P = cp * (1.6 + 0.6 * b.sprinter); break;
      case 'done': P = base * 0.35; break;
      default: P = base * gf;
        // on a wheel: it digs in to hold it (the speed is the wheel's; the effort over threshold comes out of its reserve)
        if (b.onWheel) P = Math.max(P, cp * RACE.hangOn);
    }
    if (b.wbal < 0.08 * b.wPrime) P = Math.min(P, cp * 0.92);   // empty: back to below threshold (it fades, is dropped)
    return P;
  }

  /** Steady speed at power P on grade g with no draft (a few Newton steps on the power balance). */
  _solo(b, P, g) {
    const p = this._p(b, 0);
    let v = Math.max(2, b.v || 8);
    for (let i = 0; i < 6; i++) {
      const f = (resistForce(v, g, p) * v) / (1 - DRIVETRAIN_LOSS) - P;
      const dv = 0.01, f2 = (resistForce(v + dv, g, p) * (v + dv)) / (1 - DRIVETRAIN_LOSS) - P;
      const d = (f2 - f) / dv;
      if (!(d > 1e-6)) break;
      v = Math.max(0.5, v - f / d);
    }
    return v;
  }

  _p(b, cut) { return { ...this.params, riderKg: b.kg, bikeKg: this.params.bikeKg ?? DEFAULTS.bikeKg, cda: b.cda * (1 - cut) }; }

  _stepBot(b, h, far) {
    const U = this.user, all = this.riders;
    const g = this.gradeAt(b.s);
    const v0 = b.v;
    let v;
    if (this.phase === 'neutral') {
      // rolling to the line: hold the grid round the user (their speed, easing to the slot), no tactics
      v = Math.max(0, U.v + 0.4 * (U.s + b.gridDs - b.s));
      v = Math.min(v, Math.max(U.v, 0) + 1.5);
    } else {
      const frac = Math.min(1, Math.max(0, (b.s - this.startLineM) / (this.finishM - this.startLineM)));
      const P = this._want(b, g, frac);
      b.draft = draftFor(b, all);
      v = stepSpeed(v0, P, g, h, this._p(b, b.draft));
      if (b.finishT != null && b.s > this.finishM + 40 + (Number(b.id.slice(1)) % 5) * 6) v = Math.max(0, v0 - 1.5 * h);   // (past the line: rolls to a stop)
      if (!far) v = this._traffic(b, v, P, g);
    }
    // never through the rider ahead in its line (the user included), never backwards
    const want = b.s + v * h, s1 = maxS(b, all, want);
    if (s1 < want) v = Math.max(0, (s1 - b.s) / h);
    b.s = s1; b.v = v;
    if (!far) { stepAcross(b, all, h); this._yield(b); }
    // the power that took: for its reserve and its pedalling (drafting or held up: less than it wanted)
    const p = this._p(b, b.draft), va = (v0 + v) / 2, m = p.riderKg + p.bikeKg;
    const Pact = Math.max(0, ((m * (v - v0)) / h + resistForce(Math.max(va, 0.5), g, p)) * Math.max(va, 0) / (1 - DRIVETRAIN_LOSS));
    b.power = this.phase === 'neutral' ? Math.min(Pact, b.baseW * 0.6) : Pact;
    const cp = this._cp(b, Math.min(1, Math.max(0, (b.s - this.startLineM) / (this.finishM - this.startLineM))));
    if (b.power > cp) b.wbal = Math.max(0, b.wbal - (b.power - cp) * h);
    else b.wbal = Math.min(b.wPrime, b.wbal + ((cp - b.power) / cp) * (b.wPrime / RACE.recoverS) * h);
    b.cad = turnCadence(b.cad, b.power > 15 ? cadenceFor(b.style ||= styleOf(b.id), { v, grade: g, share: b.power / cp }) : 0, h);   // ([fans and animation] his own legs, and the hill's)
    this._finishLine(b, h);
  }

  /** The riders round a bot: follow the wheel in its line (or pull out to pass it), or take a wheel going its speed. */
  _traffic(b, v, P, g) {
    const all = this.riders;
    if (this.narrows) {      // ([philadelphia] into single file or two abreast before the street closes in; whoever finds no gap eases off for one)
      b.lim = lanesAt(this.narrows, this.courseM(b.s)); const k = b.lim ? Math.max(b.lim[0], Math.min(b.lim[1], b.lane)) : b.lane;
      if (k !== b.lane) { b.lane = k; b.backTo = null; b.passing = null; }
      if (b.lim && (b.x < laneX(b.lim[0]) - .1 || b.x > laneX(b.lim[1]) + .1) && all.some((o) => o !== b && Math.abs(o.s - b.s) < BIKE_M + .3 && Math.abs(o.x - b.x) < WIDTH_M * 1.6 && (o.x - b.x) * (laneX(k) - b.x) > 0 && (o.s > b.s || (o.s === b.s && o.id < b.id)))) v *= .86;
    }
    const goer = (r) => r.state === 'break' || r.state === 'attack';
    const look = 3 + b.v * 1.5;
    const blk = blockerAhead(b, all, look);
    // (on a wheel it digs in to hold it — but the bunch doesn't jump on a breakaway's or an attacker's wheel at once)
    b.onWheel = !!blk && blk.s - b.s - BIKE_M < 4 && !goer(blk);
    const moving = Math.abs(b.x - laneX(b.lane)) > 1e-6;
    const eager = b.state !== 'pack' && b.state !== 'done';
    if (blk) {
      const gap = blk.s - b.s - BIKE_M;
      const solo = eager ? Infinity : this._solo(b, P, g);
      const pass = eager || blk.v < solo * RACE.passBelow;
      // (out to pass, remembering the line it came from: back in once past — js/race/lanes.js passingLane)
      if (pass && !moving) { const k = passingLane(b, all, -1); if (k != null) { b.backTo = nearestLane(b.x); b.passing = blk; b.passT = this.t; b.lane = k; } }
      // (still behind it meanwhile: follow, at a wheel's gap — a breakaway's or an attacker's wheel the bunch lets go)
      if (goer(blk) && !eager) v = Math.min(v, blk.v * 0.97);
      else if (gap < 3 && Math.abs(blk.x - b.x) < WIDTH_M) v = Math.min(v, Math.max(0, blk.v + (gap - 0.4) * 0.8));
      return v;
    }
    if (moving) return v;
    // back in after a pass: into the line it left, once clear of the rider it passed
    if (b.backTo != null) {
      const p = b.passing;
      if (this.t - b.passT > 20 || !p) b.backTo = null;
      else if (p.s < b.s - BIKE_M - 0.8 && corridorClear(b, all, b.backTo, { aheadM: BIKE_M + 1.2, behindM: BIKE_M + 0.6 })) { b.lane = b.backTo; b.backTo = null; b.passing = null; return v; }
      else return v;
    }
    // pacing its leader: in front of the leader's line, so the leader sits on its wheel
    if (b.state === 'pull' || b.state === 'leadout') {
      const L = b.state === 'leadout' ? (this.bots.find((x) => x.team === b.team && x.role === 'sprinter') || this._leaderOf(b.team)) : this._leaderOf(b.team);
      if (L && b.s > L.s && b.s - L.s < 20) {
        const k = nearestLane(L.x);
        if (k !== b.lane && b.s - L.s > BIKE_M + 0.5 && corridorClear(b, all, k, { aheadM: BIKE_M + 1.5, behindM: Math.min(b.s - L.s - 0.1, BIKE_M + 0.6) })) b.lane = k;
      }
    }
    if (eager) return v;
    // no one in its line: the nearest rider ahead within 12 m a lane or two across — take its wheel if it's going fast
    // enough (sitting in), else stay; nobody at all near: back toward its own lane when clear
    let near = null;
    for (const o of all) {
      if (o === b) continue;
      const ds = o.s - b.s, dx = Math.abs(o.x - b.x);
      if (ds > 0.2 && ds < 12 && dx < 1.6 && !goer(o) && (!near || ds < near.s - b.s)) near = o;
    }
    if (near) {
      const k = nearestLane(near.x);
      if (k !== b.lane && near.v >= this._solo(b, P, g) * 0.97 && corridorClear(b, all, k, { aheadM: Math.max(BIKE_M + 0.4, near.s - b.s - BIKE_M * 0.5), behindM: BIKE_M + 0.6 })) b.lane = k;
    } else if (b.lane !== b.home) {
      const k = b.lane + Math.sign(b.home - b.lane);
      if (corridorClear(b, all, k, { aheadM: 4, behindM: 4 })) b.lane = k;
    }
    return v;
  }

  /** The user closing from behind in a bot's line: it moves aside if it can, else it rides on at the user's speed. */
  _yield(b) {
    const U = this.user, ds = b.s - U.s;
    if (!(ds > 0 && ds < 6) || Math.abs(b.x - U.x) >= WIDTH_M || U.v <= b.v + 0.2) return;
    if (Math.abs(b.x - laneX(b.lane)) < 1e-6) {
      const k = passingLane(b, this.riders, b.x <= 0 ? -1 : 1);
      if (k != null && Math.abs(laneX(k) - U.x) >= WIDTH_M) { b.lane = k; return; }
    }
    if (ds < BIKE_M + 1.5) b.v = Math.max(b.v, U.v);
  }

  /** The breakaway: once, between breakFrom and breakTo of the race, 1–3 riders from the front go. */
  _breakaway(frac) {
    if (this.breakIds || frac < this.breakAt) return;
    const front = this.leaderS;
    const pool = this.bots.filter((b) => b.finishT == null && front - b.s < 30 && b.wbal > 0.8 * b.wPrime);
    if (!pool.length) { this.breakIds = []; return; }
    let pick;
    if (this.mode === 'teams') {
      // a domestique from one or two teams (not yours: your teammates ride for you)
      // ([home, 14 Dec] your team's plan 'breakaway': one of yours goes too)
      const teams = [...new Set(pool.filter((b) => b.role === 'domestique' && (b.team !== 0 || this.plan === 'breakaway')).map((b) => b.team))].sort(() => this.rand() - 0.5).slice(0, 1 + Math.floor(this.rand() * 2));
      if (this.plan === 'breakaway' && !teams.includes(0) && pool.some((b) => b.team === 0 && b.role === 'domestique')) teams[0] = 0;
      pick = teams.map((t) => pool.filter((b) => b.team === t && b.role === 'domestique').sort((a, c) => c.aggression - a.aggression)[0]).filter(Boolean);
    } else pick = pool.slice().sort((a, c) => c.aggression * c.cp - a.aggression * a.cp).slice(0, 1 + Math.floor(this.rand() * 3));
    // ([home, 14 Dec] on a tour: riders far down on time are let go — a threat to the overall would be brought back)
    if (this.gcGap && pick.length) pick = pick.map((b) => ((this.gcGap[b.id] ?? 0) < 120 ? pool.filter((x) => x.team === b.team && !pick.includes(x)).sort((x, y) => (this.gcGap[y.id] ?? 0) - (this.gcGap[x.id] ?? 0))[0] || b : b));
    this.breakIds = pick.map((b) => b.id);
    for (const b of pick) { b.state = 'break'; b.since = this.raceT; }
    if (pick.length) this._event('break', `${pick.map((b) => b.name).join(', ')} ${pick.length > 1 ? 'go' : 'goes'} clear`);
  }

  /** The gap (m) from the break's last rider to the front of the bunch behind it (0: no break on). */
  _breakGap() {
    const inBreak = this.bots.filter((b) => b.state === 'break' && b.finishT == null);
    if (!inBreak.length) return 0;
    const ids = new Set(inBreak.map((b) => b.id));
    const back = Math.min(...inBreak.map((b) => b.s));
    let bunch = -Infinity;
    for (const r of this.riders) if (!ids.has(r.id) && r.s < back && r.s > bunch) bunch = r.s;
    return bunch === -Infinity ? 0 : back - bunch;
  }

  _tactics(b, frac) {
    const toGo = this.finishM - b.s, t = this.raceT;
    if (b.finishT != null) { b.state = 'done'; return; }
    // the sprint
    if (toGo < RACE.sprintM + 150 * b.sprinter && (b.wbal > 0.15 * b.wPrime || toGo < 120)) { b.state = 'sprint'; return; }
    if (b.state === 'sprint') return;
    // (teams) the lead-out: a domestique with its sprinter (or leader) close on its wheel
    if (this.mode === 'teams' && toGo < RACE.leadoutM * (b.team === 0 && this.plan === 'sprint' ? 1.6 : 1) && b.role === 'domestique' && b.wbal > 0.3 * b.wPrime) {
      const mate = this.riders.find((r) => r !== b && r.team === b.team && (r.role === 'sprinter' || r.role === 'leader') && r.finishT == null && b.s - r.s > 0 && b.s - r.s < 15);
      if (mate) { if (b.state !== 'leadout') { b.state = 'leadout'; if (!this._ledOut?.has(b.team)) { (this._ledOut ||= new Set()).add(b.team); this._event('leadout', `${this.field.teams[b.team]?.name || 'A team'} lead out the sprint`); } } return; }
    }
    if (b.state === 'leadout' && b.wbal < 0.1 * b.wPrime) { b.state = 'pack'; return; }
    // a break: on until it's spent or caught
    if (b.state === 'break') {
      // (caught: back within reach after it got clear, or never clear after 3 minutes)
      const gap = this._breakGap();
      if (gap > 3 * RACE.caughtM) b.clear = true;
      if (b.wbal < 0.2 * b.wPrime || (gap < RACE.caughtM && (b.clear || t - b.since > 180))) { b.state = 'pack'; b.cool = t + 120; if (!this.bots.some((x) => x.state === 'break')) this._event('caught', 'The break is caught'); }
      return;
    }
    // a state with an end
    if (b.until > t && b.state !== 'pack') {
      if (b.state === 'attack' && b.wbal < 0.15 * b.wPrime) { b.state = 'pack'; b.cool = t + 90; }
      return;
    }
    if (b.state !== 'pack') { b.state = 'pack'; b.hard = false; b.cool = t + 60; }
    if (b.cool > t) return;
    // ([home, 14 Dec] your call "Sit in": your team holds back for two minutes)
    if (b.team === 0 && this._sitIn > t) return;
    // ([home, 14 Dec] your plan 'climber': on a climb in the last 35 %, your team sets a hard pace for you)
    if (this.mode === 'teams' && b.team === 0 && this.plan === 'climber' && b.role === 'domestique' && frac > 0.65 && b.wbal > 0.3 * b.wPrime
      && (this.gradeAt(b.s + 100) + this.gradeAt(b.s + 300)) / 2 >= RACE.climbPct && !this.bots.some((x) => x.team === 0 && x.state === 'pull')) {
      b.state = 'pull'; b.hard = true; b.until = t + 60 + 30 * this.rand(); return;
    }
    // (teams) chasing a break with none of its team in it
    if (this.mode === 'teams' && b.role === 'domestique' && b.wbal > 0.5 * b.wPrime) {
      const gap = this._breakGap();
      const inIt = this.bots.some((x) => x.state === 'break' && x.team === b.team);
      // ([home, 14 Dec] on a tour: a break with a threat to the overall (within a minute) is chased at once; one with
      //  nobody within 3 minutes is let go further)
      let goM = RACE.breakGoM;
      if (this.gcGap) {
        const gaps = this.bots.filter((x) => x.state === 'break' && x.finishT == null).map((x) => this.gcGap[x.id] ?? 0);
        if (gaps.some((g) => g < 60)) goM = RACE.breakGoM / 2; else if (gaps.length && gaps.every((g) => g > 180)) goM = RACE.breakGoM * 4;
      }
      if (gap > goM && !inIt && this.bots.filter((x) => x.team === b.team && x.state === 'chase').length < 2) {
        b.state = 'chase'; b.until = t + 90 + 60 * this.rand();
        if (!this._chasing?.has(b.team)) { (this._chasing ||= new Set()).add(b.team); this._event('chase', `${this.field.teams[b.team]?.name || 'A team'} chase`); }
        return;
      }
      // pacing for its leader: one on the front at a time, the leader in the group behind it
      const leader = this._leaderOf(b.team);
      const onDuty = this.bots.some((x) => x.team === b.team && x.state === 'pull');
      if (leader && !onDuty && b.s - leader.s > -5 && b.s - leader.s < 25 && frac > 0.02) { b.state = 'pull'; b.until = t + 60 + 60 * this.rand(); return; }
    }
    // attacks on a climb: the climbers and the leaders, with something left
    const ga = (this.gradeAt(b.s + 100) + this.gradeAt(b.s + 200) + this.gradeAt(b.s + 300)) / 3;
    const climber = b.climber > 0.6 || b.role === 'leader' || (this.mode === 'ffa' && b.aggression > 0.5);
    const attacking = this.bots.filter((x) => x.state === 'attack').length;
    const quiet = t - (this._lastAttack ?? -1e9) > RACE.attackGapS;
    // ([home, 14 Dec] on a tour: a leader behind on time goes sooner)
    const behind = this.gcGap && b.role === 'leader' && (this.gcGap[b.id] ?? 0) > 20 ? 1.6 : 1;
    if (ga >= RACE.climbPct && climber && quiet && attacking < RACE.maxAttacks && b.wbal > 0.6 * b.wPrime && this.rand() < (0.004 + 0.012 * b.climber) * behind) {
      b.state = 'attack'; b.until = t + 20 + 25 * this.rand(); b.cool = b.until + 90; this._lastAttack = t;
      this._event('attack', `${b.name} attacks on the climb`);
      return;
    }
    // (free-for-all) the odd attack on the flat in the middle of the race
    if (this.mode === 'ffa' && frac > 0.3 && frac < 0.85 && quiet && attacking < RACE.maxAttacks && b.wbal > 0.7 * b.wPrime && this.rand() < 0.002 * b.aggression) {
      b.state = 'attack'; b.until = t + 12 + 10 * this.rand(); b.cool = b.until + 150; this._lastAttack = t;
      this._event('attack', `${b.name} attacks`);
    }
  }

  /** Race order: finished riders by time, then the rest by how far along. Each { …rider, place, gapS }. */
  standings() {
    const done = this.riders.filter((r) => r.finishT != null).sort((a, b) => a.finishT - b.finishT);
    const on = this.riders.filter((r) => r.finishT == null).sort((a, b) => b.s - a.s);
    const list = [...done, ...on];
    const lead = list[0], T = this.raceT, vRef = Math.max(4, T > 5 ? (Math.min(this.leaderS, this.finishM) - this.startLineM) / (lead.finishT ?? T) : 8);
    // the time gap to the leader: finished, the times' difference; still riding, how long the leader took (or would take)
    // over the distance between them, at the race's pace so far
    const gapOf = (r) => (r.finishT != null ? r.finishT - lead.finishT : lead.finishT != null ? T - lead.finishT + Math.max(0, this.finishM - r.s) / vRef : (lead.s - r.s) / vRef);
    return list.map((r, i) => ({ id: r.id, name: r.name, team: r.team, role: r.role, isUser: !!r.isUser, s: r.s, v: r.v, x: r.x, finishT: r.finishT, place: i + 1, gapS: gapOf(r) }));
  }

  /**
   * The placings: finished riders by time; the others with a time projected at their average speed so far (`projected`);
   * the user's place (null when the user hasn't finished: a DNF). Teams: by the sum of each team's best three places.
   */
  result() {
    const T = this.raceT, rows = this.riders.map((r) => {
      let time = r.finishT, projected = false;
      if (time == null) {
        const ridden = Math.max(1, r.s - this.startLineM), v = T > 1 ? Math.max(3, ridden / T) : Math.max(3, r.v);
        time = T + Math.max(0, this.finishM - r.s) / v; projected = true;
      }
      return { id: r.id, name: r.name, team: r.team, isUser: !!r.isUser, time, projected };
    }).sort((a, b) => a.time - b.time);
    rows.forEach((r, i) => { r.place = i + 1; r.gapS = r.time - rows[0].time; });
    const me = rows.find((r) => r.isUser);
    const teams = this.field.teams.map((t) => {
      const places = rows.filter((r) => r.team === t.id).map((r) => r.place).slice(0, 3);
      return { id: t.id, name: t.name, css: t.css, points: places.reduce((a, b) => a + b, 0) + (3 - places.length) * rows.length };
    }).sort((a, b) => a.points - b.points);
    // ([home, 14 Dec] riding as a domestique: your leader's place too)
    const lead = this.user.role === 'domestique' ? rows.find((r) => r.id === this.field.teams[0]?.leader) : null;
    return { place: me && !me.projected ? me.place : null, field: rows.length, rows, teams, mode: this.mode, difficulty: this.difficulty, finishM: this.finishM - this.startLineM,
      role: this.user.role, leaderPlace: lead ? lead.place : null, leaderName: lead ? lead.name : null };
  }
}
