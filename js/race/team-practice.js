// [1.6.0] Team Practice (owner: "a mode which can be added to routes: Team Practice; speed is average of the team's watt
// output. Allow taking turns leading so others can draft, user can dictate the strategy and when to call for changes to
// lead. Can also race against one other practice team." — you + 3 bots in your team's colours; their watts a target you
// set; the team's speed from everyone's watts averaged, yours included; easier for you in the line (the race's draft),
// full on the front; your calls Swap, Harder, Easier; a tired leader asks to swap; a rival team side by side, first
// across the line wins). Pure (no DOM, no three.js): js/app/practice-ui.js steps it with the session's clock and draws it.
//
//   const tp = new TeamPractice({ ftp, pct, mates: [{ id, name, kit }…], rival: { name, mates } | null, finishM, gradeAt, params, seed })
//   tp.step(dt, { s, power, pedalling })  your ridden metres and power, after the session's step
//   tp.teamW                     the team's power (everyone's watts averaged) → the session's speed (js/session.js teamPowerW)
//   tp.userDraft                 your CdA cut: none on the front, the race's draft on a wheel (js/race/draft.js)
//   tp.call('swap' | 'harder' | 'easier') → a line to show
//   tp.riders()                  the bots for the world: [{ id, s, x, v, power, cadence, kit, name, team }]
//   tp.takeEvents()              [{ kind: 'ask' | 'swap' | 'target' | 'finish', text }]
import { stepSpeed, DEFAULTS } from '../physics.js';
import { draftCut, DRAFT } from './draft.js';
import { seeded } from './field.js';

export const PRACTICE = {
  size: 4,                 // you + 3
  spacingM: 2.05,          // a wheel's length plus a little: centre to centre in the line
  swapS: 7,                // a swap: the leader swings out and drifts to the back over this long
  swingX: 0.95,            // …this far out of the line
  pullS: [45, 80],         // a bot's pull before it tires (random in this range; shorter at a higher target)
  askEveryS: 15,           // a tired leader asks again this often
  fadePerS: 0.006,         // …and its watts fade this share a second past its pull
  fadeMax: 0.3,
  leadBoost: 1.08,         // a bot on the front rides this × the target; one in the line this ×
  lineEase: 0.97,
  stepPct: 0.05,           // Harder / Easier: the target ± this share of your FTP
  pctRange: [0.5, 1.3],
  teamCut: 0.2,            // a paceline's average CdA cut (the front rider's none, the line's ~0.3): the team's speed
  rivalX: -1.6,            // the rival team's line, this far to your left
  rivalPct: [0.96, 1.04],  // the rival's target: yours × this (fixed per practice: seeded)
  rivalPullS: [40, 60],
};

const rnd = (r, [a, b]) => a + (b - a) * r();

export class TeamPractice {
  constructor({ ftp = 200, pct = 0.9, mates = [], rival = null, finishM = Infinity, gradeAt = () => 0, params = {}, seed = 1 } = {}) {
    this.ftp = ftp; this.pct = pct; this.finishM = finishM; this.gradeAt = gradeAt; this.params = { ...DEFAULTS, ...params };
    this.r = seeded(seed);
    this.t = 0; this.events = [];
    // the line, front first: a teammate leads, you on its wheel
    const bots = mates.slice(0, PRACTICE.size - 1).map((m, i) => ({ ...m, id: m.id ?? `mate${i}`, isUser: false, pulled: 0, pullS: rnd(this.r, PRACTICE.pullS), asked: -1e9, fade: 0, power: 0, cad: 88 }));
    this.members = [bots[0], { id: 'you', name: 'You', isUser: true }, ...bots.slice(1)].filter(Boolean);
    this.order = this.members.map((m) => m.id);
    for (const m of this.members) { m.off = this.order.indexOf(m.id) * PRACTICE.spacingM; m.x = 0; m.swapT = null; }
    this.teamW = 0; this.userDraft = 0; this.userPower = 0;
    this.rival = rival ? this._rivalTeam(rival) : null;
    this.finishT = null;
  }

