// What the hall and the commentators do, from how the ride is going. Pure: no sound, no DOM; js/app/hall-sound-ui.js plays what it asks for.
// Everything said has to be true at that moment, and no line is said twice in a ride. [hour sound, 30 Dec 2026]
//
//   const d = new Director({ pack, script, random })   pack: js/hall-sound/velodrome.js; script: commentary.js's SCRIPT, or null (no commentators)
//   d.atLine() → actions                                waiting for GO
//   d.update({ t, s, v, watts, gapM, moving }) → actions   t: seconds into the hour, s: the lap's metres, v: m/s, gapM: + ahead of your best | null
//     { heat, over }  { play, pan, slide, gain, delay, late }  { say: [names], why }  { number: 10…1, delay }  { cheer: true }  { end: true }
export const TREND = { fastS: 15, slowS: 120, up: 1.08, down: .91, holdS: 7, fromS: 60 };
export const TALK = { everyS: 30, gapS: 55, steadyS: 150, levelS: 3 };
const ease = (now, want, dt, s) => now + (want - now) * (1 - Math.exp(-dt / s));

export class Director {
  constructor({ pack, script = null, random = Math.random }) {
    this.p = pack; this.script = script; this.random = random; this.said = new Set(); this.heard = []; this.turn = {}; this.t = -1; this.heat = 1; this.boost = 0;
    this.fast = this.slow = null; this.trend = 'steady'; this.since = 0; this.busyTo = 0; this.lastTalk = 0; this.lastSteady = 0; this.last = {}; this.done = new Set(); this.lap = 0; this.zone = null; this.chase = 0; this.gaps = []; this.queue = [];
  }
  /** Speech of about this length: lets the next wait for it. */
  spoke(seconds) { this.busyTo = this.t + seconds; }

  _pick(kind) { const L = this.p.MOMENTS[kind], i = this.turn[kind] = ((this.turn[kind] ?? -1) + 1) % L.length; return L[i]; }
  _once(id, at) { if (this.t < at || this.t > at + 20 || this.done.has(id)) return false; this.done.add(id); return true; }
  _cool(id, s) { if (this.t - (this.last[id] ?? -1e9) < s) return false; this.last[id] = this.t; return true; }
  /** The names that have not been said yet; none if the first one has. */
  _fresh(names) { if (!this.script) return null; const L = names.filter((n) => this.script[n] && !this.said.has(n)); return L.length && L[0] === names[0] ? L : null; }
  _say(out, names, why) { const L = this._fresh(names); if (!L) return false; L.forEach((n) => this.said.add(n)); out.push({ say: L, why }); this.lastTalk = this.t; this.busyTo = this.t + L.reduce((a, n) => a + this.script[n].text.length / 15 + .3, 0); return true; }
  _talk(k) { return Object.keys(this.script || {}).filter((n) => n.startsWith(`${k}-`)); }
  _chant() {
    const warm = this.p.CHANTS.filter((c) => c.min <= this.heat + .05), left = warm.filter((c) => !this.heard.includes(c.id)), L = left.length ? left : warm;
    if (!left.length) this.heard = this.heard.slice(-3);
    const c = L[Math.floor(this.random() * L.length)]; this.heard.push(c.id); return c.id;
  }

  atLine() { const out = []; if (!this.done.has('line')) { this.done.add('line'); out.push({ heat: .55, over: 3 }); const L = this._talk('open').slice(0, 4); if (this.script && L.length) { L.forEach((n) => this.said.add(n)); out.push({ say: L, why: 'line' }); } } return out; }

