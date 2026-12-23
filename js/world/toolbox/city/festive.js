// Where a town's strings of lights hang: along eaves and gables, round trees, lamps and stalls, over the streets, down the bridges' rails. [pittsburgh, 21 Dec 2026]
// (owner: "Whole route - Christmas magic") The bulbs themselves: atmosphere/festive-lights.js.
//
//   "festive": { "zones": [{ fromM, toM, dress: "plaza" | "main" | "homes" | "slopes" | "bridge" | "view" }], "far": 0–1 (porch lamps on the hillsides), "spots": [{ lat, lon, up, size, color }] }
//   "over": true: what hangs over the streets stands in the scene as things of its kit (ov_*: tools/pghoakland/magic_more.py), not these swags
//   planFestive(cfg, { plan, list, kit, baked, frameAt, avenue, end, low })  → strings for FestiveLights        pure
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const HOME = [['warm', .4], ['multi', .36], ['ice', .08], ['candy', .08], ['redgreen', .08]], SHOP = [['warm', .66], ['gold', .2], ['multi', .08], ['candy', .06]];
const pick = (L, r) => { for (const [k, w] of L) if ((r -= w) <= 0) return k; return L[0][0]; };
/** how many of a thing's own strings show, by what it is: a street's trees are not all lit */
const SHARE = { baretree1: .62, baretree2: .62, baretree3: .5, spruce1: .8, spruce2: .85, spruce3: .8 };

