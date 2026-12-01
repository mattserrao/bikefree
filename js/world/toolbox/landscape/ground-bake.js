// [route-perf C, 30 Nov 2026] The baked ground map (user: "do A, B and C" — the route maps' ground shader was ~40 % of
// the frame on Hetch Hetchy, Alpe d'Huez, Going-to-the-Sun and Big Sur). The ground's colour, seen from above, painted
// once into two maps round the rider and read back on the ground past the near band, where the full shader ran ~100
// texture reads a pixel:
//   level 0: 1 m texels over 1024 m (the rider's ±512 m), read out to ~450 m
//   level 1: 4 m texels over 4096 m (±2 km), read beyond
// Each map is a toroidal window (world x, z → texel by x / extent, wrapped): as the rider moves, its window steps on
// (64 m / 256 m at a time) and only the strip that came into it is painted; the strip is cleared at once (its alpha 0:
// the ground draws itself live there until it's painted). A ground patch built, rebuilt or dropped repaints its square.
// Painting is spread over frames (a budget of texels a frame). The cliffs and the near band always draw live
// (surfaces.js BF_GBAKE): a top-down map has no texels on a vertical face.
//
//   const gb = new GroundBake(renderer, material, uniforms, { size })   material: makeGroundMaterial(…, { bake: true })
//   gb.patches(changed)      [{x, z, size}] built or dropped since the last call
//   gb.tick(cx, cz, meshes, budgetTexels)   meshes: the ground's pooled meshes
//   gb.dispose()
import * as THREE from '../../../../vendor/three.js';

const LEVELS = [{ extent: 1024, step: 64, dist: 300 }, { extent: 4096, step: 256, dist: 900 }];
const CHUNK = 256;   // texels: the largest square painted in one draw

export class GroundBake {
  /** uniforms: the ground's own object, given bfGB0/1 and bfGBW0/1 here (read by the ground material). */
  constructor(renderer, material, uniforms, { size = 1024 } = {}) {
    this.renderer = renderer; this.material = material; this.N = size;
    this.bakeDist = material.userData.bakeDist;
    this.levels = LEVELS.map((L, k) => {
      const rt = new THREE.WebGLRenderTarget(size, size, { depthBuffer: false, stencilBuffer: false });
      const t = rt.texture;
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace;
      t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4;
      const win = new THREE.Vector4(0, 0, L.extent, 0);
      uniforms[`bfGB${k}`] = { value: t }; uniforms[`bfGBW${k}`] = { value: win };
      return { ...L, rt, win, texel: L.extent / size, at: null, queue: [], cleared: false };
    });
    this.camera = new THREE.Camera(); this.camera.matrixAutoUpdate = false;
    this.camera.updateProjectionMatrix = () => {};   // (three calls it once on a reversed-depth renderer; ours is set by hand)
    this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false;
    this.proxies = new Map();   // pooled mesh → a stand-in drawn with the bake material
    this.stats = { painted: 0, texels: 0, queued: 0 };
  }

  /** A patch built, rebuilt or dropped: repaint its square on both maps. */
  patches(list) { for (const p of list) for (const L of this.levels) L.queue.push([p.x, p.z, p.x + p.size, p.z + p.size]); }

  tick(cx, cz, meshes, budgetTexels = CHUNK * CHUNK * 2) {
    const r = this.renderer;
    for (const L of this.levels) this._follow(L, cx, cz);
    if (!this.levels.some((L) => L.queue.length)) return;
    this._stage(meshes);
    const prev = { target: r.getRenderTarget(), auto: r.autoClear, shadow: r.shadowMap.autoUpdate, alpha: r.getClearAlpha(), color: r.getClearColor(new THREE.Color()) };
    r.autoClear = false; r.shadowMap.autoUpdate = false; r.setClearColor(0x000000, 0);
    let left = budgetTexels;
    try {
      for (const L of this.levels) {
        while (L.queue.length && left > 0) {
          const rect = this._clip(L, L.queue.shift());
          if (!rect) continue;
          const [x0, z0, x1, z1] = rect, T = L.texel;
          // big squares a chunk at a time (the rest back on the queue)
          if ((x1 - x0) / T > CHUNK || (z1 - z0) / T > CHUNK) {
            const sx = Math.min(x1, x0 + CHUNK * T), sz = Math.min(z1, z0 + CHUNK * T);
            if (sx < x1) L.queue.unshift([sx, z0, x1, z1]);
            if (sz < z1) L.queue.unshift([x0, sz, sx, z1]);
            this._paint(L, x0, z0, sx, sz); left -= ((sx - x0) / T) * ((sz - z0) / T);
          } else { this._paint(L, x0, z0, x1, z1); left -= ((x1 - x0) / T) * ((z1 - z0) / T); }
        }
      }
    } finally {
      r.setRenderTarget(prev.target); r.autoClear = prev.auto; r.shadowMap.autoUpdate = prev.shadow; r.setClearColor(prev.color, prev.alpha);
    }
    this.stats.queued = this.levels.reduce((n, L) => n + L.queue.length, 0);
  }

