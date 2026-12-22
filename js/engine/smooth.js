// Faceted models made smooth: corners whose faces meet at less than about 50° share one normal, so a planter's leaves or a
// boulder turn round while a wall keeps its edges.
const CREASE = Math.cos((52 * Math.PI) / 180);
export function smoothNormals(g) {
  const P = g?.attributes?.position, N = g?.attributes?.normal; if (!P?.count || !N || g.userData.smooth) return 0; g.userData.smooth = 1; if (!(P.array || P.data?.array)?.length || !(N.array || N.data?.array)?.length) return 0;
  const n = P.count, at = new Map(), nx = new Float32Array(n * 3); g.boundingSphere || g.computeBoundingSphere(); const q = 1 / Math.max(1e-4, Math.min(.004, (g.boundingSphere?.radius || 1) * 1e-3));
  for (let i = 0; i < n; i++) { const k = `${Math.round(P.getX(i) * q)},${Math.round(P.getY(i) * q)},${Math.round(P.getZ(i) * q)}`, a = at.get(k); nx[i * 3] = N.getX(i); nx[i * 3 + 1] = N.getY(i); nx[i * 3 + 2] = N.getZ(i); if (a) a.push(i); else at.set(k, [i]); }
  let turned = 0; for (const a of at.values()) { if (a.length < 2 || a.length > 64) continue; for (const i of a) { const x = nx[i * 3], y = nx[i * 3 + 1], z = nx[i * 3 + 2]; let sx = 0, sy = 0, sz = 0; for (const j of a) { const u = nx[j * 3], v = nx[j * 3 + 1], w = nx[j * 3 + 2]; if (u * x + v * y + w * z > CREASE) { sx += u; sy += v; sz += w; } } const l = Math.hypot(sx, sy, sz) || 1; if (sx * x + sy * y + sz * z < l * .9999) { N.setXYZ(i, sx / l, sy / l, sz / l); turned++; } } }
  if (turned) N.needsUpdate = true; return n;
}