  update({ t, s, v = 0, watts = 0, gapM = null, moving = true }) {
    const out = [], dt = this.t < 0 ? 0 : t - this.t, first = this.t < 0; this.t = t;
    if (dt < 0 || dt > 20) { this.gaps = []; this.fast = this.slow = null; this.busyTo = Math.min(this.busyTo, t); this.zone = null; }   // (the test bench jumps)
    const step = Math.min(1, Math.max(0, dt)), P = this.p, zone = P.zoneAt(s), entered = zone !== this.zone, was = this.zone; this.zone = zone;
    if (first && t < 5) out.push({ play: this._pick('go'), gain: 1.1 });
    // how you ride: the last quarter minute against the last two
    if (moving) { this.fast = this.fast == null ? watts : ease(this.fast, watts, step, TREND.fastS); this.slow = this.slow == null ? watts : ease(this.slow, watts, step, TREND.slowS); this.still = 0; } else this.still = (this.still || 0) + step;
    const k = this.slow > 20 ? this.fast / this.slow : 1, now = t < TREND.fromS || !moving ? 'steady' : k > TREND.up ? 'up' : k < TREND.down ? 'down' : 'steady';
    if (now === this.pending) this.since += step; else { this.pending = now; this.since = 0; }
    const turned = now !== this.trend && this.since >= TREND.holdS; if (turned) this.trend = now;
    this.boost = Math.max(0, this.boost - step / 25);
    const want = this.still > 4 ? .08 : Math.min(1, P.heatAt(t) + this.boost + (this.trend === 'up' ? .08 : 0));
    if (first || Math.abs(want - this.heat) > .03) { this.heat = want; out.push({ heat: want, over: this.still > 4 ? 5 : 3 }); }
    const last = t >= 3540, quiet = t >= this.busyTo && t - this.lastTalk >= (t < 60 ? 0 : TALK.gapS), gapS = gapM == null || v < 2 ? null : gapM / v;

    // the chase: your best hour coming nearer, second by second
    if (gapS != null && t > 180 && !last) {
      this.gaps.push([t, gapS]); while (this.gaps.length && t - this.gaps[0][0] > 15) this.gaps.shift(); const closing = gapS - this.gaps[0][1] > .15;
      const steps = [[-4.3, ['chase-0', 'chase-1'], -3.4], [-3.2, ['chase-2', 'chase-3'], -2.4], [-2.2, ['chase-4', 'chase-5'], -.8]], c = steps[this.chase];
      if (c && closing && gapS >= c[0] && gapS < c[2] && t >= this.busyTo - .5) { if (this._say(out, c[1], 'chase')) { this.chase++; this.boost = Math.max(this.boost, .25 + .1 * this.chase); } }
      if (this.gapWas < 0 && gapS >= 0 && closing && this._cool('goal', 240)) { out.push({ play: this._pick('goal'), gain: 1.1 }, { cheer: true }); this.boost = .5; if (this.chase >= 1) this._say(out, ['chase-6'], 'caught'); }
      else if (this.gapWas >= 0 && gapS < 0 && this._cool('miss', 300)) out.push({ play: this._pick('miss'), gain: 1 });
      this.gapWas = gapS;
    }
    // you change your pace
    if (turned && !last && this.still < 1) {
      if (now === 'up' && this._cool('attack', 100)) { out.push({ play: this._pick('attack'), gain: .95 }); this.boost = Math.max(this.boost, .25); }
      if (now === 'down' && this._cool('fade', 200)) out.push({ play: this._pick('fade'), gain: .55 + .4 * this.heat, delay: 2 });
      if (now !== 'steady') this.react = { kind: now, t };
    }
    if (this.react && t - this.react.t > 12) this.react = null;

    // set pieces, by the clock
    if (this.script && !last) {
      for (const [id, at] of [['lonely', 1801], ['legs', 2400], ['last', 3001]]) if (this._once(id, at)) this.queue.push({ id, to: at + 45 });
      this.queue = this.queue.filter((q) => t < q.to); const q = this.queue[0];
      if (q && t >= this.busyTo && (q.id !== 'legs' || this.trend === 'steady') && this._say(out, this._talk(q.id), q.id)) this.queue.shift();
      // the tunnel, once: told on the way in, in it, and out of it
      const eta = v > 3 ? P.toTunnel(s) / v : 99;
      if (t > 420 && t < 3300 && !this.queue.length) {
        if (!this.tunnel && quiet && eta < 10 && eta > 8 && this._say(out, ['tunnel-0'], 'tunnel')) this.tunnel = 1;
        else if (this.tunnel === 1 && eta < 4.2) { this.tunnel = 2; this._say(out, ['tunnel-1'], 'tunnel'); }
      }
      if (this.tunnel === 2 && was?.tunnel && !zone.tunnel) { this.tunnel = 3; this._say(out, ['tunnel-2'], 'tunnel'); }
      // how it is going: at once when you change, else every few minutes
      const reacting = this.react && t >= this.busyTo && t - this.lastTalk > TALK.everyS, kind = reacting ? this.react.kind : quiet && t > 90 && t - this.lastSteady > TALK.steadyS && this.trend === 'steady' && this.still < 1 ? 'steady' : null;
      if (kind && !(this.tunnel === 1 || this.tunnel === 2)) {
        const when = t < 1200 ? 'early' : t > 3000 ? 'late' : 'middle', half = kind !== 'up' || when !== 'middle' || (t > 1500 && t < 2100), side = gapS == null ? null : Math.abs(gapS) < TALK.levelS ? 'level' : gapS > 0 ? 'ahead' : 'behind';
        const B = side && `B-${kind}-${side}`, tail = [`A2-${kind}`, `B2-${kind}`];
        const said = (half && this._say(out, [`A-${when}-${kind}`, ...(B ? [B] : []), ...tail], 'react')) || (B && this._say(out, [B, ...tail], 'react')); this.react = null; this.lastSteady = t; if (!said && kind === 'steady') this.lastSteady = t - TALK.steadyS + 40;
      }
    }

    // the last minute
    if (last) this._final(out, { t, s, v, gapM, zone, was });

    // round the lap: chants from the party side, more of them as the hall warms; cowbells and small cheers on the way
    if (entered && was && this.still < 1 && t > 20 && t < 3575) {
      if (zone.id === 'finish') this.lap++;
      const h = this.heat;
      if (zone.id === 'west' && (h > .3 || this.lap % 3 === 1)) out.push({ play: this._chant(), gain: .45 + .7 * h, pan: -.45, slide: .35, chant: true });
      else if (zone.id === 'east' && h > .4 && (h > .7 || this.lap % 2)) out.push({ play: this._chant(), gain: .3 + .55 * h, pan: .55, slide: -.4, chant: true });
      else if ((zone.id === 'bridge' || zone.id === 'finish') && h > .25 && this.random() < .6 && this._cool('small', 40)) out.push({ play: this._pick('small'), gain: .8, pan: -.6, slide: .5 });
    }
    return out;
  }