  /** The window steps with the rider: the strips that came in are cleared now (drawn live) and queued. */
  _follow(L, cx, cz) {
    const ox = Math.floor(cx / L.step) * L.step - L.extent / 2, oz = Math.floor(cz / L.step) * L.step - L.extent / 2;
    if (L.at && L.at[0] === ox && L.at[1] === oz) return;
    const E = L.extent, old = L.at;
    L.at = [ox, oz]; L.win.set(ox, oz, E, 1);
    const fresh = [];
    if (!old || Math.abs(ox - old[0]) >= E || Math.abs(oz - old[1]) >= E) fresh.push([ox, oz, ox + E, oz + E]);
    else {
      // the window minus the old one: a strip in x (full height) and one in z (the rest of the width)
      if (ox > old[0]) fresh.push([old[0] + E, oz, ox + E, oz + E]); else if (ox < old[0]) fresh.push([ox, oz, old[0], oz + E]);
      const xa = Math.max(ox, old[0]), xb = Math.min(ox + E, old[0] + E);
      if (oz > old[1]) fresh.push([xa, old[1] + E, xb, oz + E]); else if (oz < old[1]) fresh.push([xa, oz, xb, old[1]]);
    }
    // the queue: drop what left the window, then the new strips first (nearest the rider's way)
    L.queue = L.queue.filter((q) => this._clip(L, q));
    const r = this.renderer, prev = r.getRenderTarget(), alpha = r.getClearAlpha(), color = r.getClearColor(new THREE.Color());
    r.setClearColor(0x000000, 0);
    for (const q of fresh) { for (const piece of this._pieces(L, q)) this._clear(L, piece); L.queue.unshift(q); }
    r.setRenderTarget(prev); r.setClearColor(color, alpha);
  }

  /** A rect cut to the window, snapped to the texel grid; null if nothing is left. */
  _clip(L, [x0, z0, x1, z1]) {
    if (!L.at) return null;
    const T = L.texel, [ox, oz] = L.at, E = L.extent;
    const a = Math.floor(Math.max(x0, ox) / T) * T, b = Math.floor(Math.max(z0, oz) / T) * T;
    const c = Math.ceil(Math.min(x1, ox + E) / T) * T, d = Math.ceil(Math.min(z1, oz + E) / T) * T;
    return c > a && d > b ? [a, b, c, d] : null;
  }

  /** A world rect (inside the window) as texel rects on the wrapped map: one to four. */
  _pieces(L, [x0, z0, x1, z1]) {
    const N = this.N, T = L.texel, out = [];
    const tx = ((Math.round(x0 / T) % N) + N) % N, tz = ((Math.round(z0 / T) % N) + N) % N;
    const w = Math.round((x1 - x0) / T), h = Math.round((z1 - z0) / T);
    const xs = tx + w > N ? [[tx, N - tx, x0], [0, tx + w - N, x0 + (N - tx) * T]] : [[tx, w, x0]];
    const zs = tz + h > N ? [[tz, N - tz, z0], [0, tz + h - N, z0 + (N - tz) * T]] : [[tz, h, z0]];
    for (const [px, pw, wx] of xs) for (const [pz, ph, wz] of zs) out.push({ px, pz, pw, ph, wx, wz, ww: pw * T, wh: ph * T });
    return out;
  }

  _clear(L, p) {
    const r = this.renderer, rt = L.rt;
    rt.viewport.set(p.px, p.pz, p.pw, p.ph); rt.scissor.set(p.px, p.pz, p.pw, p.ph); rt.scissorTest = true;
    r.setRenderTarget(rt); r.clear(true, false, false);
    rt.scissorTest = false;
  }

  _paint(L, x0, z0, x1, z1) {
    const r = this.renderer, rt = L.rt, cam = this.camera;
    this.bakeDist.value = L.dist;
    for (const p of this._pieces(L, [x0, z0, x1, z1])) {
      // world (x, z) of the piece → clip −1…1 across the piece's texels (z up the map: the ground reads v = z / extent)
      cam.projectionMatrix.set(2 / p.ww, 0, 0, -2 * p.wx / p.ww - 1, 0, 0, 2 / p.wh, -2 * p.wz / p.wh - 1, 0, 0, 0, 0, 0, 0, 0, 1);
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      rt.viewport.set(p.px, p.pz, p.pw, p.ph); rt.scissor.set(p.px, p.pz, p.pw, p.ph); rt.scissorTest = true;
      r.setRenderTarget(rt); r.clear(true, false, false);
      r.render(this.scene, cam);
      rt.scissorTest = false;
      this.stats.painted++; this.stats.texels += p.pw * p.ph;
    }
  }

  /** The pooled ground meshes' stand-ins (same geometry, the bake material), kept in step with the pools. */
  _stage(meshes) {
    const seen = new Set();
    for (const m of meshes) {
      seen.add(m);
      let s = this.proxies.get(m);
      if (!s) { s = new THREE.Mesh(m.geometry, this.material); s.frustumCulled = false; s.matrixAutoUpdate = false; this.proxies.set(m, s); this.scene.add(s); }
      s.geometry = m.geometry; s.matrixWorld.copy(m.matrixWorld);
    }
    for (const [m, s] of this.proxies) if (!seen.has(m)) { this.scene.remove(s); this.proxies.delete(m); }
  }

  dispose() {
    for (const L of this.levels) L.rt.dispose();
    this.scene.clear(); this.proxies.clear();
  }
}
