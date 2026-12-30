// The riders who share the road when no race is on (a scene's "company": how many). [small updates, 29 Dec 2026] (owner: a "mix of
// both": they had all copied your speed, so nobody was ever caught or got away.) Of every three one or two stay round you, as before,
// drifting a few metres; the others ride their own steady power, a share of your FTP, up and down the hills at the speed it gives. You catch
// them or they pass you. One who is far enough ahead, or behind, to be out of sight comes back from the other side. Only arithmetic here: drawn by race-riders.js.

import { cadenceFor, styleOf } from '../core/pedal.js';

export const COMPANY = {
  own: [0, .62, .9, 0, .97, .54, 0],   // each one's share of your FTP (0: stays with you)
  aheadM: 260, behindM: 45,            // out of sight: gone from here…
  passX: -.95, sideX: 1.2,             // the lines, metres right of yours: those passing you, those you pass
  midX: [-.3, .55],                    // those who stay with you keep between the two
  clearM: 14,                          // room for a change of line
  followM: 4,                          // nobody rides through the one in front on the same line
};
const GAP = [11, 15, 20, -8, 27, -13, 33], X = [-.15, .75, -.62, -.55, .95, .3, -.3], HUE = [205, 115, 330, 255, 30, 160, 0], LIGHT = [1, .9, .95, 1, 1.1, .95, .7];
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

export class Company {
  constructor(n, s, kitOf = () => null) {
    this.t = 0; this.v = 0; this.s = s;
    this.list = Array.from({ length: n }, (_, i) => ({ id: `company-${i}`, gap: GAP[i % 7], x: X[i % 7], hue: HUE[i % 7], light: LIGHT[i % 7], w: .05 + .013 * i, a: i * 2.1, kit: kitOf(i), share: COMPANY.own[i % 7], at: GAP[i % 7], v: 0, x1: COMPANY.own[i % 7] > .75 ? COMPANY.passX : COMPANY.sideX }));
    for (const r of this.list) { r.to = r.x1; r.go = 0; }
    this.near = this.list.filter((r) => !r.share).sort((a, b) => a.gap - b.gap);
    this.own = this.list.filter((r) => r.share);
  }

  /** One frame. s: your metre of the route; running: the ride's clock runs; gradeAt(m): the road's grade (%); push(v, watts, grade, dt): a bike's next speed (js/physics.js stepSpeed); backM: how far a glance draws the camera back. → the riders to draw */
  step(dt, { s, total, closed = false, ftp = 200, running = true, gradeAt = () => 0, push = (v) => v, backM = 0 }) {
    let d = s - this.s; if (closed) { if (d > total / 2) d -= total; if (d < -total / 2) d += total; }
    this.s = s; this.t += dt; const jump = Math.abs(d) >= 40; if (dt > 0 && !jump) this.v += (Math.max(0, d / dt) - this.v) * Math.min(1, dt * 2);
    const t = this.t, wrap = (p) => (closed ? ((p % total) + total) % total : p);
    // with you ([pittsburgh, third polish] the bunch breathes: it draws out and closes up over a couple of minutes, nobody rides through anybody)
    const wide = 1 + .3 * Math.sin(t * .047 + 1) + .14 * Math.sin(t * .019); let far = -1e9;
    for (const r of this.near) {
      const g = r.gap * (r.gap > 0 ? wide : .85 + .15 * wide) + 1.9 * Math.sin(t * r.w + r.a) + 1.3 * Math.sin(t * r.w * .37 + r.a * 2.3);
      r.at = far = Math.max(g, r.gap > 0 ? 6.5 : -1e9, far + 2.6); r.v = this.v;
      r.x1 = clamp(r.x + .22 * Math.sin(t * r.w * .8 + r.a * 3) + .1 * Math.sin(t * .23 + r.a), ...COMPANY.midX);
    }
    // at their own pace (they wait with you while the ride is paused, and at the start)
    const h = Math.min(dt, .25);
    for (const r of this.own) {
      if (running && h > 0) {
        r.v = Math.max(1.5, push(Math.max(r.v, 1.5), r.share * ftp, gradeAt(wrap(s + r.at)), h));
        let go = r.v; for (const q of this.own) if (q !== r && (Math.abs(q.x1 - r.x1) < .8 || q.to === r.to) && q.at > r.at && q.at - r.at < COMPANY.followM) go = Math.max(0, Math.min(go, q.go - (COMPANY.followM - q.at + r.at) * .3));   // (held behind him, and back to the gap)
        r.go = go; r.at += go * h - (jump ? 0 : d) * (dt > 0 ? h / dt : 0);
        const back = r.at > COMPANY.aheadM && r.v > this.v ? -COMPANY.behindM - backM : r.at < -COMPANY.behindM - backM && r.v < this.v ? COMPANY.aheadM : null;
        if (back != null && this.own.every((q) => q === r || Math.abs(q.at - back) > 8)) { r.at = back; r.to = r.x1 = back < 0 ? COMPANY.passX : COMPANY.sideX; }   // (two never come back at once; out of sight, so straight onto the line)
      }
      // the line: out to pass you, in to be passed; a change begins with nobody near and is then carried through
      const to = (r.at < 0) === (r.v > this.v) ? (r.at < 0 ? COMPANY.passX : COMPANY.sideX) : r.to;
      if (to !== r.to && running && Math.abs(r.at) > COMPANY.clearM && this.list.every((q) => q === r || Math.abs(q.at - r.at) > COMPANY.clearM)) r.to = to;
      r.x1 += clamp(r.to - r.x1, -.5 * h, .5 * h);
    }
    const out = [];
    for (const r of this.list) {
      const p = s + r.at - (r.share || r.gap > 0 ? 0 : backM * 1.3); if (r.share && !closed && (p < 0 || p > total)) continue;   // (before the start, past the end: nobody)
      const v = !r.share ? r.v : running ? r.go : 0, g = gradeAt(closed ? wrap(p) : clamp(p, 0, total)) || 0, pw = v > 8 && g < -4 ? 0 : r.share ? r.share * ftp : 210 + Math.max(0, g) * 6;   // (down a steep hill they let it roll)
      out.push({ id: r.id, pos: closed ? wrap(p) : clamp(p, 0, total), x: r.x1, speed: v, cadence: v > 1 ? cadenceFor(r.style ||= styleOf(r.id), { v, grade: g, share: pw / (r.share ? ftp : 270) }) : 0, grade: g, power: pw, ftp: r.share ? ftp : 270, hue: r.hue, light: r.light, kit: r.kit });
    }
    return out;
  }
}
