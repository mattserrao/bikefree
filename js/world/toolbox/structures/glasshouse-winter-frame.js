// Toolbox structures: the winter glasshouse's iron and glass. [pittsburgh showcase, 22 Dec 2026] White ribs, arched bays, fan gables, a dome on a drum with a lantern, cast-iron doorways and a grand porch;
// every bar carries its room's light (aGlow), so the house is a row of coloured lanterns from the park and a cage of lit ribs from inside. Used by glasshouse-winter.js only.
import * as THREE from '../../../../vendor/three.js';
import { MeshBuilder } from '../core/mesh-builder.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), TAU = Math.PI * 2;

/** Bars: four-sided, open-ended, each corner with the light of its own height. glowAt(y): how strong. */
export class Iron extends MeshBuilder {
  constructor() { super({ aGlow: 3 }); this.tone = [1, .7, .4]; this.glowAt = () => .5; }
  lit(p, k = 1) { const g = this.glowAt(p.y) * k; this.cur.aGlow = [this.tone[0] * g, this.tone[1] * g, this.tone[2] * g]; }
  bar(a, b, w, h = w) {
    const d = b.clone().sub(a), l = d.length(); if (l < 1e-3) return; d.divideScalar(l); const s = Math.abs(d.y) > .97 ? V(1, 0, 0) : V(-d.z, 0, d.x).normalize(), t = s.clone().cross(d);
    for (let k = 0; k < 4; k++) { const n = k % 2 ? (k === 1 ? t : t.clone().negate()) : k ? s.clone().negate() : s, m = k % 2 ? s : t, hn = (k % 2 ? h : w) / 2, hm = (k % 2 ? w : h) / 2, q = [[a, -1], [a, 1], [b, 1], [b, -1]].map(([p, j]) => { this.lit(p); return this.vertex(p.x + n.x * hn + m.x * hm * j, p.y + n.y * hn + m.y * hm * j, p.z + n.z * hn + m.z * hm * j, n.x, n.y, n.z); }); if (k % 3) { this.tri(q[0], q[1], q[2]); this.tri(q[0], q[2], q[3]); } else { this.tri(q[0], q[2], q[1]); this.tri(q[0], q[3], q[2]); } }      // (two of the four faces run the other way round: wound alike, half of every bar was unseen)
  }
  line(pts, w, h = w) { for (let k = 1; k < pts.length; k++) this.bar(pts[k - 1], pts[k], w, h); }
  /** A turned post: [[height, radius], …] from y. */
  lathe(x, y, z, prof, seg = 10) { for (let k = 1; k < prof.length; k++) { const [h0, r0] = prof[k - 1], [h1, r1] = prof[k], ny = (r0 - r1) / Math.max(.01, Math.hypot(h1 - h0, r0 - r1)), nh = Math.sqrt(Math.max(0, 1 - ny * ny)); let p0 = null; for (let j = 0; j <= seg; j++) { const a = j / seg * TAU, c = Math.cos(a), s = Math.sin(a), q = [[h0, r0], [h1, r1]].map(([h, r]) => { this.lit(V(0, y + h, 0)); return this.vertex(x + c * r, y + h, z + s * r, c * nh, ny, s * nh); }); if (p0) { this.tri(p0[0], p0[1], q[1]); this.tri(p0[0], q[1], q[0]); } p0 = q; } } }
}

/**
 * The house from its plan. ctx: { F, spec, P(u, v, y), ground(u, v), crossings(a, b), tone(u, v) → { glass, iron } colours as [r, g, b], strings, spots(list) }
 * Returns { S (iron), G (glass), domes, doors: [{ u, v, y, n: [nu, nv] out, w: [wu, wv] along, grand }] }
 */
