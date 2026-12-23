// A square of mirrored glass: towers and low blocks pleated with sharp prows, a pinnacle on every one. [pittsburgh second polish, 22 Dec 2026]
// (owner's choice: "PPG Place as mirrored glass")
//
//   "cityBlocks": { "glass": [{ "ring": [[lat, lon], …], "h": m, "tiers": [[inset m, up to 0–1 of h], …], "arcade": m }], "glassTree": { lat, lon, h } }
//   glassPlace(chunk, K, list, { toLocal, heightAt, low })        into the city's chunks: the mirror itself is the facade shader's (city-blocks.js MIRROR), no pass and no draw call of its own
import * as THREE from '../../../../vendor/three.js';

const TY = 10, PANE = 1.45, STOREY = 3.9;
const area2 = (p) => p.reduce((t, [x, z], i) => { const [u, w] = p[(i + 1) % p.length]; return t + x * w - u * z; }, 0);
/** where the prows stand along a wall L m long: an even number of bays between them        pure */
export const prows = (L, step = 7.2) => { const n = Math.max(1, Math.round(L / step)); return Array.from({ length: n - 1 }, (_, i) => (i + 1) * L / n); };

export function glassPlace(chunk, { Skin, inset }, list, { toLocal, heightAt, low = false }) {
  const white = new THREE.Color('#ffffff'), silver = new THREE.Color('#8f9bac'), snow = new THREE.Color('#eef2fa'), O = [0, 0, 0, 0];
  for (const [k, q] of list.entries()) {
    let ring = q.ring.map(([la, lo]) => { const p = toLocal(la, lo); return [p.x, p.z]; }); if (area2(ring) < 0) ring.reverse(); const cx = ring.reduce((t, p) => t + p[0], 0) / ring.length, cz = ring.reduce((t, p) => t + p[1], 0) / ring.length, S = chunk(cx, cz).skin, sd = (k * .37 + .13) % 1; let y = Infinity, yT = -Infinity;
    for (const [x, z] of ring) { const h = heightAt(x + (x - cx) * .05, z + (z - cz) * .05); if (Number.isFinite(h)) { y = Math.min(y, h); yT = Math.max(yT, h); } } if (!Number.isFinite(y)) continue; y = Math.max(y, yT - .6);
    const wall = (a, e, y0, y1, u0, gh, lit = 0, base = y0) => S.wall(a[0], a[1], e[0], e[1], y0, y1, base, white, silver, [TY, sd, STOREY, PANE], [gh, lit, .7, 0], u0);
    const spire = (x, z, w, y0, h, rot) => {      // a glass pinnacle: a short shaft, four steep faces, lit from its foot
      const P = [0, 1, 2, 3].map((i) => { const a = rot + Math.PI / 4 + i * Math.PI / 2; return [x + Math.cos(a) * w * .707, z + Math.sin(a) * w * .707]; }), sh = h * .16;
      for (let i = 0; i < 4; i++) { const a = P[i], e = P[(i + 1) % 4]; wall(a, e, y0, y0 + sh, 0, 0, .55); const nx = (e[1] - a[1]) / w, nz = -(e[0] - a[0]) / w, n = [nx * .98, .2, nz * .98], H = h - sh; [[a[0], y0 + sh, a[1], 0, 0], [x, y0 + h, z, w / 2, H], [e[0], y0 + sh, e[1], w, 0]].forEach(([px, py, pz, u, v]) => S.v(px, py, pz, n, white, silver, [u, v, w, H], [TY, sd, 2.6, w / 2 + .001], [0, .55, .7, 0])); }
    };
    let foot = y; const tiers = q.tiers || [[0, 1]]; let R = ring;
    tiers.forEach(([d, f], ti) => {
      if (d) R = inset(ring, d) || R; const y0 = foot, y1 = y + q.h * f, D = ti ? 1.1 : 1.5, N = R.length, rise = 1.6;
      R.forEach((a, i) => {
        const e = R[(i + 1) % N], L = Math.hypot(e[0] - a[0], e[1] - a[1]); if (L < 1) return; const ux = (e[0] - a[0]) / L, uz = (e[1] - a[1]) / L, nx = uz, nz = -ux, P = (u, o) => [a[0] + ux * u + nx * o, a[1] + uz * u + nz * o], gh = ti ? 0 : q.arcade || 0, at = prows(L), step = L / (at.length + 1), h = D * .95;
        // glass between the prows; a stone foot under all of it
        const edge = [0, ...at, L]; for (let j = 0; j + 1 < edge.length; j++) { const u0 = edge[j] + (j ? h : 0), u1 = edge[j + 1] - (j + 2 < edge.length ? h : 0); if (ti) wall(P(u0, 0), P(u1, 0), y0 - .2, y1, u0, 0, 0, y0); else { wall(P(u0, 0), P(u1, 0), y0, y1, u0, gh); S.wall(...P(u0, .02), ...P(u1, .02), y0 - 6, y0 + .22, y0, silver, silver, [0, sd, 1, 1], O); }
          spire(...P((edge[j] + edge[j + 1]) / 2, -.45), .8, y1, low ? 1.6 : 2.7, Math.atan2(uz, ux)); }
        for (const u of at) { const A = P(u - h, 0), T = P(u, D), E = P(u + h, 0), l = Math.hypot(h, D), y9 = ti ? y0 - .2 : y0 + (gh ? gh : 0); wall(A, T, y9, y1 + rise, 0, 0, 0, y0); wall(T, E, y9, y1 + rise, l, 0, 0, y0); if (gh) { S.flat([A, E, T], y9, silver, false); const p = P(u, D * .4); S.prism([[-.42, -.42], [.42, -.42], [.42, .42], [-.42, .42]].map(([m, o]) => [p[0] + ux * m + nx * o, p[1] + uz * m + nz * o]).reverse(), y0 - 3, y9, silver, false); } S.flat([A, T, E].reverse(), y1 + rise, snow); spire(...P(u, D * .42), 1.55, y1 + rise, ti ? 5 : 6.2, Math.atan2(uz, ux)); }
      });
      // a turret at every corner
      R.forEach((b, i) => { const a = R[(i + N - 1) % N], e = R[(i + 1) % N], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / l1, uz = (b[1] - a[1]) / l1, w = ti ? 2.6 : 3.4, cr = (b[0] - a[0]) * (e[1] - b[1]) - (b[1] - a[1]) * (e[0] - b[0]); if (cr <= 0) return; const l2 = Math.hypot(e[0] - b[0], e[1] - b[1]) || 1, ix = (-ux + (e[0] - b[0]) / l2), iz = (-uz + (e[1] - b[1]) / l2), m = Math.hypot(ix, iz) || 1, x = b[0] + ix / m * w * .5, z = b[1] + iz / m * w * .5, Q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, o]) => [x + (ux * p - uz * o) * w / 2, z + (uz * p + ux * o) * w / 2]), top = y1 + (ti ? 3 : 4.4);
        Q.forEach((p, j) => wall(p, Q[(j + 1) % 4], y0 - (ti ? .2 : 0), top, j * w, 0, 0, y0)); spire(x, z, w * .96, top, ti ? 7 : 9.5, Math.atan2(uz, ux)); });
      S.flat(R, y1, snow); foot = y1;
    });
    if (q.crown) { const o = R.reduce((t, p) => [t[0] + p[0] / R.length, t[1] + p[1] / R.length], [0, 0]); spire(...o, q.crown[0], foot, q.crown[1], .3); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; spire(o[0] + Math.cos(a) * q.crown[0] * .95, o[1] + Math.sin(a) * q.crown[0] * .95, 2, foot, q.crown[1] * .5, a); } }
  }
}
