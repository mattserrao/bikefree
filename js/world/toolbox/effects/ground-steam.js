// Hot ground that steams beside a road: vents that breathe all day, and one that blows when the rider comes. [hellsgate treatment, 25 Dec 2026]
//
//   scene "groundSteam": { "vents": [{ "atM", "side": "left" | "right", "lat": m from the road's middle, "highM": 14, "wideM": how broad its puffs grow, 5, "thick": 0–1, .6, "puffs": 9, "upM": 0, over the ground there: off a canal's water [eriecanal treatment] }], "bursts": [{ "atM", "side", "lat", "highM": 70, "wideM": 13, "fromM", "toM": it blows while the rider is between these metres, "puffs": 110 }],
//     "windDeg": where the wind carries it (compass), 60; "sunDeg": [height, compass] of the sun; "color": "#ffffff" }
//   const G = new GroundSteam(parent, cfg, { frameAt, heightAt, where: (camera position) → the rider's metre or null, low })      G.tick(dt, camera) · G.light(sun, sky) · G.dispose()
// One draw for all vents and one for each burst, none out of sight. Silent. Whether a burst blows follows from where the rider is, so it is there at any speed.
import { SoftPuffs } from './soft-puffs.js';

const rad = Math.PI / 180;
/** a burst's strength for its puff number q of n: strong pulses with short breaths between        pure */
export const pulse = (u) => .55 + .45 * Math.max(0, Math.sin(u * 6.283 * 3)) ** .6;

export class GroundSteam {
  constructor(parent, cfg, { frameAt, heightAt, where, low = false }) {
    this.where = where; const w = (cfg.windDeg ?? 60) * rad, wind = (m) => [Math.sin(w) * m, -Math.cos(w) * m], [el, az] = cfg.sunDeg || [14, 88], sun = [Math.cos(el * rad) * Math.sin(az * rad), Math.sin(el * rad), -Math.cos(el * rad) * Math.cos(az * rad)], spot = (v) => { const f = frameAt(v.atM), l = (v.side === 'left' ? -1 : 1) * v.lat, x = f.x - f.fz * l, z = f.z + f.fx * l; return [x, heightAt(x, z) + .1 + (v.upM || 0), z]; };
    const V = cfg.vents || [], per = (v) => Math.max(3, Math.round((v.puffs ?? 9) * (low ? .6 : 1))), n = V.reduce((s, v) => s + per(v), 0); this.spots = V.map(spot); this.color = cfg.color || '#ffffff';
    if (n) { const P = this.vents = new SoftPuffs({ max: n, color: this.color, life: 9, wind: wind(15), alpha: .74, farM: 1700, periodic: true, name: 'Ground steam' }); P.sun(...sun); let i = 0; V.forEach((v, q) => { const [x, y, z] = this.spots[q], m = per(v); for (let k = 0; k < m; k++) { const a = i * 2.4, r = (v.wideM ?? 5) * .55 * ((i * .618) % 1); P.set(i++, x + Math.cos(a) * r, y, z + Math.sin(a) * r, (k + .37 * ((q * .618) % 1)) / m, (v.highM ?? 14) * (.35 + .65 * ((i * .381) % 1)), (v.wideM ?? 5) * (.75 + .5 * ((i * .271) % 1)), v.thick ?? .6); } }); P.commit(n); parent.add(P.mesh); }
    this.bursts = (cfg.bursts || []).map((b) => { const m = Math.round((b.puffs ?? 110) * (low ? .5 : 1)), P = new SoftPuffs({ max: m, color: this.color, life: 6.5, wind: wind(26), alpha: .95, farM: 2400, periodic: true, name: 'Steam burst' }), [x, y, z] = spot(b); P.sun(...sun); for (let k = 0; k < m; k++) { const jet = k % 4 === 0, low_ = k % 4 === 2, u = k / m, a = k * 2.4, r = (b.wideM ?? 13) * .10 * ((k * .618) % 1); P.set(k, x + Math.cos(a) * r, y, z + Math.sin(a) * r, u, (b.highM ?? 70) * (low_ ? .08 + .22 * ((k * .381) % 1) : jet ? .45 + .3 * ((k * .381) % 1) : .5 + .5 * pulse(u) * (.7 + .4 * ((k * .381) % 1))), (b.wideM ?? 13) * (low_ ? .62 : jet ? .46 : .85 + .55 * ((k * .271) % 1)), jet ? 1 : .55 + .45 * pulse(u)); } P.commit(m); P.span(1e9, 1e9); parent.add(P.mesh); return { b, P, x, z, on: false }; });
  }
  tick(dt, camera) {
    const c = camera?.position; if (!c) return; if (this.vents) { this.vents.time += dt; this.vents.mesh.visible = this.spots.some(([x, , z]) => (x - c.x) ** 2 + (z - c.z) ** 2 < 1500 ** 2); } if (!this.bursts.length) return; const s = this.where?.(c);
    for (const q of this.bursts) {
      q.P.time += dt; const near = (q.x - c.x) ** 2 + (q.z - c.z) ** 2 < 2200 ** 2, on = s != null && s >= q.b.fromM && s <= q.b.toM; q.P.mesh.visible = near;
      if (on && !q.on) q.P.span(q.P.time - Math.min(7, (s - q.b.fromM) / 4), 1e9); else if (!on && q.on) q.P.span(q.P.U.uSpan.value.x, q.P.time); q.on = on;
    }
  }
  light(sun, sky) { this.vents?.light(sun, sky); for (const q of this.bursts) q.P.light(sun, sky); }
  dispose() { this.vents?.dispose(); for (const q of this.bursts) q.P.dispose(); }
}
