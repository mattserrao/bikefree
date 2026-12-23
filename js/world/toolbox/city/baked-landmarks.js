// A city's landmarks, bridges and stadiums from one baked file, drawn with the city's own walls. [pittsburgh, 21 Dec 2026]
// (made from the free-ride map's models: tools/bake_pittsburgh_landmarks.mjs → models/pittsburgh/landmarks.bin.gz)
//
//   "cityBlocks": { "baked": { "file": "models/pittsburgh/landmarks.bin.gz", "skip": ["dippy"], "scale": { "ppg-place": 1.1 } } }
//   [pittsburgh second polish] "base": { id: y } the thing's own ground, for a model that has the river's height in it · "move": { id: [lat, lon] } · "repeat": { id: [{ dir: [x, z], by: m, along, up, dy }] } its spans again, further along · "lamps": { id: { least, k } } only its lamps of that size and more, k times as large
//   "cut": { id: [{ lat, lon, r, below: y }] } faces left out · "fine": true walls that reach the ground have a ground floor with doors · "uplit" with "pools": m between the lamps at a bridge's foot: light in pools, bright on the faces that look at the road
//   [third polish] "repeat": a whole one again at another place: { at: [lat, lon], turn: radians, k: size, dy } · "lanterns": [id]: its own lanterns left out (a street kit's stand there)
//   const L = await loadBaked(cfg, { toLocal })     L.covers(x, z): a mapped building that one of them replaces
//   L.add(chunk, K, { heightAt, low, near })         into the city's chunks: windows by the facade shader, no draw call of their own     L.lights: [{ x, y, z, size, color }]
import * as THREE from '../../../../vendor/three.js';

/** The file (gzipped: a length, JSON, then the faces' numbers) as its words and its bytes. */
export async function readBaked(res) {
  let b = new Uint8Array(await res.arrayBuffer()); if (b[0] === 0x1f && b[1] === 0x8b) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const n = new DataView(b.buffer).getUint32(0, true); return { ...JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))), body: b.buffer, from: 4 + n };
}
/** a thing's corners back from the way they were squeezed (tools/bake_pittsburgh_landmarks.mjs squeeze)        pure */
export function places(b, n) { const T = n * 9, p = new Int16Array(T); for (let e = 0; e < 9; e++) for (let i = 0; i < n; i++) { const z = b[e * n + i] | b[T + e * n + i] << 8, d = z >>> 1 ^ -(z & 1); p[i * 9 + e] = d + (e < 3 ? i ? p[(i - 1) * 9 + e] : 0 : p[i * 9 + e % 3]); } return p; }
const inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };
const BAY = { 1: [3.9, 3.1], 2: [3.9, 3.3], 4: [3.8, 3], 8: [3.4, 3.1] };      // a storey, a bay

