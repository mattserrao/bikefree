// A city's landmarks, bridges and stadiums from one baked file, drawn with the city's own walls. [pittsburgh, 21 Dec 2026]
// (made from the free-ride map's models: tools/bake_pittsburgh_landmarks.mjs → models/pittsburgh/landmarks.json)
//
//   "cityBlocks": { "baked": { "file": "models/pittsburgh/landmarks.json", "skip": ["dippy"], "scale": { "ppg-place": 1.1 } } }
//   const L = await loadBaked(cfg, { toLocal })     L.covers(x, z): a mapped building that one of them replaces
//   L.add(chunk, K, { heightAt, low, near })         into the city's chunks: windows by the facade shader, no draw call of their own     L.lights: [{ x, y, z, size, color }]
import * as THREE from '../../../../vendor/three.js';

const bytes = (t, T) => { const b = Uint8Array.from(atob(t), (c) => c.charCodeAt(0)); return new T(b.buffer); };
const inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };
const BAY = { 1: [3.9, 3.1], 2: [3.9, 3.3], 4: [3.8, 3], 8: [3.4, 3.1] };      // a storey, a bay

export async function loadBaked(cfg, { toLocal }) {
  const data = await (await fetch(new URL(`../../../../${cfg.file}`, import.meta.url))).json(), skip = new Set(cfg.skip || []);
  const items = Object.entries(data.assets).filter(([id]) => !skip.has(id)).map(([id, a]) => { const p = toLocal(a.lat, a.lon); return { id, ...a, x: p.x, z: p.z, rings: (a.claims || []).map((r) => r.map(([la, lo]) => { const q = toLocal(la, lo); return [q.x, q.z]; })) }; });
  const L = { items, lights: [], covers: (x, z) => items.some((q) => Math.abs(q.x - x) < 300 && Math.abs(q.z - z) < 300 && q.rings.some((r) => inside(x, z, r))) };
  L.add = (chunk, { Skin }, { heightAt, near = () => 0, low = false }) => {
    const c = new THREE.Color(), dark = new THREE.Color('#2b2f33'), snow = new THREE.Color('#eef2fa');
    for (const q of items) {
      const d = near(q.x, q.z) - Math.max(...q.half); if (d > (low ? 1200 : 3200)) continue;
      const k = cfg.scale?.[q.id] || 1, P = bytes(q.p, Int16Array), N = bytes(q.n, Int8Array), C = bytes(q.c, Uint8Array), F = bytes(q.f, Int16Array); let y0 = q.yAbs || 0;
      if (!q.yAbs) { y0 = Infinity; const [a, b] = q.half; for (const [i, j] of [[0, 0], [-.7, -.7], [.7, -.7], [.7, .7], [-.7, .7]]) { const h = heightAt(q.x + a * i, q.z + b * j); if (Number.isFinite(h)) y0 = Math.min(y0, h); } if (!Number.isFinite(y0)) continue; }
      q.y = y0; const S = (q.tris > 4000 ? chunk(q.x + 1e6, q.z) : chunk(q.x, q.z)).skin;      // (the big ones a mesh of their own)
      for (let i = 0; i < q.tris; i++) {
        const w = F[i] > 0 ? q.walls[F[i] - 1] : null, i9 = i * 9, plain = !w, lit = F[i] < 0;
        for (let j = 0; j < 3; j++) {
          const o = i9 + j * 3, x = P[o] / q.s * k, y = P[o + 1] / q.s * k, z = P[o + 2] / q.s * k, n = [N[o] / 127, N[o + 1] / 127, N[o + 2] / 127]; c.setRGB(C[o] / 255, C[o + 1] / 255, C[o + 2] / 255, THREE.SRGBColorSpace);
          if (cfg.snow && plain && !lit && n[1] > .5) c.lerp(snow, Math.min(1, (n[1] - .5) * 3));
          if (w) { const [ty, sd, ux, uz, u0, W, v0, H] = w, [fh, bw] = BAY[ty] || BAY[2], n1 = Math.max(1, Math.round(W * k / bw)); S.v(q.x + x, y0 + y, q.z + z, n, c, dark, [(x / k * ux + z / k * uz - u0) * k, (y / k - v0) * k, W * k, H * k], [ty, sd, fh, W * k / n1], [0, .5, .7, 0]); }
          else S.v(q.x + x, y0 + y, q.z + z, n, c, dark, [q.x + x, q.z + z, 1, 1], lit ? [-3, 0, 1, 1] : [0, 0, 1, 1], [0, 0, 0, 0]);
        }
      }
      for (const [x, y, z, size, color] of q.lights) L.lights.push({ x: q.x + x * k, y: y0 + y * k, z: q.z + z * k, size, color, id: q.id });
    }
  };
  return L;
}
