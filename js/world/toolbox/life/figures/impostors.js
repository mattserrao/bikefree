// Crowd impostors (race-day crowds plan, 27 Nov): the figures kit photographed once at load into a small atlas, so a
// crowd of thousands draws as one card per person instead of a skinned figure each.
//
// The atlas holds paint weights, not colours (palette-masked): two RGBA textures, every texel the share of the shirt,
// trousers, skin, hair, flag cloth, shin and forearm at that spot, times a baked shade, and the coverage. A card's
// shader paints it from its own palette, so one atlas gives every look (the orange crowd at Dutch Corner too), long or
// short trousers and sleeves by the person. Shoes, eyes and props weigh nothing and draw dark.
//
// Cells: POSES × FRAMES (a clip's loop in 4 steps) × ANGLES (seen from 0°, 45°, 90°, 135° and 180° off their front;
// the other side is the mirror image). 64 × 128 px each, 1.5 × 3 m (room for a raised flag).
//
//   const atlas = bakeCrowdAtlas(renderer)       { tex0, tex1, rows, dispose() } (null without a renderer)
//   const mat = impostorMaterial(atlas, { uTime, near, farM })    near: { value: Vector4(cam x, y, z, radius) } — cards
//                                                                  inside the radius are dropped (drawn as 3D figures)
//   POSE_OF[clip]                                 the atlas pose for a figures clip (CLIP), or -1
import * as THREE from '../../../../../vendor/three.js';
import { CLIP, FIT, posedFigure, randomLook } from './people.js';
import { randomSequence } from '../../core/random.js';
import { anchor } from '../../core/shader-patch.js';
import { PERSON_GLSL, PERSON_UNIFORMS, LIFT } from './person-light.js';   // [crowd light, 18 Dec] the light a person has as a card and, at the hand-off, as a figure

export const POSES = ['idle', 'look', 'photo', 'cheer', 'wave', 'clap', 'flag', 'sit'];
export const POSE_OF = Object.fromEntries(Object.entries(CLIP).map(([name, i]) => [i, POSES.indexOf(name)]));
export const FRAMES = 4, ANGLES = 5, COLS = 16, CELL_PX = [64, 128], CELL_M = [1.5, 3];
// [people v2] photographed in three outlines (a shirt and trousers; a skirt and long hair; a jacket and a hat), so a person keeps their shape when they come near. To pay for it, poses that hardly
// move have fewer frames: POSE_AT[pose] = [its first row, its frames]
export const OUTLINES = 3, POSE_FRAMES = { idle: 2, look: 2, photo: 1, sit: 1 }, POSE_AT = []; export let POSE_ROWS = 0; for (const p of POSES) { const n = POSE_FRAMES[p] || FRAMES; POSE_AT.push([POSE_ROWS, n]); POSE_ROWS += n; }
const CELLS = OUTLINES * POSE_ROWS * ANGLES, ROWS = Math.ceil(CELLS / COLS);
const RIG_FRAMES = 24;   // (the figures kit's keyframes per loop)

/** The flag a flag pose holds (as race-day.js hangs it on a person): a pole and a cloth, the cloth waving by frame. */
function flagGeometry(frame) {
  const cloth = new THREE.PlaneGeometry(.9, .6, 6, 1).translate(.45 - .27, 2.45, .12), P = cloth.attributes.position;
  for (let i = 0; i < P.count; i++) { const u = (P.getX(i) + .27) / .9; P.setZ(i, P.getZ(i) + Math.sin(frame / FRAMES * 6.283 + u * 5) * .12 * u); }
  cloth.computeVertexNormals();
  const pole = new THREE.CylinderGeometry(.015, .015, 1.6, 4).translate(-.27, 1.95, .12);
  const ch = (g, a0, a1) => { const n = g.attributes.position.count; g.setAttribute('aCh0', new THREE.Float32BufferAttribute(new Array(n).fill(a0).flat(), 4)); g.setAttribute('aCh1', new THREE.Float32BufferAttribute(new Array(n).fill(a1).flat(), 4)); return g; };
  return [ch(cloth.toNonIndexed(), [0, 0, 0, 0], [1, 0, 0, 0]), ch(pole.toNonIndexed(), [0, 0, 0, 0], [0, 0, 0, 0])];
}