export function* winterFrame(ctx) {
  const { F, spec, P, ground, crossings, tone, strings, scheme } = ctx, S = new Iron(), G = new MeshBuilder({ aGlow: 4 }), WHITE = '#f4f1e8', STONE = '#cdbfa6', COPPER = '#4f8a78', GOLD = '#d9b04a', doorW = 14, doorH = 11, doors = [];
  const inR = (r, u, v, p = 0) => u > r.u0 - p && u < r.u1 + p && v > r.v0 - p && v < r.v1 + p, roomAt = (u, v, not) => F.rooms.find((q) => q !== not && inR(q, u, v, .01));
  let base = F.rooms[0].base; S.glowAt = (y) => .32 + .55 * Math.exp(-Math.max(0, y - base) / 11);
  // glass: its colour is the room's light, strongest low down; w: 1 a roof (snow lies on it)
  const pane = (a, b, c, d, roof = 0) => { const n = c.clone().sub(a).cross(d.distanceToSquared(a) < 1e-6 ? c.clone().sub(b) : d.clone().sub(b)).normalize(), q = [a, b, c, d].map((p) => { const g = .16 + .95 * Math.exp(-Math.max(0, p.y - base) / 11); G.cur.aGlow = [cur.glass[0] * g, cur.glass[1] * g, cur.glass[2] * g, roof]; return G.vertex(p.x, p.y, p.z, n.x, n.y, n.z); }); G.tri(q[0], q[1], q[2]); G.tri(q[0], q[2], q[3]); };
  let cur = tone(-187, 100); const set = (u, v) => { cur = tone(u, v); S.tone = cur.iron; };
  const bulbs = (pts, o = {}) => strings.push({ pts: pts.map((p) => [p.x, p.y, p.z]), every: .55, scheme: scheme(cur.theme), size: .1, twinkle: .25, ...o });

  /** One straight wall a→b (uv), out along (nx, ny); heightAt null: up to top. */
  const wall = (a, b, R, { gable = false, partition = false, top, rise = 0 }) => {
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]); if (len < .5) return; const wx = (b[0] - a[0]) / len, wy = (b[1] - a[1]) / len, nx = wy, ny = -wx, at = (s) => [a[0] + wx * s, a[1] + wy * s], mid = at(len / 2), inside = roomAt(mid[0] - nx, mid[1] - ny) || R; set(mid[0] - nx * 2, mid[1] - ny * 2); base = R.base;
    const PP = (s, y) => { const q = at(s); return P(q[0], q[1], y); }, ds = crossings(a, b).map((t) => t * len), cuts = new Set([0, len]); for (const d of ds) { cuts.add(d - doorW / 2); cuts.add(d + doorW / 2); } const M = [...cuts].sort((x, y) => x - y), all = []; for (let k = 1; k < M.length; k++) { const n = Math.max(1, Math.round((M[k] - M[k - 1]) / (ds.some((d) => Math.abs((M[k] + M[k - 1]) / 2 - d) < 1) ? 4.6 : 3.3))); for (let j = 0; j < n; j++) all.push(M[k - 1] + (M[k] - M[k - 1]) * j / n); } all.push(len);
    for (let k = 1; k < all.length; k++) {
      const s0 = all[k - 1], s1 = all[k], m = (s0 + s1) / 2, pm = at(m), door = ds.some((d) => Math.abs(m - d) < doorW / 2 - .1); let y0 = R.base; set(pm[0] - nx * 2, pm[1] - ny * 2);
      if (!partition) { const nb = roomAt(pm[0] + nx * .6, pm[1] + ny * .6, R); if (nb) y0 = Math.max(y0, nb.top); } if (door) y0 = Math.max(y0, R.base + doorH); if (y0 > top - .1) { continue; }
      pane(PP(s0, y0), PP(s1, y0), PP(s1, top), PP(s0, top)); S.color(WHITE); const w = k % 3 === 1 ? .3 : .17; S.bar(PP(s0, y0), PP(s0, top), w, w * 1.3);
      if (y0 === R.base) { const lo = R.base + 4.4, hi = top - 1.9; S.bar(PP(s0, lo), PP(s1, lo), .16, .2); S.bar(PP(m, R.base + 1), PP(m, hi), .09); const n = 6, A = []; for (let j = 0; j <= n; j++) { const t = j / n; A.push(PP(s0 + (s1 - s0) * t, hi + Math.sin(t * Math.PI) ** .7 * 1.35)); } S.line(A, .13); S.bar(PP(s0, hi), PP(s1, hi), .1);
        // the plinth: a panel and a cap
        const g = Math.min(R.base, ...[s0, m, s1].flatMap((s) => { const z = at(s); return [.4, 1.5, 3.5].map((o) => ground(z[0] + nx * o, z[1] + ny * o)); })) - 1.3, ends = (s, o) => s === 0 ? -o : s === len ? len + o : s; for (const [o, h0, h1, c] of [[.34, g, R.base + .95, STONE], [.46, R.base + .95, R.base + 1.15, '#e6dcc8']]) { S.color(c); const q = (s, e, y) => { const z = at(ends(s, o)); return P(z[0] + nx * o * e, z[1] + ny * o * e, y); }; for (const e of [1, -1]) { const c4 = e > 0 ? [q(s0, e, h0), q(s1, e, h0), q(s1, e, h1), q(s0, e, h1)] : [q(s1, e, h0), q(s0, e, h0), q(s0, e, h1), q(s1, e, h1)]; S.lit(c4[2], .5); S.quad(...c4); } S.quad(q(s0, 1, h1), q(s1, 1, h1), q(s1, -1, h1), q(s0, -1, h1)); } }
    }
    S.color(WHITE); S.bar(PP(len, R.base), PP(len, top), .34); if (!roomAt(mid[0] + nx * .6, mid[1] + ny * .6, R) || partition) { S.bar(PP(0, top), PP(len, top), .5, .55); if (!partition) bulbs([PP(0, top + .35), PP(len, top + .35)], { every: .8, size: .12 }); }
    // a gable is a fan: arcs and spokes over the wall
    if (gable) { const h = len / 2, arc = (k, t) => PP(h - Math.cos(t) * h * k, top + Math.sin(t) * rise * k), n = 20; if (!(roomAt(mid[0] + nx * .6, mid[1] + ny * .6, R)?.dome)) { for (let j = 0; j < n; j++) { const t0 = j / n * Math.PI, t1 = (j + 1) / n * Math.PI; pane(PP(h, top), arc(1, t0), arc(1, t1), PP(h, top)); } for (const [k, w] of [[1, .42], [.7, .2], [.36, .2]]) { const A = []; for (let j = 0; j <= n; j++) A.push(arc(k, j / n * Math.PI)); S.line(A, w); if (k === 1) bulbs(A.map((p) => p.clone().add(V(0, .3, 0))), { every: .6, size: .12 }); } for (let j = 1; j < 12; j++) S.bar(arc(.36, j / 12 * Math.PI), arc(1, j / 12 * Math.PI), .13); } }
    for (const d of ds) { const c = at(d), room = roomAt(c[0] + nx, c[1] + ny, R), grand = !partition && !room; if (!partition && room) continue; const D = { u: c[0], v: c[1], y: R.base, n: [nx, ny], w: [wx, wy], grand }; doors.push(D); doorway(D, inside); }
  };

  /** A doorway: columns, a round arch with a band of iron scrolls, a glazed fan in its shoulders; a grand one has a glass porch before it. */
  const doorway = (D) => {
    const r = doorW / 2, sp = D.y + doorH - r, at = (x, out, y) => P(D.u + D.w[0] * x + D.n[0] * out, D.v + D.w[1] * x + D.n[1] * out, y), n = 28, old = S.glowAt; S.glowAt = () => .62;
    const arch = (R, out, w, h = w) => { const A = [at(-R, out, D.y)]; for (let k = 0; k <= n; k++) { const t = k / n * Math.PI; A.push(at(-Math.cos(t) * R, out, sp + Math.sin(t) * R)); } A.push(at(R, out, D.y)); S.line(A, w, h); return A; };
    const front = (out, big) => { S.color(WHITE); const A = arch(r, out, .42, .5); arch(r - 1.35, out, .16); bulbs(A.map((p) => p.clone().addScaledVector(V(...[at(0, 1, 0).sub(at(0, 0, 0))].flatMap((q) => [q.x, q.y, q.z])), .3)), { every: .42, size: .13, twinkle: .1 });
      for (let k = 0; k < 15; k++) { const t = (k + .5) / 15 * Math.PI, cx = -Math.cos(t) * (r - .68), cy = sp + Math.sin(t) * (r - .68), C = []; for (let j = 0; j <= 10; j++) { const a = j / 10 * TAU; C.push(at(cx + Math.cos(a) * .55, out, cy + Math.sin(a) * .55)); } S.line(C, .09); S.bar(at(cx - Math.cos(t) * .55, out, cy + Math.sin(t) * .55), at(cx + Math.cos(t) * .55, out, cy - Math.sin(t) * .55), .06); }
      for (const s of [-1, 1]) { const q = at(s * (r + .1), out, 0); S.color(big ? STONE : WHITE); S.lathe(q.x, D.y - .3, q.z, [[0, .75], [.5, .75], [.6, .5], [1, .42], [6.6, .36], [6.9, .62], [7.3, .66], [7.35, 0]], 12); } };
    // the shoulders between the arch and the wall's square opening
    for (const s of [-1, 1]) for (let k = 0; k < 8; k++) { const x0 = s * r * k / 8, x1 = s * r * (k + 1) / 8, y = (x) => sp + Math.sqrt(Math.max(0, r * r - x * x)), a = at(x0, 0, y(x0)), b = at(x1, 0, y(x1)), c = at(x1, 0, D.y + doorH), d = at(x0, 0, D.y + doorH); if (s > 0) pane(a, b, c, d); else pane(b, a, d, c); S.color(WHITE); if (k) S.bar(a, d, .09); }
    S.color(WHITE); S.bar(at(-r, 0, D.y + doorH), at(r, 0, D.y + doorH), .4, .5); front(0, false);
    if (D.grand) {
      // as deep as the road's bend allows: its columns keep well off the riders' line
      let deep = 5.2; while (deep > 1.4 && [-1, 1].some((s) => [deep, deep / 2].some((o) => ctx.off(D.u + D.w[0] * s * r + D.n[0] * o, D.v + D.w[1] * s * r + D.n[1] * o) < 5.4))) deep -= .2; const bays = deep > 4 ? [[0, deep / 2], [deep / 2, deep]] : [[0, deep]]; for (const [, o] of bays) front(o, true); const B = 16; for (const [o0, o1] of bays) for (let k = 0; k < B; k++) { const t0 = k / B * Math.PI, t1 = (k + 1) / B * Math.PI, q = (t, o) => at(-Math.cos(t) * r, o, sp + Math.sin(t) * r); pane(q(t0, o0), q(t0, o1), q(t1, o1), q(t1, o0), 1); if (k % 2 === 0) S.bar(q(t0, o0), q(t0, o1), .13); }
      // over the porch: a sunrise of iron, the name, a wreath's ring of light
      const y = sp + r + .35, o = deep; S.color(WHITE); S.bar(at(-r - .8, o, y), at(r + .8, o, y), .6, .5); S.bar(at(-r - .8, o, y + 2.1), at(r + .8, o, y + 2.1), .4, .35); D.sign = { p: at(0, o + .24, y + 1.15), w: 13.2, h: 1.45, out: at(0, 1, 0).sub(at(0, 0, 0)) };
      S.color('#1f4a3c'); { const a = at(-r - .3, o, y + 1.1), b = at(r + .3, o, y + 1.1); S.glowAt = () => .1; S.bar(a, b, .3, 1.7); S.glowAt = () => .62; } S.color(WHITE);
      const yy = y + 2.3; for (const [R, w] of [[5.4, .3], [3.7, .14], [1.6, .2]]) { const A = []; for (let k = 0; k <= 18; k++) { const t = k / 18 * Math.PI; A.push(at(-Math.cos(t) * R, o, yy + Math.sin(t) * R * .8)); } S.line(A, w); if (w > .25) bulbs(A.map((p) => p.clone().add(V(0, .25, 0))), { every: .36, size: .14, twinkle: .1 }); } for (let k = 0; k <= 12; k++) { const t = k / 12 * Math.PI; S.bar(at(-Math.cos(t) * 1.6, o, yy + Math.sin(t) * 1.28), at(-Math.cos(t) * 5.4, o, yy + Math.sin(t) * 4.32), .1); }
      S.color(GOLD); const f = at(0, o, 0); S.lathe(f.x, yy + 4.2, f.z, [[0, .3], [.4, .5], [.8, .2], [2.4, .04]], 8); for (const s of [-1, 1]) { const q = at(s * (r + .5), o, 0); S.lathe(q.x, y + .3, q.z, [[0, .3], [.3, .55], [1, .62], [1.2, .3], [2.6, .03]], 8); }
    }
    S.glowAt = old;
  };

  for (const R of F.rooms) {
    base = R.base; const vault = R.roof === 'vault', c = [[R.u0, R.v0], [R.u1, R.v0], [R.u1, R.v1], [R.u0, R.v1]]; for (let e = 0; e < 4; e++) { wall(c[e], c[(e + 1) % 4], R, { gable: vault && e % 2 === 1, top: R.top, rise: R.riseM ?? 14 }); yield; }
    if (vault) vaultRoof(R); else domeRoof(R); yield;
  }
  for (const [a, b] of spec.partitions || []) { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], A = roomAt(m[0] + .3, m[1] + .3) || F.rooms[0], B = roomAt(m[0] - .3, m[1] - .3) || A; wall(a, b, { ...A, base: Math.max(A.base, B.base) }, { partition: true, top: Math.min(A.top, B.top) }); yield; }

  function vaultRoof(R) {
    const n = 14, rise = R.riseM ?? 14, was = S.glowAt, L = R.u1 - R.u0, ribs = Math.round(L / 6), arc = (k) => { const t = k / n * Math.PI; return [(R.v0 + R.v1) / 2 - Math.cos(t) * (R.v1 - R.v0) / 2, R.top + Math.sin(t) * rise]; };
    for (let j = 0; j < ribs; j++) { const u0 = R.u0 + L * j / ribs, u1 = R.u0 + L * (j + 1) / ribs; S.glowAt = () => .62; for (let k = 0; k < n; k++) { const [v0, y0] = arc(k), [v1, y1] = arc(k + 1); set((u0 + u1) / 2, Math.max(R.v0 + 1, Math.min(R.v1 - 1, v0))); pane(P(u0, v0, y0), P(u1, v0, y0), P(u1, v1, y1), P(u0, v1, y1), 1); S.color(WHITE); if (k < n - 1) S.bar(P(u0, v1, y1), P(u1, v1, y1), k % 2 ? .2 : .1); } }
    for (let j = 0; j <= ribs * 2; j++) { const u = R.u0 + L * j / ribs / 2, big = j % 2 === 0, A = []; set(Math.max(R.u0 + 1, Math.min(R.u1 - 1, u)), (R.v0 + R.v1) / 2); for (let k = 0; k <= n; k++) { const [v, y] = arc(k); A.push(P(u, v, y)); } S.color(WHITE); S.line(A, big ? .4 : .12, big ? .55 : .14);
      if (big && j && j < ribs * 2) { const B = A.map((p, k) => { const [v, y] = arc(k), f = .985; return P(u, (R.v0 + R.v1) / 2 + (v - (R.v0 + R.v1) / 2) * f, R.top + (y - R.top) * f - .15); }); bulbs(B, { every: .62, size: .1 }); } }
    // the ridge: a copper roll with a cresting of iron spears
    const mv = (R.v0 + R.v1) / 2, y = R.top + rise; S.color(COPPER); S.bar(P(R.u0, mv, y + .25), P(R.u1, mv, y + .25), .8, .5); S.color(WHITE); for (let u = R.u0 + .6; u < R.u1; u += 1.2) { S.bar(P(u, mv, y + .5), P(u, mv, y + 1.5), .09); S.bar(P(u - .5, mv, y + .5), P(u, mv, y + 1.15), .06); S.bar(P(u + .5, mv, y + .5), P(u, mv, y + 1.15), .06); } S.bar(P(R.u0, mv, y + 1), P(R.u1, mv, y + 1), .06); bulbs([P(R.u0, mv, y + 1.6), P(R.u1, mv, y + 1.6)], { every: 1.2, size: .13 }); S.glowAt = was;      // (the roof's ribs hold their light to the ridge: from the path they are what says "glass house")
  }

  function domeRoof(R) {
    const D = R.dome, [cu, cv] = D.c, r = D.r, y1 = R.top + D.hipM, y2 = y1 + D.drumM, segs = 32, ring = (rr, y, a) => P(cu + Math.cos(a) * rr, cv + Math.sin(a) * rr, y); set(cu, cv); base = R.base;
    const edge = (a) => { const dx = Math.cos(a), dy = Math.sin(a), t = Math.min(dx > 0 ? (R.u1 - cu) / dx : dx < 0 ? (R.u0 - cu) / dx : 1e9, dy > 0 ? (R.v1 - cv) / dy : dy < 0 ? (R.v0 - cv) / dy : 1e9); return P(cu + dx * t, cv + dy * t, R.top); };
    S.glowAt = (y) => .62 + .3 * Math.exp(-Math.max(0, y - R.base) / 26);
    for (let k = 0; k < segs * 2; k++) { const a0 = k / segs / 2 * TAU, a1 = (k + 1) / segs / 2 * TAU; pane(edge(a0), edge(a1), ring(r, y1, a1), ring(r, y1, a0), 1); S.color(WHITE); S.bar(edge(a0), ring(r, y1, a0), k % 4 ? .1 : .34); }
    for (let k = 0; k < segs; k++) { const a0 = k / segs * TAU, a1 = (k + 1) / segs * TAU, am = (a0 + a1) / 2, h = D.drumM; pane(ring(r, y1, a0), ring(r, y1, a1), ring(r, y2, a1), ring(r, y2, a0)); S.color(WHITE); S.bar(ring(r, y1, a0), ring(r, y2, a0), .5); S.bar(ring(r, y1, am), ring(r, y2 - h * .2, am), .12); S.bar(ring(r + .1, y1 + h * .32, a0), ring(r + .1, y1 + h * .32, a1), .16);
      const A = []; for (let j = 0; j <= 8; j++) { const t = j / 8; A.push(ring(r + .1, y2 - h * .34 + Math.sin(t * Math.PI) ** .65 * h * .24, a0 + (a1 - a0) * t)); } S.line(A, .2); S.bar(ring(r + .2, y1, a0), ring(r + .2, y1, a1), .7, .8); S.color('#e9e2d2'); S.bar(ring(r + .5, y2, a0), ring(r + .5, y2, a1), 1.2, .7); S.color(COPPER); S.bar(ring(r + .7, y2 + .5, a0), ring(r + .7, y2 + .5, a1), 1, .3); S.color(WHITE); const f = ring(r + .9, y2 + .6, a0); S.bar(f, f.clone().add(V(0, 1.4, 0)), .12); }
    const nr = 12, top = 78 * Math.PI / 180, dp = (e, a) => ring(r * Math.cos(e), y2 + .6 + D.riseM * Math.sin(e), a);
    for (let j = 0; j < nr; j++) for (let k = 0; k < segs; k++) { const e0 = top * j / nr, e1 = top * (j + 1) / nr, a0 = k / segs * TAU, a1 = (k + 1) / segs * TAU; pane(dp(e0, a0), dp(e0, a1), dp(e1, a1), dp(e1, a0), .6); S.color(WHITE); const big = k % 2 === 0, w = (big ? .6 : .17) * (1 - .5 * j / nr); S.bar(dp(e0, a0), dp(e1, a0), w, w * 1.3); if (j) S.bar(dp(e0, a0), dp(e0, a1), j % 3 ? .1 : .28); }
    for (let k = 0; k < segs; k += 2) { const A = []; for (let j = 0; j <= nr; j++) A.push(dp(top * j / nr, k / segs * TAU).add(V(0, .5, 0))); bulbs(A, { every: .85, size: .16, twinkle: .15 }); } { const A = [], B = []; for (let k = 0; k <= 64; k++) { A.push(ring(r + 1.2, y2 + .9, k / 64 * TAU)); B.push(ring(r - .7, y1 + .2, k / 64 * TAU)); } bulbs(A, { every: .7, size: .16 }); bulbs(B, { every: .5, size: .14 }); }
    // the lantern: columns, a little copper dome that comes to a point, a gilt finial
    const lr = r * Math.cos(top), ly = y2 + .6 + D.riseM * Math.sin(top), lh = D.lanternM; for (let k = 0; k < 16; k++) { const a0 = k / 16 * TAU, a1 = (k + 1) / 16 * TAU; pane(ring(lr, ly, a0), ring(lr, ly, a1), ring(lr, ly + lh, a1), ring(lr, ly + lh, a0)); S.color(WHITE); S.bar(ring(lr, ly, a0), ring(lr, ly + lh, a0), .28); } const o = P(cu, cv, 0); S.color('#e9e2d2'); S.lathe(o.x, ly, o.z, [[-.4, lr + 1.1], [.4, lr + 1], [.4, lr]], 24); S.lathe(o.x, ly + lh, o.z, [[-.2, lr + .2], [0, lr + 1], [.5, lr + .8]], 24); S.color(COPPER); S.lathe(o.x, ly + lh + .5, o.z, [[0, lr + .8], [1.5, lr + .6], [3.4, lr * .72], [5, lr * .4], [6.6, lr * .2], [9, .3]], 24); S.color(GOLD); S.lathe(o.x, ly + lh + 9.3, o.z, [[0, .3], [.6, .9], [1.4, .9], [2, .25], [7, .04]], 10);
    { const A = []; for (let k = 0; k <= 32; k++) A.push(ring(lr + 1.1, ly + lh + .3, k / 32 * TAU)); bulbs(A, { every: .5, size: .18 }); } R.domeC = [cu, cv]; R.domeR = r; R.domeY = y2; R.drumY = y1; R.lanternY = ly + lh * .5;
  }
  return { S, G, doors };
}
