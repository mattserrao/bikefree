// The street between a lap's end and its start, where the two lie apart on the same avenue (the finish looks up it). [paris treatment, 23 Dec 2026]
//   scene "avenue": { "link": { "left": 7, "right": 7, "walkL": 12, "walkR": 12 } }      roadLink(avenue, frameAt, end, cfg, heightAt) → a mesh of the avenue's own surface (avenue.js), or null
import { Surface, KIND } from './avenue.js';

export function roadLink(avenue, frameAt, end, cfg, heightAt) {
  const a = frameAt(end - .6), b = frameAt(.6); if (!a || !b || !avenue?.surface) return null; const L = Math.hypot(b.x - a.x, b.z - a.z), ux = (b.x - a.x) / (L || 1), uz = (b.z - a.z) / (L || 1); if (L < 4 || L > 600) return null; const n = Math.ceil(L / 6), S = new Surface(!!(cfg.one || cfg.skin)), wl = cfg.link.walkL ?? 12, wr = cfg.link.walkR ?? 12, l = cfg.link.left, r = cfg.link.right, K = .26, rows = [];
  for (let i = 0; i <= n; i++) { const t = i / n, x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t, y = a.y + (b.y - a.y) * t, h = heightAt(x, z); rows.push({ t, s: end + L * t, x, z, fx: ux, fz: uz, y: Math.max(y, i && i < n && Number.isFinite(h) ? h + .05 : -1e9) }); }
  const P = (q, d, up) => [q.x - q.fz * d, q.y + up, q.z + q.fx * d];
  for (let i = 0; i < n; i++) { const p = rows[i], q = rows[i + 1]; for (let k = 0; k < 4; k++) { const u = -l + (l + r) * k / 4, v = -l + (l + r) * (k + 1) / 4, R = (o, d) => [o.s, d, Math.min(l + d, r - d)]; S.quad(P(p, u, .11), P(q, u, .11), P(q, v, .11), P(p, v, .11), 0, 0, 0, 0, 0, false, [R(p, u), R(q, u), R(q, v), R(p, v)]); }
    for (const [d, w, sg] of [[l, wl, -1], [r, wr, 1]]) { if (!w) continue; const x = sg * d, e = sg * (d + w); S.quad(P(p, x, .04), P(q, x, .04), P(q, x, K), P(p, x, K), KIND.kerb, 0, 0, 0, 0); S.quad(P(p, x, K), P(q, x, K), P(q, e, K), P(p, e, K), KIND.walk, 0, 0, w, w); } }
  const G = S.r ? S.lean(avenue.surface, 'Avenue, from the line to the start') : [S.mesh(avenue.surface, 'Avenue, from the line to the start')]; avenue.group.add(...G); return G;
}