export function planFestive(cfg, { plan = [], list = [], kit = {}, baked = null, frameAt, avenue = null, end = 0, low = false }) {
  const out = [], zoneAt = (s) => (cfg.zones || []).find((z) => s >= z.fromM && s < z.toM), zone = (s) => (cfg.zones || []).find((z) => s >= z.fromM && s < z.toM)?.dress || 'homes';
  // ---- houses and shops near the road, eaves and gables; the hillsides beyond, a porch lamp here and there
  for (const b of plan) {
    if (!b.lines?.length) continue; const r = h01(b.x * .17, b.z * .29), homes = /home|row|overlook/.test(b.kind), town = /market|main|shops|strip|downtown|shore|uptown|south|bloom|hall|campus|law/.test(b.kind);
    if (b.near < (low ? 30 : 46)) {
      if (r > (homes ? .74 : town ? .82 : .4) || b.H > 34 && !(cfg.tall && b.town)) continue; const own = zoneAt(b.s ?? -1)?.eaves, scheme = own && h01(b.z * .41, 5) < .6 ? own : pick(homes ? HOME : SHOP, h01(b.z * .41, b.x * .13)), tw = h01(b.x, 7) < .3 ? .7 : .2;
      for (const [p, q] of b.lines) { const L = Math.hypot(q[0] - p[0], q[2] - p[2]); if (L > 60 && !(cfg.tall && b.town) || b.H > 34 && p[1] > b.y + 9) continue;      // ([pittsburgh showcase] tall: a tower's shops have their line of lights too)
        out.push({ pts: [p, q], every: b.near < 20 ? .4 : .75, scheme, size: .085, twinkle: tw }); }
    } else if (homes && b.near < 260 && r < (cfg.far ?? .5) && b.lines.length) {
      const q = b.lines[Math.floor(r * 97) % b.lines.length], c = h01(b.x, 3); if (c < .45) out.push({ pts: q, every: low ? 2.4 : 1.2, scheme: pick(HOME, h01(b.z, 9)), size: .15, twinkle: .3 }); else out.push({ at: [(q[0][0] + q[1][0]) / 2, b.y + 2.4, (q[0][2] + q[1][2]) / 2], size: .24, colors: ['#ffc98a'], twinkle: 0 });
    }
  }
  // ---- what each thing in the street is strung with (the kit says how, in the thing's own metres)
  for (const q of list) {
    const T = kit.strings?.[q.asset]; if (!T || SHARE[q.asset] != null && h01(q.x, q.z) > SHARE[q.asset] * (/main|plaza/.test(zone(q.s ?? 0)) ? 1.3 : 1)) continue;
    const a = (q.rot || 0) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), k = q.scale || 1, tree = /tree|spruce/.test(q.asset), scheme = q.scheme || (q.asset === 'greattree' ? 'multi' : /baretree/.test(q.asset) ? (zoneAt(q.s ?? -1)?.trees && h01(q.z, 5) < .55 ? zoneAt(q.s ?? -1).trees : h01(q.z, 5) < .8 ? 'warm' : 'ice') : tree ? pick(HOME, h01(q.x, 4)) : /chalet/.test(q.asset) ? pick([['warm', .7], ['multi', .3]], h01(q.x, 6)) : 'warm');
    for (const t of T) { if (low && t.every < .2 && !/greattree|xarch/.test(q.asset)) continue; out.push({ pts: t.pts.map(([x, y, z]) => [q.x + (x * c + z * s) * k, q.y + y * k, q.z + (z * c - x * s) * k]), every: (t.every || .3) * (tree && q.asset !== 'greattree' ? 1.35 : 1) * k * (low ? 1.5 : 1), size: (t.size || .07) * (1), sag: (t.sag || 0) * k, scheme: t.scheme || scheme, ...(t.colors ? { colors: t.colors } : {}), twinkle: tree ? .5 : .15 }); }
  }
  // ---- over the street and along the bridges
  const at = (s, lat, up) => { const f = frameAt(Math.max(0, Math.min(end - .5, s))); return [f.x - f.fz * lat, f.y + up, f.z + f.fx * lat]; };
  for (const z of cfg.zones || []) {
    if (z.dress === 'main' && !cfg.over) for (let s = z.fromM + 14; s < z.toM - 8; s += z.everyM || 34) {
      const p = avenue?.profile(s) || { left: 6, right: 6 }, a = -(p.left + 1.2), b = p.right + 1.2, up = 7.2, k = Math.round(s / 34), SC = z.schemes || ['warm', 'gold', 'warm', 'redgreen'], scheme = SC[((k % SC.length) + SC.length) % SC.length]; if (cfg.clear?.some(([x, y]) => s > x && s < y)) continue;
      for (const [d, sag] of [[0, 1.5], [.0, .6]]) out.push({ pts: [at(s + d, a, up), at(s + d, b, up)], every: .42, size: .09, sag, scheme, twinkle: .1 });
      const m = (a + b) / 2, st = []; for (let i = 0; i <= 10; i++) { const r = i % 2 ? .34 : .85, t = Math.PI / 2 + i * Math.PI / 5; st.push(at(s, m + Math.cos(t) * r, up - 1.35 + Math.sin(t) * r)); } out.push({ pts: st, every: .13, size: .1, scheme: 'gold', twinkle: .05, star: at(s, m, up - 1.35) });      // (a star over the crown of the road)
    }
    else if (z.dress === 'plaza') for (let s = z.fromM + 2, i = 0; s < z.toM - 4; s += 6, i++) { const w = z.halfM || 10; out.push({ pts: [at(s, i % 2 ? -w : w, 6.6), at(s + 6, i % 2 ? w : -w, 6.6)], every: .42, size: .1, sag: .9, scheme: 'warm', twinkle: .1 }); }
    else if (z.dress === 'bridge') { const p = avenue?.profile((z.fromM + z.toM) / 2) || { left: 6, right: 6 }; for (const [sd, w] of [[-1, p.left + 1.0], [1, p.right + 1.0]]) for (let s = z.fromM; s < z.toM - 6; s += 6) out.push({ pts: [at(s, sd * w, 1.25), at(s + 6, sd * w, 1.25)], every: .4, size: .085, sag: .42, scheme: Math.round(s / 6) % 2 ? 'warm' : 'gold', twinkle: .15 }); }
    else if (z.dress === 'view') for (let s = z.fromM; s < z.toM - 8; s += 8) { const sd = z.side === 'left' ? -1 : 1; if (avenue?.side?.gaps[sd].some((g) => s + 8 > g[0] - 1 && s < g[1] + 1)) continue; const p = avenue?.profile(s) || { right: 5, walkR: 2 }, w = sd < 0 ? p.left + p.walkL : p.right + p.walkR; out.push({ pts: [at(s, sd * w, 1.15), at(s + 8, sd * w, 1.15)], every: .4, size: .08, sag: .4, scheme: 'warm', twinkle: .15 }); }
  }
  for (const g of baked?.lights || []) out.push({ at: [g.x, g.y, g.z], size: Math.min(.7, .13 * (g.size || 3)), colors: [g.color], twinkle: 0 });
  for (const t of cfg.trees || []) {      // a tree of light: cables from a mast to the ground (over the Point's fountain)
    const [x, y, z] = t.at, n = low ? 14 : 26; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; out.push({ pts: [[x, y + t.h, z], [x + Math.cos(a) * t.r, y + 1, z + Math.sin(a) * t.r]], every: low ? 1.1 : .7, size: .28, scheme: t.scheme || 'multi', twinkle: .4 }); } out.push({ at: [x, y + t.h + 1.5, z], size: 1.6, colors: ['#fff0c0'], twinkle: .2 });
  }
  return out;
}