  get leader() { return this.members.find((m) => m.id === this.order[0]); }
  get userIndex() { return this.order.indexOf('you'); }
  get targetW() { return this.ftp * this.pct; }

  /** One step. s: your ridden metres; power: your watts; pedalling: whether you are. */
  step(dt, { s = 0, power = 0, pedalling = true } = {}) {
    this.t += dt;
    this.userS = s; this.userPower = power;
    const lead = this.leader;
    // the bots' watts: the front one a bit over the target (fading once its pull is long), the line a bit under
    for (const m of this.members) {
      if (m.isUser) continue;
      const front = m === lead;
      if (front) {
        m.pulled += dt;
        if (m.pulled > m.pullS) m.fade = Math.min(PRACTICE.fadeMax, m.fade + PRACTICE.fadePerS * dt);
        if (m.pulled > m.pullS && this.t - m.asked > PRACTICE.askEveryS) { m.asked = this.t; this._ev('ask', `${m.name} is tiring on the front — call Swap`); }
      } else m.fade = Math.max(0, m.fade - 0.01 * dt);
      m.power = this.targetW * (front ? PRACTICE.leadBoost : PRACTICE.lineEase) * (1 - m.fade);
    }
    // the team's power: everyone's watts averaged (yours as you ride them); no team without you pedalling
    const ws = this.members.map((m) => (m.isUser ? power : m.power));
    this.teamW = pedalling ? ws.reduce((a, b) => a + b, 0) / ws.length : 0;
    // the line's places eased toward the order (a swap: the old leader out to the side, drifting back)
    for (const m of this.members) {
      const want = this.order.indexOf(m.id) * PRACTICE.spacingM;
      m.off += (want - m.off) * Math.min(1, dt / (m.swapT != null ? PRACTICE.swapS * 0.45 : 1.2));
      if (m.swapT != null) {
        m.swapT += dt;
        const k = m.swapT / PRACTICE.swapS;
        m.x = PRACTICE.swingX * Math.sin(Math.min(1, k) * Math.PI);
        if (k >= 1) { m.swapT = null; m.x = 0; }
      }
    }
    // your draft: the wheel ahead in the line (none on the front)
    const me = this.members.find((m) => m.isUser), ahead = this.members.filter((m) => m.off < me.off - 0.1);
    this.userDraft = ahead.length ? Math.max(...ahead.map((o) => draftCut(me.off - o.off - DRAFT.bikeM, o.x - me.x))) : 0;
    this._stepRival(dt);
    if (this.finishT == null && s >= this.finishM) {
      this.finishT = this.t;
      const rv = this.rival;
      if (!rv) this._ev('finish', 'Practice done');
      else if (rv.finishT != null) this._ev('finish', `${rv.name} won by ${(this.t - rv.finishT).toFixed(1)} s`);
      else this._ev('finish', `Your team won — ${Math.max(0, Math.round(this.finishM - rv.s))} m ahead of ${rv.name}`);
    }
  }

  /** Your call: 'swap' (the front pulls off: the next comes through), 'harder' / 'easier' (the target ± 5 % of your FTP). */
  call(kind) {
    if (kind === 'swap') {
      const was = this.leader;
      this.order.push(this.order.shift());
      was.swapT = 0; was.pulled = 0; was.asked = -1e9; was.pullS = rnd(this.r, PRACTICE.pullS) * (0.9 / Math.max(0.6, this.pct));
      const now = this.leader;
      const t = now.isUser ? 'Swap — you\'re on the front' : `Swap — ${now.name} comes through${this.userIndex === 1 ? ', you\'re on the wheel' : ''}`;
      this._ev('swap', t);
      return t;
    }
    if (kind === 'harder' || kind === 'easier') {
      const d = kind === 'harder' ? PRACTICE.stepPct : -PRACTICE.stepPct;
      this.pct = Math.min(PRACTICE.pctRange[1], Math.max(PRACTICE.pctRange[0], Math.round((this.pct + d) * 100) / 100));
      const t = `Team target ${Math.round(this.targetW)} W (${Math.round(this.pct * 100)} % of FTP)`;
      this._ev('target', t);
      return t;
    }
    return null;
  }

