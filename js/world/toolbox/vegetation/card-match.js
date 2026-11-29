// [tree-match 29 Nov] Cards matched to their grown models (user, 29 Nov: "trees are dark and then pop in up close or
// are lit up close" — chose "Match card to model"): on the Erie Canal a roadside tree's photo card and its grown model
// came out different colours at the swap (with the sun behind, card sRGB 69,71,29 against the model's 66,80,45; facing
// the sun the cards brighter, their trunks lit gold). The photos are taken once, under the bake's own light; the models
// are lit live. So, once the world's lights are known (and again whenever they change: the time of day), every atlas
// entry is drawn both ways — its grown model and its card — under copies of the world's lights, from four sides set by
// the sun (sun behind the camera, either side, the sun ahead), and the card given the colour gain that brings its mean
// to the model's from each side (impostor-material.js uGain: the shader blends front, side and back by the view).
//
//   calibrateCards(engine)          measure and set the gains (one batched draw and one read back, behind a frame)
//   calibrateCards(engine, false)   measure only, with the gains as they are: the residual (card ÷ model) per entry
import * as THREE from '../../../../vendor/three.js';
import { REACH } from './tree-engine.js';   // (used at call time only: the cycle is safe)

const CELL = 72;            // px: about a roadside tree's size on screen at its swap (~150 m)
const SIDES = 4;            // the sun behind the camera, to the right, ahead, to the left
const MIN_PX = 24;          // covered pixels a draw needs to count
// where the lone tree stands for its photos: far out of any map's baked light and the canopy map round the rider
const AT = { x: 20000.5, y: 0, z: -20000.5 };
let HALF = null;   // (half float → float, all 65536 of them: the read back is ~3 M texels)
const half = () => HALF ||= Float32Array.from({ length: 65536 }, (_, i) => THREE.DataUtils.fromHalfFloat(i));
const lum = (c) => c[0] * .2126 + c[1] * .7152 + c[2] * .0722;

/** Copies of the world's lights (directional, hemisphere, ambient) and its environment in a scene of their own: no shadows. */
function lightScene(root) {
  const scene = new THREE.Scene(), p = new THREE.Vector3(), q = new THREE.Vector3();
  // (and its environment light: the grown models take the scene's, at its intensity — a material's envMapIntensity
  //  counts only with its own envMap; without it the models came out ~1.35× darker here than in the world)
  scene.environment = root.environment; scene.environmentIntensity = root.environmentIntensity ?? 1;
  root.updateMatrixWorld();
  root.traverseVisible((o) => {
    if (!o.isLight) return;
    if (o.isDirectionalLight) {
      const d = new THREE.DirectionalLight(o.color, o.intensity);
      p.setFromMatrixPosition(o.matrixWorld); q.setFromMatrixPosition(o.target.matrixWorld);
      d.position.copy(p.sub(q).normalize().multiplyScalar(100)); scene.add(d, d.target);
    } else if (o.isHemisphereLight) {
      const h = new THREE.HemisphereLight(o.color, o.groundColor, o.intensity); h.position.setFromMatrixPosition(o.matrixWorld); scene.add(h);
    } else if (o.isAmbientLight) scene.add(new THREE.AmbientLight(o.color, o.intensity));
  });
  return scene;
}

/** A one-card copy of the engine's impostor geometry (its instance attributes for a lone tree at the origin). */
function cardGeometry(src) {
  const g = new THREE.InstancedBufferGeometry();
  g.setIndex(src.index); g.setAttribute('position', src.attributes.position); g.setAttribute('uv', src.attributes.uv);
  const at = (name, v) => g.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(v), v.length));
  at('iA', [0, 0, 0, 0]); at('iB', [1, 1, 0, 1]); at('iT', [-1e6]); at('iS', [-1e6, 1]); at('iL', [0, 0]); at('iH', [1, 1, 1]); at('iC', [0]);
  g.instanceCount = 1;
  return g;
}

/**
 * Draw every atlas entry as its model and its card from SIDES sides; returns per entry { key, row, model[k], card[k] }
 * (each side's mean linear colour, or null where too little was covered).
 */
