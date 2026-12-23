// The streets that leave the ridden one: at each the kerb opens on round corners, a ploughed mouth of asphalt runs back between its own kerbs, and what stands at a corner stands there. [pittsburgh, second polish, 22 Dec 2026]
//
//   "avenue": { "one": 1, "streets": [{ s, side: -1 | 1, name, sign?, hw: half the carriageway, L: m, way: [[x, z], …] from the ridden road's middle outward, signal?: 1 mast | 2 wire, cars?, lamps?, yellow? }] }
//
//   const T = new SideStreets(avenue, list, { F, prof, road, heightAt, wet })       (made by avenue.js, before it lays its own strips)
//     T.gaps[-1 | 1]  [[from, to, first, last]] m where that side's kerb, pavement and snow stop · T.kerbAt(s, side) how far out the kerb is · T.lineAt(s) 0 where the middle line stops
//     T.lay(surfaceAt) · T.paint(put, putYellow) · T.at(x, z) the street's height there or null · T.covers(x, z, pad) · T.things (for street kit) · T.lights (for street-light.js)
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); }, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const ASPHALT = 0, WALK_ = 1, FLAGS = 3, KERB = 2, LAWN_ = 4, BANK = 4.3, UP = .165, WS = 2.3;      // (UP: a kerb's height; WS: a side street's pavement)
const bez = (a, b, c, t) => { const u = 1 - t; return [a[0] * u * u + 2 * b[0] * u * t + c[0] * t * t, a[1] * u * u + 2 * b[1] * u * t + c[1] * t * t]; };
const cross = (p, u, q, v) => { const d = u[0] * v[1] - u[1] * v[0]; if (Math.abs(d) < .12) return null; const t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / d; return [p[0] + u[0] * t, p[1] + u[1] * t, t]; };