  /** The team's riders for the world and the minimap (yours not among them): s from your ridden metres. */
  riders() {
    const me = this.members.find((m) => m.isUser), out = [];
    for (const m of this.members) {
      if (m.isUser) continue;
      out.push({ id: m.id, s: this.userS + (me.off - m.off), x: m.x, power: m.power, cadence: m.cad, kit: m.kit || null, name: m.name, team: 'us', lead: m === this.leader });
    }
    if (this.rival) for (const m of this.rival.members) out.push({ id: m.id, s: this.rival.s - m.off, x: PRACTICE.rivalX + m.x, power: m.power, cadence: 88, kit: m.kit || null, name: m.name, team: 'rival', v: this.rival.v });
    return out;
  }

  /** The gap to the rival team (m: + you ahead), or null. */
  get rivalGapM() { return this.rival ? (this.userS + (this.members.find((m) => m.isUser).off - Math.min(...this.members.map((m) => m.off)))) - this.rival.s : null; }

  takeEvents() { const e = this.events; this.events = []; return e; }
  _ev(kind, text) { this.events.push({ kind, text, t: this.t }); }

  // ---------- the rival team: their own line, their own watts, their own rotation ----------
  _rivalTeam({ name = 'Rivals', mates = [] }) {
    const k = rnd(this.r, PRACTICE.rivalPct);
    const members = mates.slice(0, PRACTICE.size).map((m, i) => ({ ...m, id: m.id ?? `rival${i}`, off: i * PRACTICE.spacingM, x: 0, swapT: null, power: 0 }));
    return { name, k, members, order: members.map((m) => m.id), s: 0, v: 0, pull: 0, pullS: rnd(this.r, PRACTICE.rivalPullS), finishT: null };
  }
  _stepRival(dt) {
    const R = this.rival;
    if (!R) return;
    const target = this.targetW * R.k;
    for (const m of R.members) m.power = target * (m.id === R.order[0] ? PRACTICE.leadBoost : PRACTICE.lineEase);
    const avg = R.members.reduce((a, m) => a + m.power, 0) / Math.max(1, R.members.length);
    // (they start when you do: your first metres)
    if (this.userS > 0 || R.s > 0) {
      R.v = stepSpeed(R.v, avg, this.gradeAt(R.s), dt, { ...this.params, cda: (this.params.cda ?? 0.32) * (1 - PRACTICE.teamCut) });
      R.s += R.v * dt;
    }
    R.pull += dt;
    if (R.pull > R.pullS) { const was = R.members.find((m) => m.id === R.order[0]); R.order.push(R.order.shift()); was.swapT = 0; R.pull = 0; R.pullS = rnd(this.r, PRACTICE.rivalPullS); }
    for (const m of R.members) {
      const want = R.order.indexOf(m.id) * PRACTICE.spacingM;
      m.off += (want - m.off) * Math.min(1, dt / (m.swapT != null ? PRACTICE.swapS * 0.45 : 1.2));
      if (m.swapT != null) { m.swapT += dt; const k = m.swapT / PRACTICE.swapS; m.x = -PRACTICE.swingX * Math.sin(Math.min(1, k) * Math.PI); if (k >= 1) { m.swapT = null; m.x = 0; } }
    }
    if (R.finishT == null && R.s >= this.finishM) {
      R.finishT = this.t;
      if (this.finishT == null) this._ev('rival-finish', `${R.name} are across the line`);
    }
  }
}