function measure(engine, world = false) {
  const r = engine.renderer, U = engine.impMat.uniforms, sun = U.uSunNow.value;
  let root = engine.parent; while (root.parent) root = root.parent;
  const list = engine.entries.filter((e) => e.imp && e.pools[0]);
  if (!list.length) return [];
  const max = r.capabilities?.maxTextureSize || 4096, per = Math.max(1, Math.floor(max / CELL));
  const W = CELL * SIDES * 2, H = CELL * Math.min(list.length, per);
  let rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: true });
  const scene = world ? root : lightScene(root), cam = new THREE.PerspectiveCamera(30, 1, .5, 3000);
  const cardGeo = cardGeometry(engine.impGeo), card = new THREE.Mesh(cardGeo, engine.impMat); card.frustumCulled = false; card.layers.set(31);
  const I = new THREE.Matrix4(), white = new THREE.Color(1, 1, 1);
  const az = Math.atan2(sun.x, sun.z);
  const prev = { target: r.getRenderTarget(), autoClear: r.autoClear, color: r.getClearColor(new THREE.Color()), alpha: r.getClearAlpha(), scissor: r.getScissorTest(), shadow: r.shadowMap.autoUpdate };
  r.shadowMap.autoUpdate = false;
  const bg = root.background, lit = [];
  cam.layers.set(31); scene.traverse((o) => o.isLight && o.layers.enable(31));
  if (world) { root.background = null; root.traverse((o) => { if (o.isLight) { lit.push(o); o.layers.enable(31); } }); }
  const out = [];
  const read = (n) => {
    const px = new Uint16Array(W * H * 4);
    let ok = true;
    try { r.readRenderTargetPixels(rt, 0, 0, W, H, px); } catch { ok = false; }
    return ok ? px : null;
  };
  for (let b = 0; b < list.length; b += per) {
    const chunk = list.slice(b, b + per);
    r.setRenderTarget(rt); r.setClearColor(0x000000, 0); r.autoClear = false; r.setScissorTest(false); r.setViewport(0, 0, W, H); r.clear(); r.setScissorTest(true);
    chunk.forEach((e, j) => {
      const { half, top, row } = e.imp, size = Math.max(top, half * 2);
      // (seen from where it swaps — the models' detail fades with distance — through a lens that fills the cell with it)
      const D = Math.max(size * 2, (e.nearOnly ? engine.nearM * .75 : engine.nearM * REACH));
      cam.fov = THREE.MathUtils.radToDeg(2 * Math.atan(size * .56 / D)); cam.updateProjectionMatrix();
      const temp = [], fades = [];
      for (const im of e.pools[0]) {
        // (a lone model at the origin, steady: its pool's swap attribute is shared, so its first slot is set and put back)
        const fa = im.geometry.attributes.aFade; fades.push([fa, fa.array[0], fa.array[1]]); fa.array[0] = -1e6; fa.array[1] = 1; fa.needsUpdate = true;
        const m = new THREE.InstancedMesh(im.geometry, im.material, 1); m.layers.set(31); m.setMatrixAt(0, I); m.setColorAt(0, white); m.frustumCulled = false; temp.push(m);
      }
      const P = AT; cardGeo.attributes.iA.array.set([P.x, P.y, P.z, 0]); cardGeo.attributes.iA.needsUpdate = true; for (const m of temp) { m.setMatrixAt(0, new THREE.Matrix4().makeTranslation(P.x, P.y, P.z)); }
      const ib = cardGeo.attributes.iB; ib.array.set([half * 2, top, row, 1]); ib.needsUpdate = true;
      for (let k = 0; k < SIDES; k++) {
        // (k 0: the camera on the sun's side, looking away from it; k 2: looking into it)
        const a = az + k * Math.PI / 2;
        cam.position.set(P.x + Math.sin(a) * D, P.y + top * .45, P.z + Math.cos(a) * D); cam.lookAt(P.x, P.y + top * .45, P.z); cam.updateMatrixWorld();
        for (const [what, x] of [[temp, 0], [[card], 1]]) {
          for (const m of what) scene.add(m);
          const vx = (k * 2 + x) * CELL, vy = j * CELL;
          r.setViewport(vx, vy, CELL, CELL); r.setScissor(vx, vy, CELL, CELL);
          r.render(scene, cam);
          for (const m of what) scene.remove(m);
        }
      }
      for (const [fa, x, y] of fades) { fa.array[0] = x; fa.array[1] = y; fa.needsUpdate = true; }
      for (const m of temp) m.dispose();
    });
    const px = read();
    chunk.forEach((e, j) => {
      const res = { key: e.key, row: e.imp.row, model: [], card: [] };
      for (let k = 0; k < SIDES; k++) for (const x of [0, 1]) {
        let s0 = 0, s1 = 0, s2 = 0, n = 0;
        const H16 = half();
        if (px) for (let y = j * CELL; y < (j + 1) * CELL; y++) for (let xx = (k * 2 + x) * CELL; xx < (k * 2 + x + 1) * CELL; xx++) {
          const i = (y * W + xx) * 4, a = H16[px[i + 3]];
          if (a < .02) continue;
          s0 += H16[px[i]]; s1 += H16[px[i + 1]]; s2 += H16[px[i + 2]]; n++;
        }
        (x ? res.card : res.model)[k] = n >= MIN_PX ? [s0 / n, s1 / n, s2 / n] : null;
      }
      out.push(res);
    });
  }
  r.setScissorTest(prev.scissor); r.autoClear = prev.autoClear; r.setClearColor(prev.color, prev.alpha); r.setRenderTarget(prev.target);
  r.shadowMap.autoUpdate = prev.shadow;
  if (world) { root.background = bg; for (const o of lit) o.layers.disable(31); }
  const sz = new THREE.Vector2(); r.getSize(sz); r.setViewport(0, 0, sz.x, sz.y);
  rt.dispose(); rt = null; cardGeo.dispose();
  return out;
}