  _final(out, { t, s, v, gapM, zone, was }) {
    const eta = v > 3 ? this.p.toTunnel(s) / v : 99, say = (n) => t < 3586 && this._say(out, [n], 'final');
    if (this._once('bell', 3540)) out.push({ play: this._pick('bell'), gain: 1, pan: .2 });
    if (this._once('f1', 3542.5)) this._say(out, ['f1'], 'final');
    if (!this.done.has('f3') && eta < 3.4 && t > 3547 && t < 3580 && t >= this.busyTo) { this.done.add('f3'); say('f3'); }
    if (this.done.has('f3') && was?.tunnel && !zone.tunnel && !this.done.has('f4')) { this.done.add('f4'); if (gapM == null || gapM <= 0) say('f5'); else if (t < 3583 && this._say(out, ['f4', ...(t < 3579 ? ['f5'] : [])], 'final')); }
    if (t > 3556 && t < 3584 && t >= this.busyTo && eta > 7 && !this.done.has('f2')) { this.done.add('f2'); say('f2'); }
    // (no tunnel in time for that: said from where you are)
    if (t > 3567 && t < 3580 && !this.done.has('f3') && !this.done.has('f4') && eta > 14 && t >= this.busyTo) { this.done.add('f4'); if (gapM == null || gapM <= 0) say('f5'); else if (this._say(out, ['f4', ...(t < 3577 ? ['f5'] : [])], 'final')) this.boost = .3; }
    // ten seconds: asked for a little ahead, so that each falls on its second
    if (t >= 3588 && t < 3592 && !this.done.has('count')) { this.done.add('count'); out.push({ play: this._pick('count'), gain: 1.3, delay: Math.max(0, 3590 - t), late: Math.max(0, t - 3590) }); if (this.script) for (let n = 10; n > 0; n--) { const d = 3600 - n - t; if (d > -.2) out.push({ number: n, delay: Math.max(0, d) }); } }
  }
  /** Sixty minutes: the hall, then the two of them. */
  over({ ahead = null } = {}) {
    if (this.done.has('over')) return []; this.done.add('over'); this.heat = 1; const L = this.script ? ['f6', 'f7', 'f8', 'f9'].filter((n) => this.script[n]) : [];
    return [{ heat: 1, over: .3 }, { play: 'finish', gain: 1.4 }, { play: 'goal2', gain: .85, delay: .35 }, ...(ahead ? [{ play: 'vuvu-goal', gain: .8, delay: 2.5 }] : []), ...(L.length ? [{ say: L, why: 'over', delay: 1.2 }] : []), { heat: .5, over: 10, delay: 12 }, { end: true, delay: 38 }];
  }
}
