// A sunken lane: a road worn deep between two earth banks (a Flemish or Norman "holle weg", a Devon lane, a loess road). Shapes the ground itself, so grass, trees and people stand on it. [flanders treatment, 24 Dec 2026]
//
//   scene "sunkLanes": [{ "fromM", "toM", "leftM": height of the left bank, "rightM": of the right one, "startM": where the bank begins off the road's middle, 4.4, "slope": metres up for each metre out, .95,
//     "topM": how far out its top stays level, 13, "backM": where it has come back to the land, 34, "easeM": metres along the road at each end over which it rises, 70, "wave": 0–1, how uneven it is, .5 }]
//   const at = sunkLanes(list)      at(s, side (−1 left, 1 right), d, road, h) → the ground's height there: never lower than h        pure
const st = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function sunkLanes(list) {
  const D = (list || []).filter((q) => q.pitM > 0 && q.toM > q.fromM), pit = !D.length ? null : (s, side, d, road, h) => { for (const q of D) { const a = q.startM ?? 7.4; if (s <= q.fromM || s >= q.toM || d <= a || (q.side === 'left' ? -1 : 1) !== (side < 0 ? -1 : 1)) continue; const k = Math.min(1, (d - a) / 1.4, (s - q.fromM) / 2, (q.toM - s) / 2, q.outM ? Math.max(0, 1 - (d - q.outM) / 8) : 1); h += (Math.min(h, road + .65 - q.pitM) - h) * k; } return h; };      // ([santorini treatment] pitM: the ground beside the road dug away that deep, close up to it, for things that stand on a floor of their own: an excavation; [sacalobra treatment] outM: only so far out, eased away over the next 8 m)
  const L = (list || []).filter((q) => q.toM > q.fromM && ((q.leftM || 0) > 0 || (q.rightM || 0) > 0)); if (!L.length) return pit;
  return (s, side, d, road, h) => {
    let out = h;
    for (const q of L) {
      if (s <= q.fromM || s >= q.toM || d >= (q.backM ?? 34)) continue; const e = q.easeM ?? 70, H0 = (side < 0 ? q.leftM : q.rightM) || 0, start = q.startM ?? 4.4; if (!H0 || d <= start) continue;
      const w = q.wave ?? .5, u = s + side * 137, n = Math.sin(u / 17.3 + Math.sin(u / 41) * 1.7) * .6 + Math.sin(u / 6.1 + 2) * .4, H = H0 * (1 + .16 * w * n) * st(0, e, s - q.fromM) * st(0, e, q.toM - s);
      const x = (d - start - .35 * w * (n * .5 + .5)) * (q.slope ?? .95) / Math.max(.2, H0), rise = x <= 0 ? 0 : x < 1.35 ? 1 - (1 - x / 1.35) ** 2.1 : 1, y = road + .35 * st(0, 1.2, d - start) + H * rise * st(0, 1.1, d - start) * (1 - st(q.topM ?? 13, q.backM ?? 34, d));
      out = Math.max(out, y * st(start, start + .3, d) + out * (1 - st(start, start + .3, d)));
    }
    return pit ? pit(s, side, d, road, out) : out;
  };
}