/** The gain that brings a card's mean colour to its model's: luminance within ×0.5–2, the hue within ×0.6–1.8 of that. */
function gainOf(m, c, hue = [.6, 1.8]) {
  if (!m || !c || lum(c) < 1e-4) return null;
  const gl = THREE.MathUtils.clamp(lum(m) / lum(c), .5, 2), lr = lum(m) / lum(c);
  return [0, 1, 2].map((i) => gl * THREE.MathUtils.clamp((m[i] / Math.max(c[i], 1e-4)) / lr, hue[0], hue[1]));
}

/**
 * Measure the cards against their models and (apply: true) set the gains; returns the per-entry report:
 * { key, gain: [front, side, back], residual: [per side, card ÷ model luminance] }.
 */
export function calibrateCards(engine, apply = true, world = false) {
  const tex = engine.impMat?.uniforms.uGain?.value; if (!tex) return [];
  const data = tex.image.data, saved = apply ? null : data.slice();
  if (apply) { data.fill(1); tex.needsUpdate = true; }
  const res = measure(engine, world), report = [];
  for (const e of res) {
    // ([render wave 3] phones, without the normal atlas: the brightness matched, the hue barely touched — the blue
    //  gain had greyed the fall crowns there)
    const hue = engine.normAtlas ? [.6, 1.8] : [.92, 1.08];
    const g = [0, 1, 2, 3].map((k) => gainOf(e.model[k], e.card[k], hue));
    const side = g[1] && g[3] ? g[1].map((v, i) => (v + g[3][i]) / 2) : g[1] || g[3];
    const set = [g[0], side, g[2]].map((v) => v || side || g[0] || g[2] || [1, 1, 1]);
    if (apply) set.forEach((v, k) => data.set([v[0], v[1], v[2], 1], (e.row * 3 + k) * 4));
    report.push({ key: e.key, lum: [0, 1, 2, 3].map((k) => [e.model[k], e.card[k]].map((c) => c ? +lum(c).toFixed(4) : null)), gain: set.map((v) => v.map((x) => +x.toFixed(3))), residual: [0, 1, 2, 3].map((k) => e.model[k] && e.card[k] ? +(lum(e.card[k]) / lum(e.model[k])).toFixed(3) : null) });
  }
  if (apply) tex.needsUpdate = true; else if (saved) data.set(saved);
  return report;
}