const NONE = [];
export class SideStreets {
  constructor(A, list, { F, prof, road, heightAt, wet, end }) {
    Object.assign(this, { A, F, prof, road, heightAt, end }); this.list = []; this.gaps = { [-1]: [], 1: [] }; this.things = []; this.lights = []; this.cells = new Map();
    const K = (s, sd, o = 0) => { const f = F(s), p = prof(s), l = sd * ((sd < 0 ? p.left : p.right) + o); return [f.x - f.fz * l, f.z + f.fx * l]; }; this.K = K;
    for (const q0 of list) {
      // (a street that leaves at a slant: its far kerb meets the ridden road's a little before its own first metre. Without that piece the corner was cut off, with no kerb)
      let q = q0; { const a = q.way[0], b = q.way.find((p) => Math.hypot(p[0] - a[0], p[1] - a[1]) > 11) || q.way.at(-1), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], f = F(Math.max(1, Math.min(end - 1, q.s))), X = 5; if (Math.abs(u[0] * f.fx + u[1] * f.fz) < .8) q = { ...q, L: q.L + X, way: [[a[0] - u[0] * X, a[1] - u[1] * X], ...q.way] }; }
      const n = q.way.length, C = [0]; for (let i = 1; i < n; i++) C.push(C[i - 1] + Math.hypot(q.way[i][0] - q.way[i - 1][0], q.way[i][1] - q.way[i - 1][1]));
      const t = { ...q, C, n, sd: q.side, hw: q.hw }; let run = null, best = null, all = [];
      for (let s = q.s - 60; s <= q.s + 60; s += .25) { if (s < 1 || s > end - 1) continue; const [x, z] = K(s, q.side), r = this.on(t, x, z), inn = r.a > 0 && r.a < 70 && Math.abs(r.l) < q.hw; if (inn) { run ||= { s1: s, m: 1e9 }; run.s2 = s; const d = Math.abs(r.l); if (d < run.m) run.m = d; } else if (run) { all.push(run); run = null; } } if (run) all.push(run);
      for (const r of all) if (r.m < q.hw * .6 && (!best || Math.abs((r.s1 + r.s2) / 2 - q.s) < Math.abs((best.s1 + best.s2) / 2 - q.s))) best = r; if (!best || best.s2 - best.s1 < q.hw || best.s2 - best.s1 > 64) continue; Object.assign(t, { s1: best.s1, s2: best.s2 });
      const m = (t.s1 + t.s2) / 2, x1 = K(t.s1, t.sd), x2 = K(t.s2, t.sd), p = prof(m); t.x1 = x1; t.x2 = x2; t.a1 = this.on(t, ...x1).a; t.a2 = this.on(t, ...x2).a; t.e1 = t.sd; t.ha = t.sd < 0 ? p.left : p.right; t.wa = t.sd < 0 ? p.walkL : p.walkR; t.a0 = Math.max(0, Math.min(t.a1, t.a2) - 3.5); t.y0 = F(m).y;
      // its height: the ridden road's as far out as that one's own snow lies level, then down or up to the ground, no steeper than a street is
      const flat = (t.a1 + t.a2) / 2 + t.wa + 15, H = [], st = 4; let L = Math.min(t.L, C[n - 1] - .1); const g = (a) => { const v = this.mid(t, a); return heightAt(v.x, v.z) + .22; }; let y = t.y0 + .085;
      for (let i = 0; i * st <= L + st; i++) { const a = i * st; if (a > flat) { const w = (g(a - 5) + g(a) * 2 + g(Math.min(L, a + 5))) / 4, d = Math.max(-.115 * st, Math.min(.135 * st, w - y)); y += d * ss(flat, flat + 14, a); if (Math.abs(w - y) > 3.2 && a > flat + 24) { L = Math.min(L, a - st); break; } const v = this.mid(t, a); if (wet(v.x, v.z, y - 1.2)) { L = Math.min(L, a - st); break; } } H.push(y); }
      while (H.length * st < L + st) H.push(H.at(-1)); t.H = H; t.st = st; t.L = L; if (L < Math.max(t.a1, t.a2) + 12) continue;
      { let r0 = t.s1, r1 = t.s2; for (const a of [8, 18, 28]) for (const l of [-1, 1]) { const p = this.P(t, (t.a1 + t.a2) / 2 + a, l * (t.hw + 3)), r = road(p[0], p[1]); if (r && Math.abs(r.s - m) < 60) { r0 = Math.min(r0, r.s); r1 = Math.max(r1, r.s); } } t.r0 = r0 - 4; t.r1 = r1 + 4; }
      this.list.push(t);
    }
    this.list.sort((a, b) => a.s1 - b.s1); this._corners(); this._sort();
    // (a crossing lies clear of the other street that leaves at its corner)
    for (const t of this.list) { let k = Math.max(t.a1 + .9, t.a2 + .9, t.k0 || 0); const most = k + 16; while (k < most && [-1, 1].some((e) => !this.clear(this.P(t, k - .4, e * (t.hw - .4)), t, .2))) k += .8; t.k0 = k < most ? k : Math.max(t.a1, t.a2) + .9; }
    this._things();
  }
  /** (a: along it, l: to its right) of a place, from its nearest piece */
  on(t, x, z) { const W = t.way, C = t.C, n = t.n; let d0 = Infinity, a0 = 0, sg = 1; for (let i = 1; i < n; i++) { const p = W[i - 1], q = W[i], px = p[0], pz = p[1], L = C[i] - C[i - 1], ux = (q[0] - px) / L, uz = (q[1] - pz) / L; let a = (x - px) * ux + (z - pz) * uz; if (i > 1 && a < 0) a = 0; if (i < n - 1 && a > L) a = L; const dx = x - px - ux * a, dz = z - pz - uz * a, d = dx * dx + dz * dz; if (i === 1 || d < d0) { d0 = d; a0 = C[i - 1] + a; sg = dx * -uz + dz * ux >= 0 ? 1 : -1; } } return n > 1 ? { d: d0, a: a0, l: sg * Math.sqrt(d0) } : null; }
  mid(t, a) { a = Math.max(0, Math.min(t.C[t.n - 1], a)); const P = (q) => { q = Math.max(0, Math.min(t.C[t.n - 1], q)); let i = 1; while (i < t.n - 1 && t.C[i] < q) i++; const k = (q - t.C[i - 1]) / (t.C[i] - t.C[i - 1] || 1), [a0, b0] = t.way[i - 1], [a1, b1] = t.way[i]; return [a0 + (a1 - a0) * k, b0 + (b1 - b0) * k]; }, [x, z] = P(a), p = P(a - 2.5), q = P(a + 2.5), l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return { x, z, ux: (q[0] - p[0]) / l, uz: (q[1] - p[1]) / l }; }
  P(t, a, l) { const m = this.mid(t, a); return [m.x - m.uz * l, m.z + m.ux * l]; }
  Y(t, x, z, a = null) { a ??= this.on(t, x, z).a; const i = Math.max(0, Math.min(t.H.length - 1.001, a / t.st)), j = Math.floor(i), y = t.H[j] + (t.H[j + 1] - t.H[j]) * (i - j), r = this.road(x, z); if (!r || Math.abs(r.s - t.s) > 90) return y; const k = ss(t.wa + 9, t.wa + 17, Math.abs(r.lat) - t.ha); return (r.y + .085) * (1 - k) + y * k; }

  _corners() {
    const fr = (s) => { const f = this.F(s); return [f.fx, f.fz]; }, turn = (u, v) => Math.acos(Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1]))), back = (u, R = 5) => Math.max(.4, Math.min(9, R * Math.tan(Math.min(2.2, u) / 2)));
    this.corners = [];
    for (const sd of [-1, 1]) { const L = this.list.filter((t) => t.sd === sd); let group = null;
      // (where the ride turns, two streets may lie open at one corner, the one straight on and the one across: the one that turns off most comes first, whichever the kerb line touched first)
      for (let i = 0; i + 1 < L.length; i++) { const [a, b] = [L[i], L[i + 1]]; if (b.s1 > a.s2 - 1) continue; const f = fr(Math.max(1, Math.min(a.s1, b.s1) - 8)), w = (t) => { const m = this.mid(t, Math.max(t.a1, t.a2) + 9); return turn(f, [m.ux, m.uz]); }; if (w(b) > w(a) + .35) { L[i] = b; L[i + 1] = a; a.a0 = Math.max(a.a0, a.a2 - 2 * b.hw - 1); } }
      for (const t of L) { const m1 = this.mid(t, t.a1 + 3), m2 = this.mid(t, t.a2 + 3); t.u1 = [m1.ux, m1.uz]; t.u2 = [m2.ux, m2.uz]; const f1 = fr(t.s1), f2 = fr(t.s2); t.t1 = back(turn(f1, t.u1)); t.t2 = back(turn([-f2[0], -f2[1]], t.u2)); t.g0 = t.s1 - t.t1; t.g1 = t.s2 + t.t2; }
      for (const t of L) { const a = group?.at(-1);
        if (a && t.g0 < a.g1 + 3) {      // two streets that leave at one corner: the block between them has a corner of its own
          const p = this.P(a, a.a2 + 3, -a.e1 * a.hw), q = this.P(t, t.a1 + 3, t.e1 * t.hw), X = cross(p, a.u2, q, t.u1), r = back(Math.PI - turn(a.u2, t.u1), 4), mid = this.K((a.s2 + t.s1) / 2, sd); let xa = X && this.on(a, X[0], X[1]).a, xb = X && this.on(t, X[0], X[1]).a, x = X && [X[0], X[1]]; const near = this.road(...(x || mid)); if (!X || xa > 34 || xb > 34 || xa < a.a2 - 2 || xb < t.a1 - 2 || !near) { x = mid; xa = a.a2; xb = t.a1; }
          a.from2 = xa + r; t.from1 = xb + r; a.k0 = Math.max(a.k0 || 0, a.from2 - .6); t.k0 = Math.max(t.k0 || 0, t.from1 - .6); this.corners.push({ sd, a, b: t, x, xa, xb, r, g: group }); group.push(t); continue; }
        if (a) this._shut(group, sd); group = [t]; t.from1 = t.a1 + t.t1; this.corners.push({ sd, b: t, x: t.x1, r: t.t1, s: t.g0, g: group }); }
      if (group) this._shut(group, sd); }
  }
  _shut(g, sd) { const t = g.at(-1); t.from2 = t.a2 + t.t2; this.corners.push({ sd, a: t, x: t.x2, r: t.t2, s: t.g1, g }); this.gaps[sd].push([g[0].g0, t.g1, g[0], t]); }
  _sort() { for (const t of this.list) for (let a = 0; a <= t.L + 12; a += 12) { const m = this.mid(t, a); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const k = (Math.floor(m.x / 24) + i + 32768) * 65536 + Math.floor(m.z / 24) + j + 32768, c = this.cells.get(k) || this.cells.set(k, new Set()).get(k); c.add(t); } } }
  near(x, z) { return this.cells.get((Math.floor(x / 24) + 32768) * 65536 + Math.floor(z / 24) + 32768) || NONE; }
  /** The street that lies at (x, z), out to its pavement's edge (+ pad), past the ridden road's kerb: { t, a, l } */
  find(x, z, pad = 0) { let b = null; for (const t of this.near(x, z)) { const r = this.on(t, x, z); if (r.a > Math.min(t.a1, t.a2) - .5 && r.a < t.L && Math.abs(r.l) < t.hw + pad && (!b || Math.abs(r.l) - t.hw < Math.abs(b.l) - b.t.hw)) b = { t, a: r.a, l: r.l }; } return b; }
  covers(x, z, pad = 0) { return !!this.find(x, z, pad); }
  at(x, z) { const q = this.find(x, z, WS + 1.5); return q ? this.Y(q.t, x, z, q.a) + (Math.abs(q.l) < q.t.hw ? 0 : UP + .03) : null; }
  gapAt(s, sd) { for (const g of this.gaps[sd]) if (s > g[0] && s < g[1]) return g; return null; }
  kerbAt(s, sd) { const p = this.prof(s), h = sd < 0 ? p.left : p.right, g = this.gapAt(s, sd); return g ? h + Math.min(5, 1.1 * Math.min(s - g[0], g[1] - s)) : h; }
  /** (summer: the middle's dashes are the avenue's own paint, not the ridden road's shader) */
  lineAt(s) { return this.A.cfg.summer ? 0 : this.lineFree(s); }
  lineFree(s) { if (this.A.cfg.noPaint?.some(([a, b]) => s > a && s < b)) return 0; for (const sd of [-1, 1]) for (const g of this.gaps[sd]) { if (g[2].signal || g[3].signal ? s > g[0] - 4.9 && s < g[1] + 4.9 : s > g[2].s1 && s < g[3].s2) return 0; } return 1; }
  /** Does a kerb, a pavement or snow of street t have its place at p, or is there a carriageway, the ridden one or another street's? */
  clear(p, t, pad = .1, on = 0, but = null) { const r = this.road(p[0], p[1]); if (r) { const q = this.prof(r.s); if (r.d < 40 && Math.abs(r.lat) < (r.lat < 0 ? q.left : q.right) + pad - on) return false; } for (const o of this.near(p[0], p[1])) { if (o === t || but?.includes(o)) continue; const k = this.on(o, p[0], p[1]); if (k.a > o.a0 && k.a < o.L && Math.abs(k.l) < o.hw + pad - .15 - on * .4) return false; } return true; }
  /** Is a crossing painted over the ridden road near s? (its other lines stop) */
  crossAt(s) { return this.lineFree(s) === 0 || [-1, 1].some((sd) => this.gapAt(s, sd)); }

  lay(surf) {
    const dry = !!this.A.cfg.summer, WALK = dry ? FLAGS : WALK_, LAWN = dry ? FLAGS : LAWN_, V = (p, y) => [p[0], y, p[1]], N = 9;
    for (const t of this.list) { const S = surf(t.s), st = 2.5, col = 4, tail = t.L - 9;
      // the asphalt, from under the ridden road's own, running out into snow at its far end
      const Q = (a, l) => { const p = this.P(t, a, l), y = this.Y(t, p[0], p[1], a), r = this.road(p[0], p[1]), over = r && Math.abs(r.s - t.s) < 90 ? Math.abs(r.lat) - t.ha : 9, shut = Math.abs(l) < t.hw - 2.2 || this.clear(p, t, 0) ? 0 : 4; return [V(p, y - (over < .4 ? .02 + .05 * ss(.1, -.9, over) : 0) - (r && Math.abs(r.s - t.s) < 90 && r.lat * t.sd < 0 ? .35 : 0)), [t.s * 7 + a, l, Math.min(t.hw - Math.abs(l) + shut + 4 * ss(5, 0, a - Math.min(t.a1, t.a2) - 3), (t.L - .4 - a) * .5)]]; };
      for (let a = t.a0; a < t.L - .1; a += st) for (let c = 0; c < col; c++) { const a1 = Math.min(t.L, a + st), l0 = t.hw * (-1 + 2 * c / col), l1 = t.hw * (-1 + 2 * (c + 1) / col), q = [Q(a, l0), Q(a1, l0), Q(a1, l1), Q(a, l1)]; if (q.every(([p]) => { const r = this.road(p[0], p[2]); return r && Math.abs(r.s - t.s) < 90 && Math.abs(r.lat) < t.ha - 1.6; })) continue; S.quad(q[0][0], q[1][0], q[2][0], q[3][0], ASPHALT, 0, 0, 0, 0, false, q.map((v) => v[1])); }
      for (const e of [1, -1]) { const from = e === t.e1 ? t.from1 : t.from2, G = (a, o, y) => { const p = this.P(t, a, e * (t.hw + o)); return V(p, this.Y(t, p[0], p[1], a) + y); };
        for (let a = from; a < t.L - .05; a += st) { const b = Math.min(t.L, a + st); if (![a, (a + b) / 2, b].every((u) => this.clear(this.P(t, u, e * (t.hw + .3)), t))) continue; const wide = this.clear(this.P(t, (a + b) / 2, e * (t.hw + WS - .3)), t, .3), snow = wide && this.clear(this.P(t, (a + b) / 2, e * (t.hw + WS + 2.2)), t, 1.2), out = (q) => { const p = this.P(t, q, e * (t.hw + WS + 4.5)); return Math.max(-2.4, Math.min(1.2, this.heightAt(p[0], p[1]) - .12 - this.Y(t, p[0], p[1], q))); }, k = ss(this.prof(t.s).walkL + 8, 30, a), q = (o, y0, o1, y1, kind, l0 = 0, l1 = 0) => S.quad(G(a, o, y0), G(b, o, y0), G(b, o1, y1), G(a, o1, y1), kind, l0, l0, l1, l1);
          q(0, -.03, .02, UP, KERB); q(0, UP, .2, UP, KERB); if (!wide) continue; q(.2, UP, WS, UP + .045, WALK, .2, WS); if (snow) q(WS, UP + .045, WS + 1.6, UP + .06, LAWN); const o0 = UP + .06 + (out(a) - UP) * k, o1 = UP + .06 + (out(b) - UP) * k; if (snow) S.quad(G(a, WS + 1.6, UP + .06), G(b, WS + 1.6, UP + .06), G(b, WS + 4.5, o1), G(a, WS + 4.5, o0), LAWN, 0, 0, 0, 0);
          if (!dry) this.A._bank(S, (u, o, y) => { const p = this.P(t, u, e * (t.hw + o)); return V(p, this.Y(t, p[0], p[1], u) + UP + y); }, a, b, t.s * 3.1 + e * 40, e === -1 ? -1 : 1, Math.min(1, (a - from) / 5) * ss(t.L, tail, a), Math.min(1, (b - from) / 5) * ss(t.L, tail, b), .85); } }
    }
    // the corners: a round kerb from the one street to the other, pavement behind it, asphalt in front
    for (const c of this.corners) { const { a, b, sd } = c, T = b || a, S = surf(T.s), KO = (s, o) => this.K(s, sd, o); let p0, p1, o0, o1, d0, d1;
      if (a && b) { p0 = this.P(a, a.from2, -a.e1 * a.hw); o0 = this.P(a, a.from2, -a.e1 * (a.hw + WS)); d0 = a.u2; } else if (b) { p0 = KO(c.s, 0); o0 = KO(c.s, T.wa); d0 = [this.F(c.s).fx, this.F(c.s).fz]; }
      if (a && !b) { p0 = this.P(a, a.from2, -a.e1 * a.hw); o0 = this.P(a, a.from2, -a.e1 * (a.hw + WS)); d0 = a.u2; p1 = KO(c.s, 0); o1 = KO(c.s, T.wa); d1 = [this.F(c.s).fx, this.F(c.s).fz]; } else { p1 = this.P(b, b.from1, b.e1 * b.hw); o1 = this.P(b, b.from1, b.e1 * (b.hw + WS)); d1 = b.u1; }
      let X = cross(o0, d0, o1, d1), far = X && Math.max(Math.hypot(X[0] - o0[0], X[1] - o0[1]), Math.hypot(X[0] - o1[0], X[1] - o1[1])); if (!X || far > 26 || (X[0] - p0[0]) * (c.x[0] - p0[0]) + (X[1] - p0[1]) * (c.x[1] - p0[1]) < 0) X = [(o0[0] + o1[0]) / 2, (o0[1] + o1[1]) / 2];
      const pts = Array.from({ length: N + 1 }, (_, i) => [bez(p0, c.x, p1, i / N), bez(o0, X, o1, i / N)]), y = (p) => this.Y(T, p[0], p[1]), mix = (p, q, k) => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k];
      for (let i = 0; i < N; i++) { const [p, o] = pts[i], [q, r] = pts[i + 1], w = Math.max(.3, Math.hypot(o[0] - p[0], o[1] - p[1])), w1 = Math.max(.3, Math.hypot(r[0] - q[0], r[1] - q[1])), pi = mix(p, o, .2 / w), qi = mix(q, r, .2 / w1), yp = y(p), yq = y(q);
        const fit = [mix(p, o, .3 / w), mix(q, r, .3 / w1)].every((v) => this.clear(v, null, .05, 1, c.g)), e0 = fit ? .02 : 3; S.tri(V(c.x, y(c.x) - .004), V(p, yp - .004), V(q, yq - .004), ASPHALT, [[T.s, 0, fit ? 1.6 : 3], [T.s, 0, e0], [T.s, 0, e0]]); if (fit) { const u = mix(p, o, .6 / w), v = mix(q, r, .6 / w1), d = mix(c.x, X, -.05); S.tri(V(d, y(d) - .03), V(u, yp - .03), V(v, yq - .03), ASPHALT, [[T.s, 0, 1.6], [T.s, 0, .02], [T.s, 0, .02]]); }      // (its bed runs on under the kerb: a sliver of the ground showed)
        if (!fit) continue;
        S.quad(V(p, yp - .03), V(q, yq - .03), V(q, yq + UP), V(p, yp + UP), KERB, 0, 0, 0, 0); S.quad(V(p, yp + UP), V(q, yq + UP), V(qi, yq + UP), V(pi, yp + UP), KERB, 0, 0, 0, 0); S.quad(V(pi, yp + UP), V(qi, yq + UP), V(r, y(r) + UP + .045), V(o, y(o) + UP + .045), WALK, .2, .2, w1, w); }
      if (a && b) { const K = []; for (let s = a.s2; s <= b.s1 + .01; s += Math.max(.5, (b.s1 - a.s2) / 8)) K.push(this.K(s, sd, -.6)); for (let i = 0; i + 1 < K.length; i++) S.tri(V(c.x, y(c.x) - .006), V(K[i], y(K[i]) - .006), V(K[i + 1], y(K[i + 1]) - .006), ASPHALT, [[T.s, 0, 2], [T.s, 0, 3], [T.s, 0, 3]]); } }
  }

  paint(put, gold) {
    for (const t of this.list) { const Q = (a, l) => { const p = this.P(t, a, l); return [p[0], this.Y(t, p[0], p[1], a) + .028, p[1]]; }, bar = (P, a, b, l, m) => P(Q(a, l), Q(b, l), Q(b, m), Q(a, m)), k0 = t.k0, e = t.hw - .35, stop = k0 + 4.6;
      for (let l = -e; l < e - .3; l += 1.02) bar(put, k0, k0 + 2.7, l, l + .46); const mine = -1; bar(put, stop, stop + .42, t.one ? -e : mine < 0 ? -e : .2, t.one ? e : -.2);
      if (t.one) continue; for (let a = stop + .6; a < t.L - 9; a += 3) for (const l of t.yellow ? [-.13, .13] : [0]) if (t.yellow || Math.round(a / 3) % 3) bar(gold, a, Math.min(a + 3, t.L - 9), l - .05, l + .05); }
  }
  _things() {
    const put = (asset, x, z, y, nx, nz, o = {}) => this.things.push({ asset, x, y, z, rot: Math.atan2(-nx, -nz) * 180 / Math.PI, scale: 1, s: o.s, keep: true, ...o }), CARS = ['sedan', 'suv', 'hatch', 'sedan'], C = ['#8f1f28', '#23262c', '#c9ccce', '#2c3b60', '#5f6b52', '#e9ebea', '#6b4a34'];
    for (const t of this.list) { const first = Math.max(t.from1, t.from2, (t.k0 || 0) + 2), G = (a, l) => { const p = this.P(t, a, l), m = this.mid(t, a); return { x: p[0], z: p[1], y: this.Y(t, p[0], p[1], a), m }; };
      if (t.lamps !== 0) for (let a = first + 1.6, i = t.sd < 0 ? 0 : 1; a < t.L - 2; a += 23, i++) { const e = i % 2 ? -1 : 1, q = G(a, e * (t.hw + .75)); if (!this.clear([q.x, q.z], t, .4)) continue; put('sidelamp', q.x, q.z, q.y + UP, q.m.uz * e, -q.m.ux * e, { s: t.s }); }
      if (t.cars !== 0) for (const e of t.hw > 5 ? [1, -1] : [t.sd * (h01(t.s, 3) < .5 ? 1 : -1)]) for (let a = first + 9 + 5 * h01(t.s, e); a < t.L - 10; a += 6.2 + 9 * h01(a, t.s) ** 2) { if (h01(a, t.s + e) < .22) continue; const q = G(a, e * (t.hw - 1.12)), d = e; put(CARS[Math.floor(h01(a, 7) * 4)], q.x, q.z, q.y + .01, q.m.ux * d, q.m.uz * d, { s: t.s, paint: C[Math.floor(h01(a, 9) * C.length)] }); } }
    for (const sd of [-1, 1]) for (const g of this.gaps[sd]) { const late = sd > 0, t = late ? g[3] : g[2], s = late ? g[1] + .7 : g[0] - .7, near = late ? g[0] - .7 : g[1] + .7, C2 = (q, o) => { const f = this.F(q), p = this.prof(q), l = sd * ((sd < 0 ? p.left : p.right) + o); return { x: f.x - f.fz * l, z: f.z + f.fx * l, y: f.y + .085 + UP, f }; };
      // the name, where the rider reads it: at the corner before the opening
      const named = [g[2], g[3]].filter((v, i, A) => v.sign && A.indexOf(v) === i); named.forEach((v, i) => { const q = C2(g[0] - (sd < 0 && (g[2].signal || g[3].signal) ? 2.2 : .9) - i * 1.2, .85); put(v.sign, q.x, q.z, q.y, -q.f.fx, -q.f.fz, { s: v.s }); });
      if (!(g[2].signal || g[3].signal)) continue; const mast = (q, dir) => { put('sig_mast', q.x, q.z, q.y, q.f.fx * dir, q.f.fz * dir, { s: t.s }); if (this.A.cfg.summer) { this.lights.push({ x: q.x, y: q.y + 3, z: q.z, h: 3.2, color: '#3dffb0', p: .14 }); return; } const lx = q.f.fz * -dir, lz = -q.f.fx * -dir; for (const d of [3.9, 5.9]) this.lights.push({ x: q.x + lx * d, y: q.y + 5.6, z: q.z + lz * d, h: 5.9, color: '#3dffb0', p: .17 }); };
      mast(C2(s, .8), late ? -1 : 1); }
    // a street that leaves on one side only still has its signal on the other: both ways along the ridden road are told
    for (const sd of [-1, 1]) for (const g of this.gaps[sd]) if ((g[2].signal || g[3].signal) && !this.gaps[-sd].some((o) => o[0] < g[1] + 6 && o[1] > g[0] - 6)) { const s = sd > 0 ? g[0] - .7 : g[1] + .7, f = this.F(s), p = this.prof(s), l = -sd * ((sd > 0 ? p.left : p.right) + .8), dir = sd > 0 ? 1 : -1; put('sig_mast', f.x - f.fz * l, f.z + f.fx * l, f.y + .085 + UP, f.fx * dir, f.fz * dir, { s }); }
  }
}
