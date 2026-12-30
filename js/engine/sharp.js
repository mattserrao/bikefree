// A sharper picture on routes that draw fast: 100 % means 1920 × 1080's pixels at the most (tiers.js), which a laptop's own screen has twice over; a light route can draw more of them. [fidelity budget, 30 Dec 2026]
//
//   ENGINE_ROUTES[id].sharp: 1.3      so many times 100 %'s pixels, never more than the screen's own. High only, not on phones, not with the battery saver, and only while the resolution stands at 100 %: a resolution the rider chose is his.
//   sharpRatio(base, dpr, k) → the pixel ratio to draw at        pure
//   const G = new SharpGuard(k)      G.k: what holds now · G.step(dt, on, frameS) → true when it was let go: the frames came too slowly for GUARD_S seconds on end (a warm laptop runs slower than a cool one), and for the rest of the ride 100 % is 100 % again        pure

const GUARD_S = 4, LATE = 1.12;
export const sharpRatio = (base, dpr, k) => (k > 1 ? Math.max(base, Math.min(dpr || 1, base * Math.sqrt(k))) : base);
export class SharpGuard {
  constructor(k = 1) { this.k = k > 1 ? k : 1; this.avg = 0; this.slow = 0; }
  /** dt: seconds since the last frame; on: whether the sharper picture is being drawn; frameS: the time a frame is meant to take (1/60, or a cap the rider set) */
  step(dt, on, frameS = 1 / 60) {
    if (this.k === 1 || !on || !(dt > 0) || dt > .25) { this.slow = 0; return false; }      // (a stall says nothing)
    this.avg = this.avg ? this.avg * .95 + dt * .05 : dt; this.slow = this.avg > frameS * LATE ? this.slow + dt : 0;
    if (this.slow < GUARD_S) return false; this.k = 1; return true;
  }
}