/** Photograph the figures into the atlas with the world's renderer (state restored after). */
export function bakeCrowdAtlas(renderer, { small = false } = {}) {
  if (!renderer?.setRenderTarget) return null;
  const [cw, ch] = small ? CELL_PX.map((v) => v * .75) : CELL_PX, W = COLS * cw, H = ROWS * ch;
  const opts = { depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter };
  const targets = [new THREE.WebGLRenderTarget(W, H, opts), new THREE.WebGLRenderTarget(W, H, opts)];
  const pass = { value: 0 };
  // the shade: light from above and in front (the figure's frame), soft enough to read from any side
  const mat = new THREE.ShaderMaterial({
    uniforms: { uPass: pass, ...PERSON_UNIFORMS }, side: THREE.DoubleSide, blending: THREE.NoBlending,
    vertexShader: 'attribute vec4 aCh0; attribute vec4 aCh1; varying vec4 v0; varying vec4 v1; varying vec3 vN; void main() { v0 = aCh0; v1 = aCh1; vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `${PERSON_GLSL}
      uniform float uPass; varying vec4 v0; varying vec4 v1; varying vec3 vN;
      void main() {
        vec3 n = normalize(vN) * (gl_FrontFacing ? 1. : -1.);
        float shade = bfPersonShade(n);
        gl_FragColor = uPass < .5 ? vec4(v0.rgb * shade, 1.) : vec4(v0.a * shade, v1.r * shade, (v1.g + v1.b) * shade, v1.a * shade);
      }`,
  });
  // one adult in the middle of the kit's range: short hair, sleeves and long trousers (the masks pick them per card)
  const look = randomLook(randomSequence(77), { kids: 0, caps: 0, packs: 0, skirts: 0, jackets: 0, hoodies: 0, beanies: 0, longHair: 0 });
  Object.assign(look, { h: 1, g: 1, kid: false, hair: 1 });
  look.bits &= FIT.STYLE - 1;   // (short hair: the style bits cleared)
  const base = (look.bits & ~(FIT.CAP | FIT.PACK | FIT.JACKET | FIT.HOOD | FIT.BEANIE | FIT.LONG_HAIR | FIT.SKIRT | FIT.PROP)) | FIT.SLEEVES | FIT.LONG_PANTS;
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-CELL_M[0] / 2, CELL_M[0] / 2, CELL_M[1], 0, .1, 100);
  const r = renderer, prev = { target: r.getRenderTarget(), autoClear: r.autoClear, color: r.getClearColor(new THREE.Color()), alpha: r.getClearAlpha(), scissor: r.getScissorTest() };
  const meshes = [];
  const LOOKS = [{ top: 'shirt', legs: 'chinos', tail: null, hat: null }, { top: 'blouse', legs: 'slim', tail: 'skirt', hat: null, fem: true }, { top: 'rain', legs: 'chinos', tail: null, hat: 'beanie' }];
  for (let o = 0; o < OUTLINES; o++) POSES.forEach((pose, pi) => {
    const nf = POSE_AT[pi][1]; for (let f = 0; f < nf; f++) {
      look.bits = base | (o === 1 ? FIT.LONG_HAIR : 0) | (pose === 'photo' ? FIT.PROP : 0);
      const parts = [posedFigure({ ...look, ...LOOKS[o] }, CLIP[pose], { frame: Math.round(f * RIG_FRAMES / nf), lod: 'mid', channels: true }), ...(pose === 'flag' ? flagGeometry(f) : [])];
      meshes.push({ cell: (o * POSE_ROWS + POSE_AT[pi][0] + f) * ANGLES, parts: parts.map((g) => new THREE.Mesh(g, mat)) });
    }
  });
  r.setClearColor(0x000000, 0); r.autoClear = false;
  targets.forEach((rt, k) => {
    pass.value = k;
    rt.texture.generateMipmaps = true;
    r.setRenderTarget(rt); r.setScissorTest(false); r.setViewport(0, 0, W, H); r.clear(true, true, false);
    rt.texture.generateMipmaps = false;   // (built once, with the last photo)
    r.setScissorTest(true);
    meshes.forEach(({ cell, parts }, m) => {
      for (const p of parts) scene.add(p);
      for (let a = 0; a < ANGLES; a++) {
        const c = cell + a, x = (c % COLS) * cw, y = Math.floor(c / COLS) * ch, th = a * Math.PI / (ANGLES - 1);
        cam.position.set(Math.sin(th) * 20, 0, Math.cos(th) * 20); cam.lookAt(0, 0, 0);
        if (m === meshes.length - 1 && a === ANGLES - 1) rt.texture.generateMipmaps = true;
        r.setRenderTarget(rt); r.setViewport(x, y, cw, ch); r.setScissor(x, y, cw, ch);
        r.render(scene, cam);
      }
      for (const p of parts) scene.remove(p);
    });
  });
  r.setScissorTest(prev.scissor); r.autoClear = prev.autoClear; r.setClearColor(prev.color, prev.alpha); r.setRenderTarget(prev.target);
  const sz = new THREE.Vector2(); r.getSize(sz); r.setViewport(0, 0, sz.x, sz.y);
  for (const { parts } of meshes) for (const p of parts) p.geometry.dispose();
  mat.dispose();
  return { tex0: targets[0].texture, tex1: targets[1].texture, rows: ROWS, bytes: W * H * 4 * 2 * 4 / 3, dispose: () => targets.forEach((t) => t.dispose()) };
}

/** Pack a colour (0–1 channels) into one float: 8 bits a channel (exact in a float32). */
export const packColor = (c) => Math.round(c.r * 255) * 65536 + Math.round(c.g * 255) * 256 + Math.round(c.b * 255);

/**
 * The cards' material: a unit quad per person (instance data, 16 floats: x, y, z, yaw | height, girth, pose, phase |
 * shirt, trousers, skin, hair | flag, outfit bits (1 sleeves, 2 long trousers), clip loops per second, 0), turned to
 * the camera about its vertical axis, the atlas cell picked by the view angle and the clip's step. Lit as the ground
 * is (normal up), no shadow cast. near.w: cards closer than this are dropped; farM: and farther than this.
 */
export function impostorMaterial(atlas, { uTime, near, farM = 400, flags = null, flagCount = 1, wear = false }) {
  const m = new THREE.MeshStandardMaterial({ roughness: .9, metalness: 0 });
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, PERSON_UNIFORMS, { uTime, uCrowdNear: near, uCrowdFar: { value: farM }, tCrowd0: { value: atlas.tex0 }, tCrowd1: { value: atlas.tex1 }, ...(flags ? { tFlags: { value: flags } } : {}) });
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), `#include <common>
        ${PERSON_GLSL}
        flat varying float vShare;
        uniform float uTime; uniform vec4 uCrowdNear; uniform float uCrowdFar;
        attribute vec4 iPos; attribute vec4 iLook; attribute vec4 iCol; attribute vec4 iExtra;
        varying vec2 vAUv; varying vec4 vACell; varying vec3 vShirt; varying vec3 vPants; varying vec3 vSkin; varying vec3 vHair; varying vec3 vFlag; varying vec2 vFit; varying float vPat;
        vec3 bfUnpack(float f) { return vec3(floor(f / 65536.), mod(floor(f / 256.), 256.), mod(f, 256.)) / 255.; }`)
      .replace(anchor('#include <beginnormal_vertex>'), `
        // [13 Dec] lit as the 3D figures' fronts are: a normal turned to the viewer and tipped up, not straight up. Lit as
        // the ground, the cards drew pale and bright in a low sun while the near 3D figures were in their own shade, so a
        // crowd "lit up" in a wave as the rider rode into it (owner, 13 Dec)
        vec3 bfToC = cameraPosition - (modelMatrix * vec4(iPos.xyz, 1.)).xyz;
        vec3 objectNormal = bfPersonNormal(bfToC);`)
      .replace(anchor('#include <begin_vertex>'), `vec3 transformed;
        {
          vec3 o = iPos.xyz; float yaw = iPos.w;
          vec3 toCam = cameraPosition - (modelMatrix * vec4(o, 1.)).xyz;
          vec2 d = normalize(toCam.xz + vec2(1e-5));
          float th = atan(dot(d, vec2(cos(yaw), -sin(yaw))), dot(d, vec2(sin(yaw), cos(yaw))));   // off their front, + to their left
          float a = clamp(floor(abs(th) / ${(Math.PI / (ANGLES - 1)).toFixed(6)} + .5), 0., ${ANGLES - 1}.);
          float nf = floor(iExtra.y / 8.), rate = iExtra.z, base = iLook.z;   // (how many frames the pose has)
          // [fans and animation, 30 Dec 2026] calm until the rider comes near, everyone in his own time; a third are never quiet (who cheers, waves or claps: the others keep what they do)
          { float sd = fract(iLook.w * 91.7), row = mod(iLook.z, ${POSE_ROWS}.); if (row > ${(POSE_AT[3][0] - .5).toFixed(1)} && row < ${(POSE_AT[6][0] - .5).toFixed(1)} && sd < .66 && length(toCam) > 38. + 34. * fract(iLook.w * 37.3)) { base = iLook.z - row + (sd < .4 ? ${POSE_AT[0][0]}. : ${POSE_AT[1][0]}.); nf = 2.; rate *= .4; } }
          float fr = floor(fract(uTime * rate + iLook.w) * nf);
          float cell = (base + fr) * ${ANGLES}. + a;
          float ux = position.x + .5;
          if (th < 0.) ux = 1. - ux;   // the other side: the mirror image
          vec2 c0 = vec2(mod(cell, ${COLS}.), floor(cell / ${COLS}.));
          vAUv = vec2((c0.x + ux) / ${COLS}., (c0.y + position.y) / ${ROWS}.);
          vACell = vec4(c0 / vec2(${COLS}., ${ROWS}.), (c0 + 1.) / vec2(${COLS}., ${ROWS}.));   // the cell's bounds in the atlas
          vec3 right = vec3(d.y, 0., -d.x);
          transformed = o + right * (position.x * ${CELL_M[0].toFixed(2)} * iLook.y) + vec3(0., position.y * ${CELL_M[1].toFixed(2)} * iLook.x, 0.);
          float dist = length(toCam);
          vShare = bfCardShare(dist, uCrowdNear.w);
          if (vShare <= 0. || dist > uCrowdFar) transformed = o;   // (collapsed: drawn as a 3D figure, or too far)
          vShirt = bfUnpack(iCol.x); vPants = bfUnpack(iCol.y); vSkin = bfUnpack(iCol.z); vHair = bfUnpack(iCol.w); vFlag = bfUnpack(iExtra.x); vPat = iExtra.w;
          vFit = vec2(mod(iExtra.y, 2.), mod(floor(iExtra.y / 2.), 2.));
          { float pt = mod(floor(iExtra.y / 4.), 2.); vShirt = bfShirtFar(vShirt, pt > .5 ? fract(iLook.w * 3.17 + iLook.y * 11.3 + iLook.x * 5.1) : -1.); vPants = mix(vec3(dot(vPants, vec3(.3, .59, .11))), vPants, .84) * .95; }   // (as the wardrobe's cloth is drawn)
        }`);
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>
        ${PERSON_GLSL}
        flat varying float vShare;
        uniform sampler2D tCrowd0; uniform sampler2D tCrowd1;${flags ? ' uniform sampler2D tFlags;' : ''}
        varying vec2 vAUv; varying vec4 vACell; varying vec3 vShirt; varying vec3 vPants; varying vec3 vSkin; varying vec3 vHair; varying vec3 vFlag; varying vec2 vFit; varying float vPat;`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        {
          if (bfDoor(gl_FragCoord.xy) >= vShare) discard;   // (the dissolve into the 3D figure: the pixels it doesn't take)
          // [fix 3 Dec] never read a neighbouring cell. The cells touch (no gutter), so a plain texture2D near a card's
          // edge filtered in the next cell's texels — at its top, the bottom row of the cell above: that pose's shoes,
          // which weigh nothing and draw black. With mip levels (the cards a few tens of metres off) the reach grows,
          // and with the clip's step, the view angle and the distance it came and went: black specks over the heads.
          // The level is picked here and the lookup clamped half a texel (of the coarser level used) inside the cell;
          // the mips never straddle cells (64 × 128 px cells, power-of-two sizes, levels up to 5).
          vec2 tsz = vec2(textureSize(tCrowd0, 0)), gu = dFdx(vAUv) * tsz, gv = dFdy(vAUv) * tsz;
          float lod = clamp(.5 * log2(max(max(dot(gu, gu), dot(gv, gv)), 1e-8)), 0., 5.);
          vec2 hp = exp2(ceil(lod)) * .5 / tsz, uv = clamp(vAUv, vACell.xy + hp, vACell.zw - hp);
          vec4 a0 = textureLod(tCrowd0, uv, lod), a1 = textureLod(tCrowd1, uv, lod);
          if (a0.a < .5) discard;
          a0.rgb /= a0.a; a1 /= a0.a;
          vec3 shin = vFit.y > .5 ? vPants : vSkin, fore = vFit.x > .5 ? vShirt : vSkin;
          // [ascenso polish, 12 Dec] a striped flag (instance pattern): the cloth's height in the card (2.2–2.75 m of 3 m)
          // picks the stripe — Colombia's yellow over blue over red (2:1:1), Cali's blue, red, white, red, green (3:1:3:1:3)
          vec3 flagC = vFlag;
          // ([route polish, 18 Dec] pattern 10 + n: the scene's own flag n, drawn from the same little atlas as the front row's — a Japanese or a
          //  Norwegian flag was one plain colour on the cards, most often white: a blank placard)
          ${flags ? `if (vPat > 9.5) {
            vec2 fc = (vAUv - vACell.xy) / (vACell.zw - vACell.xy); float fu = clamp((fc.x * ${CELL_M[0].toFixed(2)} - ${(CELL_M[0] / 2 - .27).toFixed(3)}) / .9, .02, .98);
            flagC = textureLod(tFlags, vec2((floor(vPat + .5) - 10. + fu) / ${flagCount}., clamp((fc.y * ${CELL_M[1].toFixed(2)} - 2.15) / .6, .03, .97)), 0.).rgb;
          } else` : ''} if (vPat > .5) {
            float ft = clamp(((vAUv.y - vACell.y) / (vACell.w - vACell.y) - .73) / .19, 0., 1.);
            if (vPat < 1.5) flagC = ft > .5 ? vec3(.973, .637, .008) : ft > .25 ? vec3(0., .04, .29) : vec3(.617, .006, .018);
            else if (vPat > 2.5) flagC = ft > .5 ? vec3(.15, .45, .78) : vec3(.9);   // Valle del Cauca: celeste over white
            else { float k = (1. - ft) * 11.; flagC = k < 3. ? vec3(0., .02, .25) : k < 4. ? vec3(.62, .01, .02) : k < 7. ? vec3(.9) : k < 8. ? vec3(.62, .01, .02) : vec3(.003, .195, .045); }
          }
          diffuseColor.rgb = a0.r * vShirt + a0.g * vPants + a0.b * vSkin + a1.r * vHair + a1.g * flagC + a1.b * ((vAUv.y - vACell.y) / (vACell.w - vACell.y) < .205 ? shin : fore) + a1.a;   // (below the knee, or the forearm)
          diffuseColor.rgb *= ${LIFT};
        }`);
  };
  m.customProgramCacheKey = () => `bf-crowd-impostor-8${flags ? `-flags${flagCount}` : ''}`;
  return m;
}