export async function loadBaked(cfg, { toLocal }) {
  const data = await readBaked(await fetch(new URL(`../../../../${cfg.file}`, import.meta.url))), skip = new Set(cfg.skip || []);
  const items = Object.entries(data.assets).filter(([id]) => !skip.has(id)).map(([id, a]) => { const p = toLocal(...(cfg.move?.[id] || [a.lat, a.lon])); return { id, ...a, x: p.x, z: p.z, rings: (a.claims || []).map((r) => r.map(([la, lo]) => { const q = toLocal(la, lo); return [q.x, q.z]; })) }; });
  const G = cfg.glass?.length ? await import('./glass-place.js') : null;      // ("glass": a square of mirrored towers, built here: glass-place.js)
  const L = { items, lights: [], covers: (x, z) => items.some((q) => Math.abs(q.x - x) < 300 && Math.abs(q.z - z) < 300 && q.rings.some((r) => inside(x, z, r))) };
  L.add = (chunk, { Skin, inset }, { heightAt, floorAt = heightAt, near = () => 0, low = false }) => {
    G?.glassPlace(chunk, { Skin, inset }, cfg.glass, { toLocal, heightAt, low });
    const c = new THREE.Color(), dark = new THREE.Color('#2b2f33'), ember = new THREE.Color(), low1 = new THREE.Color(), snow = new THREE.Color('#eef2fa');
    for (const q of items) {
      const d = near(q.x, q.z) - Math.max(...q.half); if (d > (low ? 1200 : 3200)) continue;
      const k = cfg.scale?.[q.id] || 1, T9 = q.tris * 9, P = places(new Uint8Array(data.body, data.from + q.at.p, T9 * 2), q.tris), F = new Int16Array(data.body, data.from + q.at.f, q.tris), N = new Int8Array(data.body, data.from + q.at.n, q.n1 ? T9 / 3 : T9), C = new Uint8Array(data.body, data.from + q.at.c, q.c1 ? T9 / 3 : T9); let y0 = q.yAbs || (cfg.base?.[q.id] ?? 0);
      if (!q.yAbs && cfg.base?.[q.id] == null) { y0 = Infinity; const [a, b] = q.half; for (const [i, j] of [[0, 0], [-.7, -.7], [.7, -.7], [.7, .7], [-.7, .7]]) { const h = heightAt(q.x + a * i, q.z + b * j); if (Number.isFinite(h)) y0 = Math.min(y0, h); } if (!Number.isFinite(y0)) continue; }
      const hot = cfg.uplit?.[q.id];      // ("uplit": { id: { y0, fadeM, color, top, k } }: steel that glows from its feet up)
      q.y = y0; const S = (q.tris > 4000 ? chunk(q.x + 1e6, q.z) : chunk(q.x, q.z)).skin;      // (the big ones a mesh of their own)
      const cuts = (cfg.cut?.[q.id] || []).map((t) => { const p = toLocal(t.lat, t.lon); return { ...t, x: p.x - q.x, z: p.z - q.z }; }), foot = new Map(); if (cfg.lanterns?.includes(q.id)) for (const [x, y, z, size] of q.lights) if (size < 3) cuts.push({ x, z, r: .8, below: 1e9, above: y0 + y - 1.3 });
      // a wall that comes down to the ground: how high its ground is, its first floor's height measured from there
      const footOf = (i, w, x, z, n) => { const key = F[i]; if (foot.has(key)) return foot.get(key); let g = null; if (cfg.fine && w[6] < 3.5 && w[7] > 7 && w[5] > 4) { const [, , ux, uz, u0, W] = w, m = u0 + W / 2 - (x * ux + z * uz), h = floorAt(q.x + x + ux * m + n[0] * 1.5, q.z + z + uz * m + n[2] * 1.5), fh = (BAY[w[0]] || BAY[2])[0]; if (Number.isFinite(h)) { const d = h - (y0 + w[6]); let gh = 4.9 - d; while (gh < 3.6) gh += fh; while (gh > 4.9 + fh) gh -= fh; g = [d, gh]; } } foot.set(key, g); return g; };
      for (const again of [null, ...(cfg.repeat?.[q.id] || [])]) for (let i = 0; i < q.tris; i++) {
        if (cuts.length) { const x = (P[i * 9] + P[i * 9 + 3] + P[i * 9 + 6]) / 3 / q.s, z = (P[i * 9 + 2] + P[i * 9 + 5] + P[i * 9 + 8]) / 3 / q.s, y = y0 + Math.min(P[i * 9 + 1], P[i * 9 + 4], P[i * 9 + 7]) / q.s; if (cuts.some((t) => Math.hypot(t.x - x, t.z - z) < t.r && y < t.below && y > (t.above ?? -1e9))) continue; }
        const w = F[i] > 0 ? q.walls[F[i] - 1] : null, i9 = i * 9, plain = !w, lit = F[i] < 0;
        for (let j = 0; j < 3; j++) {
          let x = P[i9 + j * 3] / q.s * k, y = P[i9 + j * 3 + 1] / q.s * k, z = P[i9 + j * 3 + 2] / q.s * k; const o = i9 + j * 3, on = q.n1 ? i * 3 : o, oc = q.c1 ? i * 3 : o, n = [N[on] / 127, N[on + 1] / 127, N[on + 2] / 127]; c.setRGB(C[oc] / 255, C[oc + 1] / 255, C[oc + 2] / 255, THREE.SRGBColorSpace);
          if (again?.at) { const p = again.p ||= toLocal(...again.at), c9 = Math.cos(again.turn || 0) * (again.k || 1), s9 = Math.sin(again.turn || 0) * (again.k || 1); [x, z] = [x * c9 + z * s9 + p.x - q.x, z * c9 - x * s9 + p.z - q.z]; y += again.dy || 0; } else if (again) { const [dx, dz] = again.dir, a = x * dx + z * dz, b = a * ((again.along || 1) - 1) + again.by, deck = again.deck ?? 0, Y = y0 + y - deck; x += dx * b; z += dz * b; y = deck - y0 + (Y > 0 ? Y * (again.up || 1) : Y) + (again.dy || 0) + (a * (again.along || 1)) * 0; }
          if (cfg.snow && plain && !lit && n[1] > .5) c.lerp(snow, Math.min(1, (n[1] - .5) * 3));
          if (hot?.pools && plain) {
            if (y0 + y > hot.y0 - 2.6 - (again ? 3 : 0)) { const [dx, dz] = hot.dir, a = x * dx + z * dz, b = -x * dz + z * dx, up = Math.max(0, y0 + y - hot.y0) / hot.fadeM, face = Math.max(0, (-n[0] * dz + n[2] * dx) * -Math.sign(b)), pool = .5 + .5 * Math.cos((a / hot.pools) * Math.PI * 2), g = (.05 + .95 * Math.exp(-up * 2.4)) * (.16 + .84 * face) * (.42 + .58 * pool) + (n[1] < -.5 ? .34 * Math.exp(-up * .8) : 0); c.copy(ember.set(hot.top)).lerp(low1.set(hot.color), Math.min(1, Math.exp(-up * 1.5))).multiplyScalar((hot.least ?? .03) + g * (hot.k ?? 1)); if (n[1] > .7) c.copy(snow).multiplyScalar(.09); }
            else { c.multiplyScalar(.5); S.v(q.x + x, y0 + y, q.z + z, n, c, dark, [q.x + x, q.z + z, 1, 1], [0, 0, 1, 1], [0, 0, 0, 0]); continue; }
          } else if (hot && plain) { const up = Math.max(0, y0 + y - hot.y0) / hot.fadeM, g = (.10 + 1.0 * Math.exp(-up * 2.2)) * (.62 + .38 * Math.abs(n[0] * .8 + n[2] * .6)) * (n[1] < -.5 ? 1.25 : 1); c.copy(ember.set(hot.top)).lerp(low1.set(hot.color), Math.min(1, Math.exp(-up * 1.1))).multiplyScalar(g * (hot.k ?? 1)); }
          if (w) { const [ty, sd, ux, uz, u0, W, v0, H] = w, G0 = footOf(i, w, x, z, n), [fh, bw] = BAY[ty] || BAY[2], n1 = Math.max(1, Math.round(W * k / bw)); S.v(q.x + x, y0 + y, q.z + z, n, c, dark, [(x / k * ux + z / k * uz - u0) * k, (y / k - v0) * k - (G0 ? G0[0] : 0), W * k, H * k], [ty, sd, fh, W * k / n1], [G0 ? G0[1] : 0, cfg.lit ?? .5, .7, 0]); }
          else S.v(q.x + x, y0 + y, q.z + z, n, c, dark, [q.x + x, q.z + z, 1, 1], lit || hot ? [-3, 0, 1, 1] : [0, 0, 1, 1], [0, 0, 0, 0]);
        }
      }
      const lamp = cfg.lamps?.[q.id]; for (const [x, y, z, size, color] of q.lights) if (!lamp || size >= lamp.least) L.lights.push({ x: q.x + x * k, y: y0 + y * k, z: q.z + z * k, size: size * (lamp?.k ?? 1), color, id: q.id });
    }
  };
  L.done = () => { data.body = null; };      // (its faces are in the city's chunks now)
  return L;
}
