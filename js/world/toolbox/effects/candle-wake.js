// The last lap's breath before a tunnel of candles: the street's lamps go down as the rider comes to its mouth, then the candles inside catch, one after another, ahead of him at his own pace. [guanajuato, second round, 28 Dec 2026]
//
//   scene "candleWake": { "atM": the mouth, "toM": how far it goes, "lap": 1 (from which lap on, the first is 0), "outM": 30 (over so many metres the lamps go down), "backM": 80 (and come up again behind the mouth), "leadM": 44 (how far ahead of him the candles burn), "low": .10 }
//   const W = new CandleWake(cfg, { terrain, frameAt, metre, endM })      W.tick(dt, camera) · W.dispose()      wakeAt(s, cfg) → { dip: 0–1 the lamps, reach: m }        pure
// The stones' own light and the flames follow WAKE (materials/kit-stone.js); the lamps follow terrain.lampDip (js/engine/world.js). Slow throughout: nothing flashes.
import { WAKE } from '../materials/kit-stone.js';

const ease = (t) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
export function wakeAt(s, { atM, toM, outM = 30, backM = 80, leadM = 44, low = .1 }) {
  const a = s - atM; if (a < -outM - 12 || s > toM) return { dip: 1, reach: 1e5 }; const down = ease((a + outM + 10) / outM), up = ease((a - 8) / backM);
  return { dip: 1 - (1 - low) * (down - up), reach: a < -outM ? 1e5 * (1 - down) : Math.max(0, a + 6) * (1 + leadM / 40) + Math.max(0, a - (toM - atM) * .5) * 9 };
}
export class CandleWake {
  constructor(cfg, o) { this.c = cfg; this.o = o; const a = o.frameAt(cfg.atM), b = o.frameAt(cfg.atM + 6); this.at = [a.x, a.z, b.x - a.x, b.z - a.z]; const l = Math.hypot(this.at[2], this.at[3]) || 1; this.at[2] /= l; this.at[3] /= l; }
  tick(dt, camera) {
    const T = this.o.terrain, c = camera?.position || camera; if (!c) return; const s = this.o.metre(c), on = s != null && (T.rideM ?? 0) >= (this.c.lap ?? 1) * this.o.endM, w = on ? wakeAt(s + 5, this.c) : { dip: 1, reach: 1e5 }; T.lampDip = w.dip; WAKE.value.set(this.at[0], this.at[1], Math.atan2(this.at[3], this.at[2]), w.reach);
  }
  dispose() { WAKE.value.w = 1e5; this.o.terrain.lampDip = 1; }
}
