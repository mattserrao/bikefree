// The rider + road bike modelled in Blender (tools/build_rider.py → models/rider.json + the atlases),
// animated here. One skinned mesh (one draw call): the app poses its bones every frame.
//   - wheels and crank spin; the shoes ride the pedals (with a little ankling); legs and arms are
//     two-bone IK (hip → ankle, shoulder → wrist on the hoods or the drops)
//   - four postures (the fourth: a sprint, out of the saddle with his hands in the drops), eased into one another: seated; standing and pumping on hard climbs (the bike
//     rocks under the rider, hips bob over the pushing leg); and the tuck on descents (flat back, hands
//     in the drops, knees in, pedals level when coasting)
//   - what triggers them: grade + effort (see POSTURE_RULES)
import { fitSeat, SEAT_GLSL } from './rider-seat.js';
import { looseGeometry, LOOSE_GLSL } from './rider-loose.js';
import * as THREE from '../../vendor/three.js';
import { MOBILE } from './graph/device.js';
import { EMOTES, HABITS } from './rider-emotes.js';
import { RiderHair, disposeHair } from './rider-hair.js';   // [rider body]
import { RiderHands, disposeHands } from './rider-hands.js';

const MODEL_URL = new URL('../../models/rider.json', import.meta.url);
const atlasUrl = (file) => new URL(`../../models/${file}`, import.meta.url);

// Stand on climbs of 7 % or more when pushing at least 90 % of FTP; tuck on descents of 4 % or more when
// coasting or soft-pedalling. Looser limits to stay in a posture (so it doesn't flicker), a minimum time
// in each, and standing in bouts like a real rider (sit for a while after ~20 s out of the saddle; bout and rest: a rider's own share of both).
export const POSTURE_RULES = {
  stand: { grade: 7, ftp: 0.9, keepGrade: 5.5, keepFtp: 0.75, maxS: 20, restS: 26 },      // (25 s up and 8 down had him standing three quarters of a climb)
  // [fans and animation, 30 Dec 2026] a sprint on any road but a steep one (there he stands on the hoods): from 1.5 × FTP held for most of a second, or from 1.15 for a rider who attacks (effort.push)
  sprint: { grade: 7, down: -5, ftp: 1.5, pushFtp: 1.15, keepFtp: 1.15, pushKeep: 1.0, holdS: .7, speed: 3, maxS: 24, restS: 9 },
  tuck: { grade: -4, ftp: 0.4, cadence: 30, speed: 6, keepGrade: -2.5, keepFtp: 0.55, keepSpeed: 4 },
  dwellS: 1.2,          // minimum time in a posture before changing
  easeS: 0.45,          // posture blend time constant
};

// Pose targets for each posture (model space, three.js axes: x = rider's left, y up, z forward; radians).
const POSTURES = {
  seated: { pelvis: [0, 0, 0], pelvisPitch: 0, chestPitch: 0, headPitch: 0, grip: 0, handPitch: 0, kneeIn: 0, elbowDown: 0 },
  standing: { pelvis: [0, 0.04, 0.22], pelvisPitch: -0.22, chestPitch: -0.1, headPitch: 0.04, grip: 0, handPitch: 0, kneeIn: 0, elbowDown: 0 },
  sprint: { pelvis: [0, 0.03, 0.17], pelvisPitch: 0.06, chestPitch: 0.17, headPitch: -0.04, grip: 1, handPitch: 0.25, kneeIn: 0.1, elbowDown: 0.1 },
  tuck: { pelvis: [0, -0.012, -0.035], pelvisPitch: 0.3, chestPitch: 0.46, headPitch: -0.1, grip: 1, handPitch: 0.25, kneeIn: 0.45, elbowDown: 0.6 },
};
const KEYS = ['seated', 'standing', 'sprint', 'tuck'];

// [1.3.1] The emotes and, since 30 Dec 2026, the riders' small habits: js/world/rider-emotes.js. The arms leave the bars only when it's safe: seated, the grade under EMOTE_RULES.grade,
// the power under EMOTE_RULES.ftp × FTP (a sprint or a steep climb waits; a wait too long drops it) — but for a win (force).
export { EMOTES };
export const EMOTE_RULES = { grade: 6, ftp: 1.2, waitS: 5, inS: 0.4, outS: 0.5, up: { pelvis: -0.42, chest: -0.9, head: -0.03, headUp: [0, -0.022, -0.062] } };   // (up: his back upright, his head over his shoulders)
const _yUp = new THREE.Vector3(0, 1, 0), _ev = new THREE.Vector3(), _ep = new THREE.Vector3();

/** A fresh posture state for stepPosture. */
export function postureState() {
  return { posture: 'seated', forced: null, since: 99, standFor: 0, restFor: 99, hot: 0 };
}

/**
 * Advance the posture state by dt seconds: seated | standing | sprint | tuck, from grade + effort (POSTURE_RULES).
 * effort = {grade (%), power (W), ftp (W), cadence (rpm), push: he attacks or sprints, bout, rest: his own way of standing on a climb (× the rule's), rise: he gets up for a moment to stretch (a hill)}; no effort, or stopped, means seated.
 */
export function stepPosture(st, effort, speed, dt) {
  st.since += dt;
  const cur = st.posture;
  const up = cur === 'standing' || cur === 'sprint'; if (up) st.standFor += dt; else st.restFor += dt;
  let want = 'seated';
  if (st.forced) want = st.forced;
  else if (effort && speed >= 0.5) {
    const ftp = effort.ftp > 0 ? effort.ftp : 250;
    const g = effort.grade ?? 0, p = effort.power ?? 0, cad = effort.cadence ?? 80;
    const S = POSTURE_RULES.stand, T = POSTURE_RULES.tuck, Z = POSTURE_RULES.sprint; st.hot = p >= (effort.push ? Z.pushFtp : Z.ftp) * ftp ? (st.hot || 0) + dt : 0;
    if (cur === 'standing' ? (g >= S.keepGrade && p >= S.keepFtp * ftp) : ((g >= S.grade && p >= S.ftp * ftp) || (effort.rise && g >= 1.5 && st.restFor > 6))) want = 'standing';
    else if (cur === 'standing' && effort.rise && g >= 1) want = 'standing';
    else if (g < Z.grade && g > Z.down && speed > Z.speed && (cur === 'sprint' ? p >= (effort.push ? Z.pushKeep : Z.keepFtp) * ftp : st.hot >= Z.holdS && cad > 30)) want = 'sprint';
    else if (cur === 'tuck' ? (g <= T.keepGrade && speed > T.keepSpeed && p < T.keepFtp * ftp)
      : (g <= T.grade && speed > T.speed && (p < T.ftp * ftp || cad < T.cadence))) want = 'tuck';
    // stand in bouts, like a real rider
    if (want === 'standing' && cur === 'standing' && st.standFor > S.maxS * (effort?.bout ?? 1)) want = 'seated';
    if (want === 'standing' && cur !== 'standing' && !effort?.rise && st.restFor < S.restS * (effort?.rest ?? 1)) want = 'seated';
    if (want === 'sprint' && (cur === 'sprint' ? st.standFor > Z.maxS : !up && st.restFor < Z.restS)) want = 'seated';
    if (want !== cur && st.since < POSTURE_RULES.dwellS) want = cur;
  }
  if (want !== cur) {
    const to = want === 'standing' || want === 'sprint'; if (to && !up) st.standFor = 0;
    if (up && !to) st.restFor = 0;
    st.posture = want; st.since = 0;
  }
  return st.posture;
}

function b64(s) {
  const bin = atob(s);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out.buffer;
}

/** [rider kit, 13 Dec] The model's parts, in its triangle order (rider.json "parts": triangles per part): each vertex
 *  tagged with its part (aPart) for the kit's slots, and each part's rest-pose box (the jersey's patterns span the trunk). */
export const PART_IDS = { Frame: 0, wheelR: 1, wheelF: 2, crank: 3, trunk: 4, head: 5, helmet: 6, legR: 7, legL: 8, handR: 9, handL: 10, footR: 11, footL: 12,
  tape: 13, wallF: 14, wallR: 15, cockpit: 16, fittings: 17 };   // ([1.3.0] the bar tape, the tyres' sidewalls, the cockpit, the frame's fittings)
/** [velodrome broadcast, 28 Dec 2026] The corners (from, to) of what a track bike does without, by model: the bottles and their cages, the brakes and discs, the derailleurs, the cassette, the chain that ran over them; the road helmet's shell. */
export const ROAD_ONLY = { rider: [[4877, 6730], [6795, 6869], [21010, 22413], [23458, 23781], [34473, 35450], [37187, 37207]],
  'frame-tt': [[1433, 1545], [1787, 1900], [2384, 2497], [2739, 2852], [3122, 3896], [4098, 4112], [4134, 4147], [4189, 4202], [4224, 4237], [4312, 4504]], 'wheels-disc': [[2880, 5039], [5236, 5303], [8407, 8986], [9344, 9407]] };
function tagParts(g, parts, model = null) {
  const idx = g.index.array, pos = g.attributes.position.array, part = new Uint8Array(g.attributes.position.count).fill(255);
  const boxes = {};
  let t = 0;
  for (const [name, n] of Object.entries(parts || {})) {
    const id = PART_IDS[name] ?? 254, b = boxes[name] = { min: [Infinity, Infinity, Infinity], max: [-Infinity, -Infinity, -Infinity] };
    for (let k = t * 3; k < (t + n) * 3; k++) {
      const v = idx[k]; part[v] = id;
      for (let a = 0; a < 3; a++) { const x = pos[v * 3 + a]; if (x < b.min[a]) b.min[a] = x; if (x > b.max[a]) b.max[a] = x; }
    }
    t += n;
  }
  for (const [a, b] of ROAD_ONLY[model] || []) for (let v = a; v <= b; v++) part[v] += 64;
  g.setAttribute('aPart', new THREE.BufferAttribute(part, 1));
  g.userData.partBox = boxes;
}

function buildGeometry(m) {
  const pos16 = new Int16Array(b64(m.pos));
  const pos = new Float32Array(pos16.length);
  for (let i = 0; i < pos.length; i++) pos[i] = pos16[i] / 4000;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(b64(m.nrm)), 3, true));
  g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(b64(m.uv)), 2, true));
  g.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint8Array(b64(m.skin)), 4));
  g.setAttribute('skinWeight', new THREE.BufferAttribute(new Uint8Array(b64(m.weights)), 4, true));
  g.setAttribute('aShade', new THREE.BufferAttribute(new Uint8Array(b64(m.shade)), 2, true));   // baked AO, specular strength
  g.setIndex(new THREE.BufferAttribute(m.idx32 ? new Uint32Array(b64(m.idx)) : new Uint16Array(b64(m.idx)), 1));
  g.computeBoundingSphere();
  return g;
}

/** The rider's rim light (user, 23 Nov: cheap wins — "rim light on rider"): the sun's colour, set by the world. */
export const RIDER_RIM = { value: new THREE.Color('#ffcf92') };
/** Semi-realistic shading: the atlas, baked AO, a gloss per vertex. The cartoon look leaves it alone.
 *  [rider] PBR (fidelity plan, step 9): lit by the sky's environment like the scenery; the per-vertex gloss (aShade.y)
 *  sets the roughness — matte fabric and skin, satin shoes and helmet — and a clearcoat on the glossiest parts (the bike's
 *  paint) catches the sky. */
/** [rider kit, 13 Dec] The kit's slots on the material (js/kit/catalog.js resolveKit → setKit): uKS = (on, pattern, the
 *  trunk's rest-pose height range); jersey colours A (main), B (side panels), P and Q (the pattern's), shorts, frame A
 *  (main) and B (accents), wheels — linear RGB. */
function kitUniforms() {
  const c = () => ({ value: new THREE.Color(0, 0, 0) });
  return { uTrack: { value: 0 }, uOffBar: { value: new THREE.Vector3(0, 0, 0) },   // (x, y: the right, the left hand off the bars: rider-hands.js draws it; z: a hat in the helmet's place)
    uKS: { value: new THREE.Vector4(0, 0, 0, 1) }, uJA: c(), uJB: c(), uJP: c(), uJQ: c(), uSh: c(), uFA: c(), uFB: c(), uWh: c(), uSk: { value: new THREE.Vector4(0, 0, 0, 0) }, uSv: { value: new THREE.Vector4(0, 0, 0, 0) }, uLg: { value: new THREE.Vector4(0, 0, 0, 0) },
    uHm: { value: new THREE.Vector4(0, 0, 0, 0) }, uSo: { value: new THREE.Vector4(0, 0, 0, 0) }, uSoY: { value: -1e3 }, uGl: { value: new THREE.Vector4(0, 0, 0, 0) },   // ([home, 14 Dec] the helmet's colour; socks: colour, the band's top)
    uLogo: { value: BLANK_LOGO }, uLogoOn: { value: 0 },
    // ([1.3.0] the bar tape: colour + on, its second colour + pattern; the tyres' sidewalls; the gloves; the frame's design)
    uTp: { value: new THREE.Vector4(0, 0, 0, 0) }, uTp2: { value: new THREE.Vector4(0, 0, 0, 0) }, uTy: { value: new THREE.Vector4(0, 0, 0, 0) },
    uGv: { value: new THREE.Vector4(0, 0, 0, 0) }, uFD: { value: 0 }, uZs: { value: new THREE.Vector4(0, 0, 0, 0) }, uZc: c() };   // ([rider kit, 13 Dec] a jersey's logo: chest and back decals)
}
const BLANK_LOGO = new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1); BLANK_LOGO.needsUpdate = true;
const LOGOS = {};
/** [rider kit, 13 Dec] A jersey logo's texture (models/logos/<name>.png, 512 × 256, transparent round the mark), loaded once. */
function logoTexture(name) {
  return LOGOS[name] ||= new Promise((resolve, reject) => {
    new THREE.TextureLoader().load(new URL(`../../models/logos/${name}.png`, import.meta.url).href, (t) => {
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; LOADED.add(t); resolve(t);
    }, undefined, () => { delete LOGOS[name]; reject(new Error(`logo ${name} failed to load`)); });
  });
}
const PATTERNS = { plain: 0, bands3: 1, hoops: 2, polka: 3, sash: 4, panel: 5, rainbow: 6, fade: 7, aguayo: 8, azulejo: 9, seigaiha: 10, meandros: 11, fern: 12, knit: 13, edelweiss: 14, protea: 15, wattle: 16, zellige: 17, palma: 18, cardon: 19, hairpins: 20, storm: 21, chequer: 22 };
const FRAME_DESIGNS = { plain: 0, fade: 1, splatter: 2, pearl: 3, twotone: 4, storm: 5 };   // [1.3.0]
const TAPE_PATTERNS = { plain: 0, twotone: 1, camo: 2 };

// [1.3.0] parts a bike variant replaces, by aPart (PART_IDS): x the frame, y the cockpit and its tape, z the front wheel
// and its tyre walls, w the rear's
// ([velodrome broadcast, 28 Dec 2026] and uTrack: what a track bike has not — bottles, brakes, gears — and what its helmet replaces: vertices tagged + 64, ROAD_ONLY)
const HIDE_GLSL = `uniform float uTrack; uniform vec3 uOffBar; float bfPartOf(float a) { return a > 63.5 ? a - 64. : a; }
bool bfHidden(float a) { if (a > 63.5) { if (uTrack > .5) return true; a -= 64.; } float h = floor(a + .5);
  return (uOffBar.z > .5 && h == 6.) || (uOffBar.x > .5 && h == 9.) || (uOffBar.y > .5 && h == 10.) || (uHide.x > .5 && h == 0.) || (uHide.y > .5 && (h == 16. || h == 13.)) || (uHide.z > .5 && (h == 2. || h == 14.)) || (uHide.w > .5 && (h == 1. || h == 15.)); }`;
/** The shadow's depth pass with the same parts hidden (a replaced frame casts no shadow). */
function hidingDepthMaterial(uHide, uTrack, uOffBar) {
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  d.onBeforeCompile = (sh) => {
    sh.uniforms.uHide = uHide; sh.uniforms.uTrack = uTrack; sh.uniforms.uOffBar = uOffBar;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aPart;\nuniform vec4 uHide;\n' + HIDE_GLSL)
      .replace('#include <project_vertex>', '#include <project_vertex>\nif (bfHidden(aPart)) gl_Position = vec4(0., 0., 2., 1.);');
  };
  d.customProgramCacheKey = () => 'bf-rider-depth-3';
  return d;
}

// [new riders, 2 Jan 2027] the body's sheet of kit areas (js/world/rider-look.js). On the cloth: red the jersey, green its second colour, blue the shorts, none a print; on the legs: red how far down the calf;
// on the head: red the hair, green where a beard grows, blue eyes and mouth; on the hands: green and blue the mitts. Skin is painted in one tone (REF) and takes the rider's, or his kit's.
const MASK_GLSL = `
        #ifdef BF_MASK
        uniform sampler2D uMask; uniform vec3 uTone, uHair; uniform float uBd, uSock; float bfCloth = 0.;
        vec3 bfMasked(vec3 lin, vec2 uv) {
          const vec3 REF = vec3(.60, .34, .215); vec3 k = texture2D(uMask, uv).rgb; float p = floor(vPart + .5), on = step(.5, uKS.x);
          vec3 A = mix(vec3(.93, .17, .013), uJA, on), B = mix(vec3(.014, .022, .060), uJB, on), Sh = mix(vec3(.012, .013, .015), uSh, on), skin = lin * (uSk.w > .5 ? uSk.rgb : uTone) / REF;
          if (p == 6. || p == 48.) { bool own = uHm.w > .5; vec3 H = own ? uHm.rgb : vec3(.82); float d = bfLum(H); return p == 6. ? H : own ? mix(H * .42, H * .7 + .10, step(d, .10)) : A; }
          if (p == 53.) { bfCloth = 1.; return uHm.w > .5 ? uHm.rgb : vec3(.1, .2, .5); } if (p == 54.) return (uHm.w > .5 ? uHm.rgb : vec3(.82)) * .55; if (p == 49. || p == 47.) return vec3(.014); if (p == 51.) return vec3(.018, .019, .022); if (p == 50.) return uGl.w > .5 ? uGl.rgb * .85 : vec3(.016, .018, .024);
          if (p == 45. || p == 46.) { bfCloth = 1.; return p == 45. ? A : B; }
          if (p == 44. || p == 52.) { bfCloth = .6; float l = mix(1.25, bfLum(lin) / .30, step(.3, k.r)); return uHair * l + .010 * l * l; }
          if (p == 42. || p == 43.) { vec3 o = mix(skin, uHair * bfLum(lin) / .30, k.r); float n = fract(sin(dot(floor(vRest * 900.), vec3(12.9898, 78.233, 37.719))) * 43758.5453), g = smoothstep(.10, .55, k.g) * uBd * (1. - k.r); o = mix(o, uHair * (.95 + .35 * n) + skin * .06, g * (uBd < .5 ? .75 + .5 * n : 1.)); bfCloth = .7 * max(k.r, g); return mix(o, lin * .70, k.b); }
          float gy = smoothstep(.55, .75, lin.b / max(lin.r, 1e-3));      // (the sheet's cloth is grey, its skin never: what of it shows past a hem is cloth)
          if (p == 41. && gy > .5) return Sh * bfLum(lin) / .45; if (p == 41.) { float d = 1. + k.r * .96, w = max(fwidth(d), .004), s = smoothstep(-w, w, d - uSock), sh = bfLum(lin) / .386; vec3 T = uSo.w > .5 ? uSo.rgb : vec3(.80); float cuff = smoothstep(0., w, d - uSock) * (1. - smoothstep(.045, .045 + w, d - uSock)); vec3 o = mix(skin, T * mix(1., sh, .55) * (1. - .16 * cuff), s); bfCloth = s; if (uLg.w > .5) { float l = 1. - smoothstep(1.86, 1.87, d); o = mix(o, uLg.rgb * mix(1., sh, .4), l); bfCloth = max(s, l); } return o; }
          if (p == 40.) { if (uSv.w > .5) { bfCloth = 1.; return uSv.rgb * mix(1., bfLum(lin) / .386, .4); } return mix(skin, B * bfLum(lin) / .506, gy); }
          float mitt = p > 8.5 && p < 10.5 ? max(gy, smoothstep(.3, .6, min(k.g, k.b))) : smoothstep(.6, .9, min(k.g, k.b)), jer = k.r, pan = k.g * (1. - mitt), sh = k.b * (1. - mitt); if (p > 8.5 && p < 10.5) { vec3 G = uGv.w > .5 ? uGv.rgb : vec3(.02, .021, .024); bfCloth = mitt; return mix(skin, G * bfLum(lin) / .506, mitt); }
          float sum = max(jer + pan + sh, 1e-3), c = vRest.y > 1.20 && vRest.z < .30 && abs(vRest.x) < .19 ? smoothstep(.35, .65, sum) : 1.; if (sum < .2) jer = sum = 1.; vec3 J = on > .5 ? bfPattern() : A; if (on > .5 && uLogoOn > .5 && jer > .5) { vec4 L = bfLogo(); if (L.a >= 2.) J = mix(uJA, L.rgb, L.a - 2.); }
          float shade = bfLum(lin) / .506; vec3 cloth = (J * jer + B * pan + Sh * sh) / sum; if (on > .5) { cloth = mix(J, cloth, c); shade = mix(1., shade, c); c = 1.; }      // (the sheet's cloth is a plain grey, .74 in sRGB: its folds and seams are what is left)
          if (uSv.w > .5 && sh < .5) cloth = uSv.rgb; if (uLg.w > .5 && sh >= .5) cloth = uLg.rgb; bfCloth = c; bfShorts = clamp(sh / sum, 0., 1.) * c; bfKitGlow *= jer; return mix(lin, cloth * shade, c);
        }
        #endif`;
function riderMaterial(map, kit = null, share = null) {
  const m = new THREE.MeshPhysicalMaterial({ map, roughness: .7, metalness: 0, clearcoat: 1, clearcoatRoughness: .12 });
  m.userData.keepShading = true; if (share?.mask) { m.defines.BF_MASK = ''; m.normalMap = share.normal; m.userData.look = { uMask: { value: share.mask }, uTone: { value: new THREE.Vector3(.60, .34, .215) }, uHair: { value: new THREE.Vector3(.04, .02, .01) }, uBd: { value: 0 }, uSock: { value: 1.6 } }; }
  // ([1.3.0] a bike variant's mesh shares the rider's kit uniforms (share), with parts hidden of its own: uHide)
  const KU = m.userData.kitU = share?.kitU || kitUniforms();
  const uHide = m.userData.uHide = { value: new THREE.Vector4(0, 0, 0, 0) };
  // [render wave 1, S2] the kit's colour turned here (x: hue turn 0–1, y: lightness scale, z: on), not in a 16 MB copy
  // of the atlas per colour (kitAtlas, retired): the same HSL turn on the same sRGB values the canvas loop used
  const uKit = share?.uKit || { value: new THREE.Vector3(kit ? ((kit.hue / 360) % 1 + 1) % 1 : 0, kit?.light ?? 1, kit ? 1 : 0) };
  m.userData.uKit = uKit;
  const uGone = m.userData.uGone = share?.uGone || { value: 0 };   // ([central park, third round] how far this rider has faded out, 0–1: another rider between the camera and one's own, race-riders.js)
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uRim = RIDER_RIM; Object.assign(sh.uniforms, m.userData.look);
    sh.uniforms.uKit = uKit;
    sh.uniforms.uHide = uHide;
    sh.uniforms.uGone = uGone;
    Object.assign(sh.uniforms, KU);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 aShade;\nvarying vec2 vShade;\nattribute float aPart;\nvarying float vPart;\nvarying vec3 vRest;\n#ifdef BF_MASK\nattribute vec3 aCloth; varying vec3 vCloth;\n#endif\nuniform vec4 uHide, uSv, uLg;\n' + HIDE_GLSL)
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvShade = aShade; vPart = bfPartOf(aPart); vRest = position;\n#ifdef BF_MASK\nvCloth = aCloth / 8000.;\n#endif')
      .replace('#include <project_vertex>', '#include <project_vertex>\nif (bfHidden(aPart)) gl_Position = vec4(0., 0., 2., 1.);');   // ([1.3.0] a part a variant replaces: clipped away
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec2 vShade;\nvarying float vPart;\nuniform vec3 uRim;\nuniform vec3 uKit;\nuniform float uGone; ${SEAT_GLSL.pars} float bfHemW = 0.;
        vec3 bfToSRGB(vec3 c) { return mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(vec3(.0031308), c)); }
        vec3 bfToLin(vec3 c) { return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(vec3(.04045), c)); }
        // the kit turn: saturated colours (chroma ≥ .32, max ≥ .25 in sRGB) get hue + uKit.x and lightness × uKit.y;
        // greys, blacks and skin stay (a soft edge on both limits, so filtered texels at a seam don't fringe)
        vec3 bfKit(vec3 lin) {
          vec3 c = bfToSRGB(clamp(lin, 0., 1.));
          float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b)), ch = mx - mn;
          float w = smoothstep(.29, .35, ch) * smoothstep(.22, .28, mx);
          // ([pittsburgh, third polish] skin (#d6a07c, chroma .35) lies on the limit: on the arms, head and legs it is told from the kit's orange by its saturation, which shade leaves alone — faces and arms came out blue and green)
          float pt = floor(vPart + .5), st = ch / max(mx, 1e-4); if (pt == 4. || pt == 5. || pt == 7. || pt == 8.) w *= 1. - step(c.b, c.g) * step(c.g, c.r) * step(.42, mx) * (1. - smoothstep(.5, .6, st));
          if (w <= 0.) return lin;
          float h = mx == c.r ? mod((c.g - c.b) / ch, 6.) : mx == c.g ? (c.b - c.r) / ch + 2. : (c.r - c.g) / ch + 4.;
          h = fract(h / 6. + uKit.x);
          float l = (mx + mn) * .5, sat = ch / max(1. - abs(2. * l - 1.), 1e-4);
          float L = min(1., l * uKit.y), C = (1. - abs(2. * L - 1.)) * sat, X = C * (1. - abs(mod(h * 6., 2.) - 1.)), m0 = L - C * .5;
          float k = floor(h * 6.);
          vec3 rgb = k < 1. ? vec3(C, X, 0) : k < 2. ? vec3(X, C, 0) : k < 3. ? vec3(0, C, X) : k < 4. ? vec3(0, X, C) : k < 5. ? vec3(X, 0, C) : vec3(C, 0, X);
          return mix(lin, bfToLin(clamp(rgb + m0, 0., 1.)), w);
        }
        // [rider kit, 13 Dec] the kit's slots: the atlas's orange, navy and black texels, told apart by colour, recoloured by
        // part (aPart: js/world/rider.js PART_IDS) — the shading inside each (folds, letters' edges) kept as a lightness ratio
        varying vec3 vRest;
        #ifdef BF_MASK
        varying vec3 vCloth;
        #endif
        uniform vec4 uKS; uniform vec3 uJA, uJB, uJP, uJQ, uSh, uFA, uFB, uWh; uniform vec4 uSk, uSv, uLg, uHm, uSo, uGl; uniform float uSoY;
        uniform sampler2D uLogo; uniform float uLogoOn;
        uniform vec4 uTp, uTp2, uTy, uGv, uZs; uniform vec3 uZc; uniform float uFD;
        vec3 bfKitGlow = vec3(0.);   // ([olympus treatment] what glows of the kit; uZs: how bright now, bolts on the shorts, light in the rims; uZc: the bolts' colour)
        float bfKitTri(float x) { return abs(fract(x) - .5) * 2. - .5; }
        // a bolt down q.y (0 at its foot to L), leaning, jagged, thin at the foot: 1 inside, a soft edge of light round it
        vec2 bfKitBolt(vec2 q, float L, float lean, float w, float s) { float v = q.y / L; if (v < 0. || v > 1.) return vec2(0.); float x = q.x - lean * (v - .5) * L - .072 * L * bfKitTri(v * 3.5 + s) * (1.2 - .5 * v) - .030 * L * bfKitTri(v * 8.3 + s * 2.7), d = abs(x) / (w * (.30 + .80 * v)); return vec2(1. - smoothstep(.85, 1.1, d), exp(-max(0., d - 1.) * .9)); }
        float bfFres = 0.;
        float bfHash(vec3 q) { return fract(sin(dot(q, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
        // [1.3.0] the frame's design over its main colour: a fade front to back, splatter, a pearl sheen, two-tone
        vec3 bfFrame() {
          if (uFD > 4.5) { float a = vRest.z * .92 + vRest.y * .55, x = abs(fract((a + .035 * bfKitTri(vRest.y / .115) + .016 * bfKitTri(vRest.y / .041 + .3)) / .30) - .5) * .30, k = 1. - smoothstep(.022, .028, x); bfKitGlow = uZc * (k + .16 * exp(-x * 40.)); return mix(uFA * (.8 + .5 * smoothstep(.3, .9, vRest.y)), uFB, k); }   // [olympus treatment] storm: bolts that run down the tubes
          if (uFD < .5) return uFA;
          if (uFD < 1.5) return mix(uFB, uFA, smoothstep(-.45, .55, vRest.z));
          if (uFD < 2.5) { vec3 q = vRest * 34.; vec3 c = floor(q); float h = bfHash(c); return length(fract(q) - .5) < .12 + .32 * step(.62, h) * h ? uFB : uFA; }
          if (uFD < 3.5) return mix(uFA, uFA * .55 + uFB * .6, smoothstep(.25, .95, bfFres));   // (bfFres: set in main, where vNormal is)
          return vRest.y > .62 ? uFA : uFB;
        }
        // the bar tape: plain, two-tone (a wrap of each), camo (blotches of the two and a darker third)
        vec3 bfTape() {
          if (uTp2.w < .5) return uTp.rgb;
          if (uTp2.w < 1.5) return mod(floor((vRest.y * .7 + vRest.z) / .018), 2.) < .5 ? uTp.rgb : uTp2.rgb;
          float n = bfHash(floor(vRest * 60.)) * .6 + bfHash(floor(vRest * 25.)) * .4;
          return n < .4 ? uTp.rgb : n < .7 ? uTp2.rgb : uTp.rgb * .45;
        }
        // the jersey's logo ([rider kit, 13 Dec]): a decal on the back (large) and the chest (small), projected on the rest pose
        // across the trunk's axis (from the pelvis up to the shoulders, three.js axes), reading the right way round from
        // behind and from in front; 512 × 256, so each box is twice as wide as it is tall
        vec4 bfLogo() {
          vec3 A0 = vec3(0., .955, -.255), D = vec3(0., .640, .768), Nb = vec3(0., .768, -.640);
          vec3 r = vRest - A0; float along = dot(r, D), side = dot(r - D * along, Nb);
          vec2 uv; float W;
          if (side > .02) { W = .3; uv = vec2(-vRest.x / W + .5, (along - .41) / (W * .5) + .5); }
          else if (side < -.02) { W = .21; uv = vec2(vRest.x / W + .5, (along - .585) / (W * .5) + .5); }
          else return vec4(0.);
          if (uv.x < 0. || uv.x > 1. || uv.y < 0. || uv.y > 1.) return vec4(0.);
          vec4 t = texture2D(uLogo, uv);
          return vec4(t.rgb, t.a + 2.);   // (a ≥ 2: inside the box — the house print under it is cleared to the jersey's colour)
        }
        float bfLum(vec3 l) { return dot(l, vec3(.2126, .7152, .0722)); }
        vec3 bfTo(vec3 lin, vec3 refLin, vec3 target) { return target * clamp(bfLum(lin) / max(bfLum(refLin), 1e-4), .55, 1.45); }
        vec3 vCl;      // (where on the cloth: as he sits, or [new riders] as the jersey lies on him standing, so that no pattern is drawn out along a level back)
        vec3 bfPattern() {
          #ifdef BF_MASK
          vCl = uKS.y > 20.5 ? vRest : vCloth + vec3(0., (uKS.z + uKS.w) * .5, 0.);
          #else
          vCl = vRest;
          #endif
          float t = clamp((vCl.y - uKS.z) / max(uKS.w - uKS.z, 1e-3), 0., 1.), id = uKS.y;
          if (id < .5) return uJA;
          if (id < 1.5) return t > .5 ? uJA : t > .25 ? uJP : uJQ;                       // bands3: half, quarter, quarter (a tricolour)
          if (id < 2.5) return mod(floor(vCl.y / .075), 2.) < .5 ? uJA : uJP;            // hoops
          if (id < 3.5) {   // polka dots, each row between those of the last
            #ifdef BF_MASK
            vec2 q = vec2(vCl.x, vCl.y) / vec2(.064, .050); q.x += .5 * mod(floor(q.y), 2.); return length((fract(q) - .5) * vec2(.064, .050)) < .0150 ? uJP : uJA;
            #else
            vec3 q = vCl / .065; vec3 f = fract(q) - .5; return length(f) < .3 ? uJP : uJA;
            #endif
          }
          if (id < 4.5) return abs(vCl.y * .8 - vCl.x * .9 - (uKS.z + uKS.w) * .4) < .06 ? uJP : uJA;      // sash
          if (id < 5.5) return abs(vCl.x) < .055 ? uJP : uJA;                            // a centre panel
          if (id < 6.5) {                                                                // the chest's rainbow bands
            float b = (t - .55) / .2; if (b < 0. || b >= 1.) return uJA;
            float k = floor(b * 5.); return k < 1. ? vec3(.0, .2, .6) : k < 2. ? vec3(.7, .02, .02) : k < 3. ? vec3(.01) : k < 4. ? vec3(.95, .7, .0) : vec3(.0, .4, .1);
          }
          if (id < 7.5) return mix(uJP, uJA, smoothstep(.2, .8, t));                          // fade
          // [peru-bolivia] an aguayo: woven bands of unequal width, thin lines between, a row of diamonds in the wide one
          if (id > 21.5) {   // [circuits] chequer: black and white squares round the whole jersey that shrink towards one gold band across the chest
            vec3 r0 = vCl - vec3(0., .955, -.255); float al = dot(r0, vec3(0., .640, .768)), a = atan(vCl.x, dot(r0, vec3(0., .768, -.640)) + .01) / 6.28318 * 16., d = abs(al - .30), k = smoothstep(.03, .17, d); vec2 g = vec2(a, al / .058), f = abs(fract(g) - .5); float on = mod(floor(g.x) + floor(g.y), 2.), in1 = step(max(f.x, f.y), .5 * k);
            vec3 c = mix(uJA, uJP, on * in1); return d < .036 ? uJQ : d < .044 ? uJP : c;
          }
          if (id > 20.5) {   // [olympus treatment] storm: one great bolt from the shoulder to the hip, front and back, two lesser ones beside it, on cloud that darkens to the hem; they glow
            vec3 r0 = vCl - vec3(0., .955, -.255); float al = dot(r0, vec3(0., .640, .768)); vec2 q = vec2(vCl.x, al);
            float cl = .5 + .25 * sin(q.x * 21. + 3. * sin(q.y * 13.)) + .25 * sin(q.y * 27. + 2.6 * sin(q.x * 17. + 1.)); vec3 base = mix(uJB, uJA, clamp(.18 + al * 1.25 + .30 * (cl - .5), 0., 1.)) * (.86 + .28 * cl);
            vec2 A = bfKitBolt(q - vec2(-.005, .02), .60, .30, .030, .15), B = bfKitBolt(q - vec2(.095, .20), .26, -.42, .0085, .55), C = bfKitBolt(q - vec2(-.105, .10), .27, .50, .0085, .8), D = abs(vCl.x) > .19 ? bfKitBolt(vec2(vCl.z - .16, vCl.y - .98), .34, .4, .010, .4) : vec2(0.);
            float k = max(max(A.x, B.x), max(C.x, D.x)), g = max(max(A.y, B.y * .6), max(C.y, D.y) * .6); bfKitGlow = uZc * (k + .20 * g * (1. - k)); return mix(mix(base, uJP, .16 * g), uJP, k);
          }
          if (id > 19.5) {   // [iconic] hairpins: one road folded up the mountain, a line of the second colour running up beside it, the peaks' snow at the shoulders
            vec2 q = vCl.xy; float h = .052, r = q.y / h, k = floor(r), f = fract(r), s = mod(k, 2.) < .5 ? 1. : -1., w = .105, x = q.x * s, y = (x / w * .5 + .5);
            float road = abs(f - clamp(y, 0., 1.)), bend = smoothstep(w * 1.02, w * .9, abs(q.x));
            if (road < .16 && bend > .5) return uJP; if (road > .24 && road < .31 && bend > .5) return uJQ; return uJA;
          }
          if (id > 18.5) {   // [colombia 2] cardon: a canyon's beds of rock across the hem and the shoulders, candelabra cacti standing on the chest between them
            float y = vCl.y - uKS.z, H = uKS.w - uKS.z, v = y / H; float wob = .012 * sin(vCl.x * 23.) + .006 * sin(vCl.x * 61.);
            if (v < .2 || v > .84) { float k = floor((y + wob) / .022); return mod(k, 3.) < .5 ? uJQ : mod(k, 3.) < 1.5 ? uJA : mix(uJA, uJB, .55); }
            float c = floor(vCl.x / .085 + .5), x = abs(vCl.x - c * .085), h = .5 + .12 * mod(abs(c) * 1.7, 1.), t = (v - .2) * H, T = (h - .2) * H * 1.2;
            float arm = .024, w = .0065; bool trunk = x < w && t < T; bool elbow = abs(t - T * .42) < w && x < arm; bool up = abs(x - arm) < w * .85 && t > T * .42 - w && t < T * .82;
            return trunk || elbow || up ? uJP : uJA;
          }
          if (id > 17.5) {   // [colombia 2] palma: wax palms, thin trunks of different heights with a small round head, over bands of mist that deepen to the hem
            float H = uKS.w - uKS.z, v = (vCl.y - uKS.z) / H; float c = floor(vCl.x / .052 + .5), r = fract(sin(c * 12.99 + 4.1) * 43758.5), x = vCl.x - c * .052 - (r - .5) * .02, top = .46 + .4 * r;
            vec2 q = vec2(x, (v - top) * H); float a = atan(q.y, q.x), R = .019 * (.72 + .28 * abs(cos(a * 4.5)));
            if (length(q) < R && (q.y > -.006 || abs(a) < .6 || abs(a) > 2.5)) return uJP; if (abs(x) < .0022 && v < top) return uJP;
            float m = v + .02 * sin(vCl.x * 19.) + .01 * sin(vCl.x * 47. + 1.); return m < .16 ? uJB : m < .27 ? mix(uJB, uJQ, .6) : m < .39 ? uJQ : uJA;
          }
          if (id > 16.5) {   // [morocco] zellige: eight-pointed stars set corner to corner, crosses of green between them, a saffron heart in each (an invented tiling)
            vec2 q = vCl.xy; q.x = abs(q.x); vec2 u = (fract(q / .058 + .5) - .5) * 2.; vec2 w = abs(u), d = abs(vec2(u.x + u.y, u.x - u.y)) * .7071;
            float s = min(max(w.x, w.y), max(d.x, d.y)) / .7, g = .07;   // (the star: a square and the same square turned an eighth, joined)
            float t = min(max(w.x, w.y), max(d.x, d.y)), o = max(max(w.x, w.y), max(d.x, d.y));
            if (o < .26) return uJQ; if (o < .34) return uJA;
            if (t < .66) return mix(uJP, uJP * .82, step(.0, u.x * u.y) * step(o, .7)); if (t < .66 + g) return uJA;
            return mix(vec3(.028, .19, .084), uJP * .7, step(uJA.r, .2));
          }
          if (id > 15.5) {   // [australia] wattle: slanting sprays of round golden blossom between slim grey-green leaves
            vec2 q = vCl.xy; q.x = abs(q.x); q = mat2(.866, .5, -.5, .866) * q; vec2 g = vec2(.062, .05), c = floor(q / g); q.y += mod(c.x, 2.) * .025; c = floor(q / g); vec2 u = (fract(q / g) - .5) * g;
            float stem = abs(u.x); vec2 l = vec2(abs(u.x) - .016, u.y - .6 * (abs(u.x) - .016)); float leaf = length(l * vec2(1., 3.4));
            for (int k = 0; k < 3; k++) { float f = float(k), a = f * 2.094 + c.x + c.y; vec2 p = vec2(cos(a), sin(a)) * .0085 + vec2(0., .008); float d = length(u - p); if (d < .0082) return mix(uJP, vec3(1.), .16 * step(d, .0035)); }
            if (leaf < .0135) return uJQ; if (stem < .0011) return mix(uJA, uJQ, .7);
            return uJA;
          }
          if (id > 14.5) {   // [south africa] protea: one king protea on the chest and the back, three rings of pointed bracts round a pale dome; buds scattered over the rest
            vec2 q = vec2(vCl.x, vCl.y - (uKS.z + uKS.w) * .5 - .03); float s = .09;
            if (length(q) > .1) { vec2 c = floor(q / .07); if (mod(c.x + c.y, 2.) > .5) return uJA; q = (fract(q / .07) - .5) * .07; q.y *= .8; s = .02; }
            float r = length(q) / s, a = atan(q.y, q.x);
            if (r < .34) return mix(uJQ, uJP, .18 * step(.5, fract(r * 9.)) * step(.05, s));
            for (int k = 0; k < 3; k++) { float f = float(k), m = 12., w = abs(fract((a + f * .2618) / 6.2832 * m) - .5) * 2., o = .62 + .19 * f; if (r < o * (1. - .42 * w * w)) return mix(uJP, uJQ, .34 - .2 * f) * (w > .86 ? .8 : 1.); }
            return uJA;
          }
          if (id > 13.5) {   // [alps] edelweiss: one large flower on the chest (and the back), small ones scattered over the rest: eight woolly petals round a gold heart
            vec2 q = vec2(abs(vCl.x) < .2 ? vCl.x : vCl.x, vCl.y - (uKS.z + uKS.w) * .5 - .03); float s = .085, z = 0.;
            if (length(q) > .1) { vec2 c = floor(q / .062); q = (fract(q / .062) - .5) * .062 + vec2(.008 * sin(c.y * 5. + c.x), .006 * cos(c.x * 3.)); s = .016; z = mod(c.x + c.y, 2.); if (z > .5) return uJA; }
            float r = length(q) / s, a = atan(q.y, q.x), p = abs(cos(a * 4.)), l = abs(cos(a * 4. + 1.5708));
            if (r < .26) return uJQ; if (r < .5 + .5 * pow(p, .7)) return (s > .05 && l < .1 && r > .4) ? uJP * .84 : uJP; return uJA;
          }
          if (id > 12.5) {   // [norway] knit: a Norwegian cardigan: flecks in rows, and across the chest a yoke of diamonds between two borders
            float h = vCl.y - (uKS.z + uKS.w) * .5 - .03, x = vCl.x, u = abs(fract(x / .07) - .5) * 2., v = abs(h);
            x = floor(x / .008) * .008; h = floor(h / .008) * .008; u = abs(fract(x / .07) - .5) * 2.; v = abs(h);
            if (v < .058) { float d = u * .9 + v / .058; return d < .5 ? uJP : d < .72 ? uJQ : d < .95 ? uJP : d > 1.45 ? uJP : uJQ; }
            if (v < .068) return uJP;
            if (v < .082) return fract(x / .016) < .5 ? uJP : uJQ;
            vec2 c = floor(vec2(vCl.x, vCl.y) / .009); return mod(c.y, 3.) < .5 && mod(c.x + 2. * mod(c.y / 3., 2.), 4.) < .5 ? uJP : uJA;
          }
          if (id > 11.5) {   // [new zealand] fern: one silver frond laid across the jersey from the hip to the shoulder, its leaflets lit and shaded by side
            vec2 q = vec2(vCl.x, vCl.y - (uKS.z + uKS.w) * .5), d = vec2(.57, .82); float s = dot(q, d) + .25, w = dot(q, vec2(-d.y, d.x)) + .05 * sin(s * 6.), a = abs(w);
            if (s < 0. || s > .54) return uJA; if (a < .0055 * (1.4 - s)) return uJP;
            float L = .15 * pow(max(0., 1. - s / .54), .7) * smoothstep(0., .08, s), k = fract((s - a * .75) / .034);
            return a < L && k < .62 * (1. - .6 * a / max(L, 1e-3)) + .12 ? (w > 0. ? uJP : uJQ) : uJA;
          }
          if (id > 10.5) {   // [greece] meandros: two bands of the Greek key round the chest and the hem, a thin line above and below each
            float y = vCl.y - (uKS.z + uKS.w) * .5, h = .11, a = abs(fract(y / .3 + .5) - .5) * .3;
            if (a > h * .5 + .022) return uJA; if (a > h * .5 + .010) return uJQ; if (a > h * .5) return uJA;
            vec2 g = floor(vec2(fract((vCl.x + vCl.z) / h) * 8., clamp(((fract(y / .3 + .5) - .5) * .3 / h + .5) * 7., 0., 6.99)));
            float x = g.x, r = g.y; bool on = r > 5.5 || (x < .5) || (r < .5 && x < 6.5) || (x > 5.5 && x < 6.5 && r < 4.5) || (r > 3.5 && r < 4.5 && x > 1.5 && x < 6.5) || (x > 1.5 && x < 2.5 && r > 1.5 && r < 4.5) || (r > 1.5 && r < 2.5 && x > 1.5 && x < 4.5);
            return on ? uJP : uJA;
          }
          if (id > 9.5) {   // [japan] seigaiha: the blue sea's waves — rows of overlapping fans, three arcs in each
            vec2 g = vec2(vCl.x + vCl.z, vCl.y) / vec2(.1, .05); float row = floor(g.y); vec3 col = uJA;
            for (int k = 1; k >= 0; k--) {
              float r = row - float(k); vec2 q = vec2(fract(g.x + .5 * mod(r, 2.)) - .5, (g.y - r) * .5); float d = length(q) * 2.;
              if (d < 1.) col = d > .86 ? uJP : d > .66 ? uJA : d > .54 ? uJP : d > .34 ? uJA : d > .24 ? uJP : uJQ;
            }
            return col;
          }
          if (id > 8.5) {   // [spain] azulejo: painted tiles on the diagonal — a lattice, a star in each, a dot at the crossings
            vec2 g = vec2(vCl.x + vCl.z, vCl.y) / .105, c = abs(fract(g) - .5); float d = c.x + c.y, m = max(c.x, c.y);
            return abs(d - .5) < .045 ? uJP : d > .88 ? uJQ : m < .085 ? uJQ : (d < .3 && min(c.x, c.y) < .04 + .25 * (.3 - d)) ? uJP : uJA;
          }
          float b = fract(vCl.y / .172);
          if (b < .3) { float d = abs(fract((vCl.x + vCl.z) / .052) - .5) * .052 + abs(b - .15) * .172; return d < .02 ? (d < .009 ? uJP : uJA) : uJQ; }
          return b < .36 ? uJA : b < .42 ? uJP : b < .48 ? uJA : b < .72 ? uJP : b < .78 ? uJA : b < .84 ? uJQ : uJA;
        }
        // the shorts' bolts, down the outside of each thigh (the rest pose's hip to knee)
        void bfShortBolt(inout vec3 o, float k0) { if (uZs.y < .5 || k0 < .01) return; vec2 T = vRest.x < 0. ? vec2(.843, -.537) : vec2(.461, -.888), h = vRest.zy - vec2(-.165, 1.03); vec2 b = bfKitBolt(vec2(dot(h, vec2(-T.y, T.x)), .30 - dot(h, T)), .34, .06, .024, .3); float k = b.x * step(.06, abs(vRest.x)) * k0; o = mix(o, uZc, k); bfKitGlow += uZc * (k + .16 * b.y * k0); }
        ${LOOSE_GLSL}
        vec3 bfSlots(vec3 lin) {
          vec3 c = bfToSRGB(clamp(lin, 0., 1.));
          float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b)), ch = mx - mn;
          float wO = smoothstep(.45, .55, ch) * smoothstep(.5, .6, mx) * step(c.b, c.g) * step(c.g, c.r);   // the orange (skin, ch ≈ .36, stays)
          float wN = smoothstep(.04, .08, c.b - c.r) * (1. - smoothstep(.36, .46, mx)) * smoothstep(.05, .09, mx);   // the navy
          float wD = (1. - smoothstep(.1, .16, mx)) * (1. - smoothstep(.05, .1, ch));        // the black
          float p = floor(vPart + .5);
          // ([rider body, 13 Dec] owner: skin tone — the atlas's skin (#d6a07c: chroma ≈ .35, warm) on the arms, head and legs)
          float wK = smoothstep(.18, .24, ch) * (1. - smoothstep(.44, .5, ch)) * smoothstep(.42, .5, mx) * step(c.b, c.g) * step(c.g, c.r), wS = uSk.w * wK
                   * (p == 4. || p == 5. || p == 7. || p == 8. ? 1. : 0.);
          if (wS > 0.) lin = mix(lin, bfTo(lin, bfToLin(vec3(.84, .627, .486)), uSk.rgb), wS);
          if (bfLoose > .5) return bfCotton(p);      // ([philadelphia] cloth down to the wrists and the ankles)
          vec3 O = bfToLin(vec3(.98, .47, .11)), N = bfToLin(vec3(.12, .16, .27)), D = bfToLin(vec3(.07, .075, .08));
          vec3 o = lin;
          // ([home, 14 Dec] the glasses: the visor's lens (the glossiest texels on the helmet), tinted, with a mirror's sheen)
          float lens = (p == 5. || p == 6.) ? step(.97, vShade.y) : 0.;   // (the visor: on the helmet or the head, by its gloss)
          if (lens > .5 && uGl.w > .5) {
            o = uGl.rgb * (1.15 + .5 * clamp(bfLum(lin) / max(bfLum(bfToLin(vec3(.106, .133, .188))), 1e-4), 0., 1.));   // (bright: a mirror lens)
            o *= mix(1.08, .7, smoothstep(1.425, 1.466, vRest.y));   // ([1.26.1] a graduated tint: darker under the helmet's rim; the lens runs from 1.39 to 1.47 m)
          } else if (p == 6. && uHm.w > .5 && lens < .5) {   // ([home, 14 Dec] a helmet colour of its own: the white shell, its orange
            // stripes a shade darker, its navy trim darker still
            float wW = smoothstep(.72, .82, mx) * (1. - smoothstep(.06, .12, ch));
            o = mix(o, bfTo(lin, bfToLin(vec3(.957)), uHm.rgb), wW);
            o = mix(o, bfTo(lin, O, uHm.rgb * .7), wO);
            o = mix(o, bfTo(lin, N, uHm.rgb * .45), wN);
          } else if (p == 4. || p == 6.) {   // the trunk (jersey and shorts) and the helmet
            vec3 pc = p == 4. ? bfPattern() : uJA; o = mix(o, bfTo(lin, O, pc), wO); if (p == 4. && uKS.y > 20.5 && uKS.y < 21.5) { float wL = max(smoothstep(.55, .75, mx) * (1. - smoothstep(.08, .16, ch)), step(1.9, bfLogo().a)); o = mix(o, pc, wL); wO = max(wO, wL); }   // ([olympus treatment] storm: no print over the bolt)
           
            o = mix(o, bfTo(lin, N, uJB), wN);
            if (p == 4.) o = mix(o, bfTo(lin, D, uSh), wD);
            bfKitGlow *= p == 4. ? wO : 0.; if (p == 4.) bfShortBolt(o, wD);
            if (p == 4. && uLogoOn > .5) {
              vec4 L = bfLogo();
              if (L.a >= 2.) {
                // in the logo's box: anything but skin becomes the plain jersey (no "BIKEFREE" under the logo), then the logo
                // (all of it, skin test or not: the print's soft white-on-orange edges read as skin and left a ghost of its
                //  letters; the boxes sit on the back and chest, clear of the neck and arms)
                o = uJA;
                o = mix(o, L.rgb, L.a - 2.);
              }
            }
          } else if (p == 7. || p == 8.) {   // the legs: the shorts' legs and their grippers
            o = mix(o, bfTo(lin, D, uSh), wD);
            bfShortBolt(o, wD);
            o = mix(o, bfTo(lin, O, uJA), wO);
            // ([home, 14 Dec] socks: the leg's lowest stretch, above the shoe, the sock's colour with the leg's shading)
            if (uSo.w > .5) o = mix(o, uSo.rgb * clamp(bfLum(lin) / max(bfLum(bfToLin(vec3(.84, .627, .486))), 1e-4), .6, 1.3), 1. - smoothstep(uSoY - .01, uSoY + .01, vRest.y));
          } else if (p == 0.) {   // the frame
            o = mix(o, bfTo(lin, N, bfFrame()), wN); bfKitGlow *= wN;
            o = mix(o, bfTo(lin, O, uFB), wO);
          } else if (p == 13. && uTp.w > .5) {   // ([1.3.0] the bar tape: its colour with the wrap's shading)
            o = bfTape() * clamp(bfLum(lin) / max(bfLum(bfToLin(vec3(.106, .11, .122))), 1e-4), .6, 1.5);
          } else if ((p == 14. || p == 15.) && uTy.w > .5) {   // (the tyres' sidewalls)
            o = uTy.rgb * clamp(bfLum(lin) / max(bfLum(bfToLin(vec3(.118))), 1e-4), .6, 1.4);
          } else if ((p == 9. || p == 10.) && uGv.w > .5) {   // (the gloves: the dark fabric, not the accent)
            o = mix(o, uGv.rgb * clamp(bfLum(lin) / max(bfLum(bfToLin(vec3(.114, .118, .133))), 1e-4), .6, 1.5), wD);
          } else if (p == 1. || p == 2.) {   // the wheels: the glossy rims, not the tyres
            o = mix(o, bfTo(lin, O, uFB), wO);
            { float w = wD * smoothstep(.25, .4, vShade.y); o = mix(o, bfTo(lin, D, uWh), w); if (uZs.z > .5) bfKitGlow = uZc * w * .30; }
          }
          return o;
        }
        ${MASK_GLSL}`)
      .replace('#include <map_fragment>', `#include <map_fragment>
        bfHemW = fwidth(vRest.x);
        #ifndef BF_MASK
        ${SEAT_GLSL.mask}
        #endif
        #ifndef BF_MASK
        if (uKit.z > .5) diffuseColor.rgb = bfKit(diffuseColor.rgb);
        #endif
        #ifndef FLAT_SHADED
          bfFres = 1. - abs(dot(normalize(vNormal), normalize(vViewPosition)));
        #endif
        #ifdef BF_MASK
        diffuseColor.rgb = bfMasked(diffuseColor.rgb, vMapUv);
        #else
        if (uKS.x > .5) diffuseColor.rgb = bfSlots(diffuseColor.rgb);
        ${SEAT_GLSL.seams}
        #endif
        diffuseColor.rgb *= mix(vShade.x, 1., step(.5, bfLoose));
        // (user, 24 Nov — Zwift parity: "higher-resolution kit"): the atlas is 256 colours; fabric (low specular)
        // gets a fine knit and a soft dither that hides the palette's banding, close up only
        #ifndef BF_MASK
        if (vShade.y < .25) {
          vec2 kq = vMapUv * vec2(2048., 1536.) * .9;
          float knit = sin(kq.x * 3.1) * sin(kq.y * 2.3 + sin(kq.x * 1.7)) * .5 + .5;
          float dith = fract(sin(dot(floor(kq * 1.7), vec2(12.9898, 78.233))) * 43758.5);
          float near = 1. - smoothstep(4., 14., length(vViewPosition));
          diffuseColor.rgb *= 1. + ((knit - .5) * .07 + (dith - .5) * .035) * near;
        }
        #endif`)
      .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (uGone > 0. && uGone > fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))) discard;')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
{ float rim = pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 3.); float rimB = .38;
          #if NUM_DIR_LIGHTS > 0
            rimB += 1.1 * pow(max(dot(normalize(-vViewPosition), directionalLights[0].direction), 0.), 2.);   // ([vivid] the sun behind the rider: a bright outline)
          #endif
          totalEmissiveRadiance += uRim * rim * rimB * vShade.x * (bfLoose > .5 ? .35 : 1.) + bfKitGlow * uZs.x; }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(.6, .28, smoothstep(.1, .6, vShade.y));' + SEAT_GLSL.rough + '\n#ifdef BF_MASK\nroughnessFactor = mix(roughnessFactor, mix(.56, .74, bfCloth), 1. - smoothstep(.1, .5, vShade.y));\n#endif')   // ([vivid] the fabric satin, not matte: Zwift kit catches the light)
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n' + SEAT_GLSL.dull + '\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= smoothstep(.55, .8, vShade.y);\n#endif');
  };
  m.customProgramCacheKey = () => 'bf-rider-18';
  return m;
}

/** Soft oval shadow under the bike so it sits on the road. */
function makeShadow() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const ctx = c.getContext('2d');
  const grd = ctx.createRadialGradient(32, 32, 2, 32, 32, 31);
  grd.addColorStop(0, 'rgba(0,0,0,0.62)');   // ([vivid] a firmer contact shadow)
  grd.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(c);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 1.9),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }));
  m.rotation.x = -Math.PI / 2;
  m.position.set(0, 0.02, 0.08);
  m.renderOrder = 3;
  m.name = 'rider-ground-shadow';   // ([user 7 Dec] shown only where the sun casts no shadows: pipeline.js drawFrame)
  return m;
}

let modelData = null;          // shared by the rider and the pacer
// [1.3.0] the bike's variants (models/bike/<name>.json, tools/build_rider.py): a frame shape (and the TT cockpit) or a
// wheelset, each its own small skinned mesh on the rider's bones and atlas, loaded the first time a kit wears it
const VARIANTS = {};
export const BIKE_VARIANT_NAMES = ['frame-aero', 'frame-climb', 'frame-steel', 'frame-tt', 'wheels-shallow', 'wheels-deep', 'wheels-disc'];
function loadVariant(name) {
  return VARIANTS[name] ||= fetch(new URL(`../../models/bike/${name}.json`, import.meta.url)).then((r) => { if (!r.ok) throw new Error(`${name}: ${r.status}`); return r.json(); })
    .then((d) => {
      if (d.format !== 'bikefree-bike-variant-1') throw new Error('Unknown bike variant format');
      const g = buildGeometry(d.mesh); tagParts(g, d.parts, name);
      const rig = d.rig?.tt ? { tt: true, grip: { R: new THREE.Vector3().fromArray(d.rig.grip.R), L: new THREE.Vector3().fromArray(d.rig.grip.L) },
        horn: { R: new THREE.Vector3().fromArray(d.rig.horn.R), L: new THREE.Vector3().fromArray(d.rig.horn.L) } } : null;
      return { name, geometry: g, replaces: d.replaces || [], rig };
    }).catch((err) => { delete VARIANTS[name]; throw err; });
}
let geometry = null;
/** [mobile quality, 21 Dec] The light model (models/rider-lod.json, tools/build_rider_lod.mjs): ~15 k triangles, a second
 *  index list over the same corners — no more vertex memory, every kit and pose as it is. Null if it can't be loaded. */
let lodGeometry = null, lodP = null;
function loadLod() {
  return (lodP ||= fetch(new URL('../../models/rider-lod.json', import.meta.url)).then((r) => (r.ok ? r.json() : null)).then((d) => {
    if (!d || d.format !== 'bikefree-rider-lod-1' || d.verts !== geometry.attributes.position.count) return null;
    const g = lodGeometry = new THREE.BufferGeometry();
    for (const [k, a] of Object.entries(geometry.attributes)) g.setAttribute(k, a);
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(b64(d.idx)), 1));
    g.boundingSphere = geometry.boundingSphere; g.userData = geometry.userData;
    return g;
  }).catch(() => { lodP = null; return null; }));
}
/** [rider body, 30 Dec 2026] The body's shape for a man (k 1) or a woman (k −1): shoulders, waist, hips, arms and chest of the resting model moved a little; the same corners, so every pose, kit and level goes on as before. x across, y up, z ahead.        pure */
export function shapeBody(P, part, k) {
  const out = new Float32Array(P), W = k < 0 ? 1 : 0, M = k > 0 ? 1 : 0, S = (a, b, t) => { const q = Math.max(0, Math.min(1, (t - a) / (b - a))); return q * q * (3 - 2 * q); }, bell = (t, m, w) => Math.exp(-(((t - m) / w) ** 2)), SH = [.188, 1.2895, .2585], EL = [.2888, 1.0325, .3472], WR = [.206, .968, .596];
  const seg = (p, a, b) => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1] + (p[2] - a[2]) * d[2]) / (d[0] ** 2 + d[1] ** 2 + d[2] ** 2))), q = [a[0] + d[0] * t, a[1] + d[1] * t, a[2] + d[2] * t]; return [Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]), q]; };
  for (let i = 0; i < part.length; i++) { const id = part[i] % 64; if (id !== PART_IDS.trunk && id !== PART_IDS.legR && id !== PART_IDS.legL) continue; const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], s = x < 0 ? -1 : 1, ax = Math.abs(x);
    if (id !== PART_IDS.trunk) { const top = S(.80, .98, y), thin = W * .05 * (1 - top), cx = .092 * s; out[i * 3] = x + s * W * .007 * top - (x - cx) * thin; continue; }
    const u = ((y - 1.03) * .54 + (z + .165) * .842) / .531, sh = W * -.11 + M * .045, f = sh * S(.52, .86, u) + W * (-.105 * bell(u, .42, .17) + .075 * bell(u, .05, .14)) + M * -.02 * bell(u, .05, .14), p = [ax, y, z], [d1, q1] = seg(p, SH, EL), [d2, q2] = seg(p, EL, WR), arm = S(.165, .205, ax) * S(.55, .75, u + (y < 1.15 ? 1 : 0)) * S(.03, .13, Math.hypot(ax - WR[0], y - WR[1], z - WR[2]));
    const hold = 1 - S(.34, .46, z) * (1 - S(1.0, 1.24, y));      // (the wrists stay where the gloves are)
    let X = ax <= SH[0] ? ax * (1 + f * hold) : ax + SH[0] * f * S(1.0, 1.24, y), Y = y, Z = z;
    if (arm > 0) { const q = d1 < d2 ? q1 : q2, g = (W * -.11 + M * .05) * arm; X += (ax - q[0]) * g; Y += (y - q[1]) * g; Z += (z - q[2]) * g; }
    if (W && ax < .16) { const under = S(-.02, .06, (z - .06 - (y - 1.10) * .9) * .54), b = .024 * bell(u, .70, .13) * bell(ax, .068, .050) * under; Y -= b * .80; Z += b * .55; }
    out[i * 3] = X * s; out[i * 3 + 1] = Y; out[i * 3 + 2] = Z; }
  return out;
}
const SHAPED = {};      // 'man' | 'woman' → the moved corners, shared by every rider of that shape
function shaped(geo, shape) {
  const k = { man: 1, woman: -1 }[shape]; if (!k) return geo; const S = SHAPED[shape] ||= { pos: new THREE.BufferAttribute(shapeBody(geometry.attributes.position.array, geometry.attributes.aPart.array, k), 3) }, lod = geo === lodGeometry ? 'lod' : 'full'; if (S[lod]) return S[lod];
  const g = S[lod] = new THREE.BufferGeometry(); for (const [n, a] of Object.entries(geo.attributes)) g.setAttribute(n, n === 'position' ? S.pos : a); g.setIndex(geo.index); g.boundingSphere = geo.boundingSphere; g.userData = geo.userData; return g;
}
/** The light model's shape, for whoever draws a rider far off or only his shadow (js/engine/adopt.js). → a geometry over the same corners, or null */
export const riderLight = () => (geometry ? loadLod() : Promise.resolve(null));
const LOOSE = {};      // [baggy sweats] shape and clothes → the cloth's corners, shared
function loosened(g, shape, joints, long) {
  if (!long?.arms && !long?.legs) return g; const k = `${shape}${long.arms ? 'A' : ''}${long.legs ? 'L' : ''}`, A = LOOSE[k] ||= looseGeometry(g, geometry, PART_IDS, joints, long), lod = g.index === geometry.index ? 'full' : 'lod'; if (A[lod]) return A[lod];
  const o = A[lod] = new THREE.BufferGeometry(); for (const [n, a] of Object.entries(g.attributes)) o.setAttribute(n, A[n] || a); o.setIndex(g.index); o.boundingSphere = g.boundingSphere; o.userData = g.userData; return o;
}
const atlases = {};
const LOADED = new Set();      // the atlases' textures, as they load (disposeRiderAssets)

/** [review 27 Nov] The model's shared parts (the skinned geometry, the kit atlases) off the GPU: a world's teardown
 *  (render-core.js teardownWorld). The CPU copies stay — the next world uploads them to its own renderer. */
export function disposeRiderAssets() {
  geometry?.dispose(); lodGeometry?.dispose(); disposeHands(); disposeHair(); import('./rider-look.js').then((x) => x.disposeLooks(), () => {}); for (const q of [...Object.values(SHAPED), ...Object.values(LOOSE)]) { q.full?.dispose(); q.lod?.dispose(); }
  for (const t of LOADED) t.dispose();
}

function loadAtlas(file) {
  return atlases[file] ||= new Promise((resolve, reject) => {
    new THREE.TextureLoader().load(atlasUrl(file).href, (t) => {
      t.colorSpace = THREE.SRGBColorSpace;
      t.flipY = false;
      t.anisotropy = 8;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
      LOADED.add(t); resolve(t);
    }, undefined, () => { delete atlases[file]; reject(new Error(`rider atlas ${file} failed to load`)); });
  });
}

/** [riders] A kit in another colour (other riders on the road): the atlas's saturated kit colours (the orange jersey,
 *  the bike's accents) turned by a hue and a lightness, skin, black shorts and grey left as they are. [render wave 1, S2]
 *  done in riderMaterial's shader (bfKit) since: one atlas for every rider, not a 16 MB recoloured copy per kit. */

// --------------------------------------------------------------------------------------------- pose maths
const X = new THREE.Vector3(1, 0, 0);
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler();

/** Knee/elbow for a two-bone chain from `a` to target `t` (lengths l1, l2), bending toward `pole`. */
function solve2(a, t, l1, l2, pole, out) {
  const d = _dv.copy(t).sub(a);
  const L = Math.min(l1 + l2 - 1e-4, d.length());
  d.normalize();
  const k = Math.acos(Math.min(1, Math.max(-1, (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L))));
  const p = _pv.copy(pole).addScaledVector(d, -pole.dot(d)).normalize();
  return out.copy(a).addScaledVector(d, Math.cos(k) * l1).addScaledVector(p, Math.sin(k) * l1);
}
const _pv = new THREE.Vector3(), _dv = new THREE.Vector3();

/** Orthonormal frame (bone direction, plane normal, their cross) as a rotation matrix. */
function frame(dir, n, out) {
  const x = _f1.copy(dir).normalize();
  const y = _f2.copy(n).addScaledVector(x, -n.dot(x)).normalize();
  const z = _f3.crossVectors(x, y);
  return out.makeBasis(x, y, z);
}
const _f1 = new THREE.Vector3(), _f2 = new THREE.Vector3(), _f3 = new THREE.Vector3();

/** Rotation taking a rest frame to the current one: Bcur · Brestᵀ. */
function limbRotation(restFrameT, dir, n, out) {
  return frame(dir, n, out).multiply(restFrameT);
}

/**
 * Load the model. Resolves to {group, update(pos, fwd, crank, speed, dt, effort), setPosture, posture, triangles}.
 * opts.jersey = 'checker' dresses the rider as the pacer (yellow-and-black kit, black bike with yellow accents).
 * opts.kitHue (degrees) / opts.kitLight: the kit in another colour (the other riders on the road).
 * opts.lod: the light model (~15 k triangles, not 68 k); on a phone or tablet the other riders always get it.
 * effort = {grade (%), power (W), ftp (W), cadence (rpm)} picks the posture; omit it to stay seated.
 */
/** ?people=old in the address: the rider as he was, to compare. */
const OLD_RIDER = typeof location !== 'undefined' && /[?&]people=old\b/.test(location.search);
/** The pacer's: a yellow and black chequer. */
const PACER_KIT = { jersey: { a: '#f2c21e', b: '#15161a', p: '#f2c21e', q: '#15161a', pattern: 'chequer' }, shorts: '#121418', frame: { a: '#15161a', b: '#f2c21e' }, wheels: '#16171a', helmet: '#f2c21e', helmetShape: 'aero', glassesShape: 'shield', socks: '#15161a' };
export async function loadRider(opts = {}) { const r = await loadOne(opts); if (opts.jersey === 'checker' && r.look) await r.setKit(PACER_KIT); return r; }
async function loadOne(opts) {
  modelData = modelData || fetch(MODEL_URL).then((r) => r.json());
  let data;
  try { data = await modelData; } catch (err) { modelData = null; throw err; }
  if (data.format !== 'bikefree-model-2') throw new Error('Unknown rider model format');
  const checker = opts.jersey === 'checker';
  const map = await loadAtlas(checker ? data.atlas.pacer : data.atlas.rider);
  const kit = opts.kitHue != null ? { hue: opts.kitHue, light: opts.kitLight ?? 1 } : null, turned = kit ? 1 : 0;   // ([render wave 1, S2] turned in the shader)
  if (!geometry) { geometry = buildGeometry(data.mesh); tagParts(geometry, data.parts, 'rider'); fitSeat(geometry, PART_IDS); }
  const light = opts.lod || (opts.lod == null && kit && MOBILE) ? await loadLod() : null, geo = light || geometry;

  const R = data.rig;
  const v = (a) => new THREE.Vector3().fromArray(a);
  const J = Object.fromEntries(Object.entries(R.joints).map(([k, a]) => [k, v(a)]));
  const bones = R.bones.map((b) => {
    const bone = new THREE.Bone();
    bone.name = b.name;
    bone.matrixAutoUpdate = false;
    return bone;
  });
  const B = Object.fromEntries(bones.map((b) => [b.name, b]));
  const inverses = R.bones.map((b) => new THREE.Matrix4().makeTranslation(-b.pivot[0], -b.pivot[1], -b.pivot[2]));
  const mesh = new THREE.SkinnedMesh(geo, riderMaterial(map, kit));
  mesh.name = checker ? 'pacer-body' : 'rider-body';
  mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .95, 0), 1.7);   // [speed, 23 Dec 2026] (a rider out of view, one of the company behind the camera, is not drawn, nor his shadow where none could fall in view: round the bike and the rider in any posture)
  // [user 7 Dec: "the bike's shadows full shadows, not AO or a drop shadow"] the rider and bike cast into the sun's live
  // map on every world (only the route scenes had set it)
  mesh.castShadow = true; mesh.receiveShadow = true;
  for (const b of bones) mesh.add(b);
  mesh.bind(new THREE.Skeleton(bones, inverses), new THREE.Matrix4());
  const group = new THREE.Group();
  group.name = checker ? 'pacer' : 'rider';
  group.add(mesh, makeShadow());

  // Rest frames for the limbs (all bend in the plane through root, target and pole).
  const KNEE_POLE = v(R.kneePole);
  const sides = ['R', 'L'].map((s) => {
    const sign = s === 'R' ? -1 : 1;                    // three.js x of the rider's right side is negative
    const legN = new THREE.Vector3().subVectors(J['ANKLE' + s], J['HIP' + s]).cross(KNEE_POLE).normalize();
    const armPole = v(R.elbowPole[s]);
    const armN = new THREE.Vector3().subVectors(J['WR' + s], J['SH' + s]).cross(armPole).normalize();
    const restT = (a, b, n) => frame(new THREE.Vector3().subVectors(b, a), n, new THREE.Matrix4()).transpose();
    return {
      s, sign, phase: s === 'R' ? 0 : Math.PI, restAngle: R.restCrank + (s === 'R' ? 0 : Math.PI),
      thighT: restT(J['HIP' + s], J['KNEE' + s], legN), shinT: restT(J['KNEE' + s], J['ANKLE' + s], legN),
      upperT: restT(J['SH' + s], J['ELB' + s], armN), foreT: restT(J['ELB' + s], J['WR' + s], armN),
      restT, armPole, ankleFromPedal: new THREE.Vector3().subVectors(J['ANKLE' + s], J['PEDAL' + s]),
      wristFromGrip: new THREE.Vector3().subVectors(J['WR' + s], J['G' + s]),
      bones: { thigh: B['thigh' + s], shin: B['shin' + s], foot: B['foot' + s], upper: B['upperArm' + s], fore: B['forearm' + s], hand: B['hand' + s] },
      hip: new THREE.Vector3(), knee: new THREE.Vector3(), ankle: new THREE.Vector3(), pedal: new THREE.Vector3(),
      sh: new THREE.Vector3(), elbow: new THREE.Vector3(), wrist: new THREE.Vector3(), grip: new THREE.Vector3(),
    };
  });
  const HC = v(R.hc), LB = v(R.lb), NB = v(R.nb), BB = v(R.bb), FH = v(R.frontHub), RH = v(R.rearHub);
  const LEG = R.thigh + R.shin;

  // scratch (no allocations per frame)
  const t1 = new THREE.Vector3(), t2 = new THREE.Vector3(), n1 = new THREE.Vector3();
  const mBike = new THREE.Matrix4(), qBike = new THREE.Quaternion();
  const mRot = new THREE.Matrix4(), mTmp = new THREE.Matrix4();
  const rotP = new THREE.Matrix4(), rotC = new THREE.Matrix4(), rotH = new THREE.Matrix4(), rotHand = new THREE.Matrix4(), rotFoot = new THREE.Matrix4();
  const hc = new THREE.Vector3(), lb = new THREE.Vector3(), nb = new THREE.Vector3();
  const P = { pelvis: [0, 0, 0], pelvisPitch: 0, chestPitch: 0, headPitch: 0, grip: 0, handPitch: 0, kneeIn: 0, elbowDown: 0 };

  const st = { ...postureState(), w: { seated: 1, standing: 0, sprint: 0, tuck: 0 }, crankOffset: 0, lastCrank: null, spinF: 0, spinR: 0, t: 0, emote: null, emoteQ: null, idle: 0, look: 0, tire: 0 };
  let hands = null, slope = 0, size = 1, hair = null, shape = 'neutral', long = null, look = null; const dressed = () => look ? look.bike : loosened(shaped(geo, shape), shape, data.rig.joints, long); const _hair = {}; const offBar = mesh.material.userData.kitU.uOffBar.value, _w1 = new THREE.Vector3(), _w2 = new THREE.Vector3(), _w3 = new THREE.Vector3(), side3 = (a, sign, out) => out.set(a[0] * sign, a[1], a[2]);

  const setBone = (bone, m) => { bone.matrix.copy(m); bone.matrixWorldNeedsUpdate = true; };
  const place = (bone, at, rot) => { mTmp.copy(rot).setPosition(at); setBone(bone, mTmp); };
  const rotXZ = (pitch, roll, out) => out.makeRotationFromEuler(_e.set(pitch, 0, roll, 'ZYX'));

  function update(pos, fwd, crank, speed, dt, effort = null) {
    group.position.copy(pos); if (group.scale.x !== size) group.scale.setScalar(size);
    group.lookAt(t1.copy(pos).add(fwd));
    st.t += dt;

    // posture + blend weights
    stepPosture(st, st.emote || st.emoteQ?.force ? null : effort, speed, dt);   // (he stays in the saddle while his hands are off)
    const k = dt > 0 ? 1 - Math.exp(-dt / POSTURE_RULES.easeS) : 1;
    for (const key of KEYS) st.w[key] += ((key === st.posture ? 1 : 0) - st.w[key]) * k;
    const W = st.w, ws = W.standing + W.sprint, wt = W.tuck;
    for (const f of ['pelvisPitch', 'chestPitch', 'headPitch', 'grip', 'handPitch', 'kneeIn', 'elbowDown']) {
      P[f] = KEYS.reduce((acc, key) => acc + POSTURES[key][f] * W[key], 0);
    }
    for (let i = 0; i < 3; i++) P.pelvis[i] = KEYS.reduce((acc, key) => acc + POSTURES[key].pelvis[i] * W[key], 0);
    // [new riders] a neck of his own (the owner's photo): level in the saddle, on down in line with the back in the tuck, rising when he stands; the face tips less, at the skull
    if (look) { const q = look.pose; P.neck = q.neck.standing * W.standing + q.neck.sprint * W.sprint + q.neck.tuck * wt; P.headPitch = q.head.standing * W.standing + q.head.sprint * W.sprint + q.head.tuck * wt; P.chestPitch += q.chest.tuck * wt + q.chest.sprint * W.sprint; P.pelvisPitch += q.pelvis.tuck * wt; }
    // [1.3.1] an emote: start one waiting once it's safe; its weight eased in and out; the rider sits up (or bows)
    if (st.emoteQ) {
      const Dq = EMOTES[st.emoteQ.name] || HABITS[st.emoteQ.name], bare = !Object.keys(Dq.arms || {}).length;      // (both hands stay on the bars: on any road)
      const ok = ws < 0.3 && (st.emoteQ.force || bare || !(effort && ((effort.grade ?? 0) > (Dq.hill ?? EMOTE_RULES.grade) || (effort.ftp > 0 && effort.power > EMOTE_RULES.ftp * effort.ftp))));
      if (ok) { st.emote = { def: Dq, name: st.emoteQ.name, t: 0, k: st.emoteQ.slow || 1 }; st.emoteQ = null; }
      else if (st.t - st.emoteQ.at > EMOTE_RULES.waitS) st.emoteQ = null;
    }
    let ew = 0, et = 0, eb = null, eh = null, turned = 0;
    if (st.emote) {
      const e = st.emote, D = e.def; e.t += dt * e.k; et = e.t;
      if (e.t >= D.dur) st.emote = null;
      else {
        ew = Math.min(1, e.t / EMOTE_RULES.inS, (D.dur - e.t) / EMOTE_RULES.outS);
        ew = ew * ew * (3 - 2 * ew);
        const up = D.sitUp * ew, U = EMOTE_RULES.up; eb = D.body?.(et); eh = D.head?.(et); turned = D.turn ? D.turn(et) * ew : 0;
        P.pelvisPitch += (U.pelvis - P.pelvisPitch) * up; P.chestPitch += (U.chest - P.chestPitch) * up; P.headPitch += ((look ? look.pose.head.up : U.head) - P.headPitch) * up; if (look) P.neck += (look.pose.neck.up - P.neck) * up;
        if (eb) { P.chestPitch += eb[0] * ew; P.pelvisPitch += eb[0] * .3 * ew; }
        if (eh) P.headPitch += eh[0] * ew;
        st.up = up;
      }
    }
    if (!st.emote) st.up = 0;
    if (tt) {   // ([1.3.0] the TT bike: flat on the extensions, elbows on the pads; on the horns out of the saddle)
      const k = (1 - ws) * (1 - ew);   // (up from the extensions for an emote)
      P.pelvisPitch += (0.27 - P.pelvisPitch) * k; P.chestPitch += (0.52 - P.chestPitch) * k; P.headPitch += ((look ? look.pose.head.tuck : -0.16) - P.headPitch) * k; if (look) P.neck += (look.pose.neck.tuck - P.neck) * k;
      P.elbowDown += (0.75 - P.elbowDown) * k; P.handPitch += (0.2 - P.handPitch) * k;
    }

    // crank: coasting in the tuck brings the pedals level (3 and 9 o'clock)
    const coasting = st.lastCrank !== null && Math.abs(crank - st.lastCrank) < 1e-5;
    st.lastCrank = crank;
    // [fans and animation] rolling: the pedals come level (3 and 9 o'clock) in every posture, or the outside one goes down in a bend; the legs had stopped wherever they were
    st.idle = coasting ? st.idle + dt : 0; const lean = mesh.rotation.z - slope;
    if (st.idle > 0.2 && speed > 1.5 && ws < 0.5) {
      const c = crank + st.crankOffset, down = lean > 0.16 ? 0 : lean < -0.16 ? Math.PI : Math.PI / 2, turn = Math.abs(lean) > 0.16 ? Math.PI * 2 : Math.PI;
      st.crankOffset += (Math.round((c - down) / turn) * turn + down - c) * (1 - Math.exp(-dt / 0.35));
    }
    const a = crank + st.crankOffset;

    // the bike: rocks side to side under a standing rider, away from the pushing leg
    const roll = -(0.12 * W.standing + 0.19 * W.sprint) * Math.sin(a);
    qBike.setFromAxisAngle(_f3.set(0, 0, 1), roll);
    mBike.makeRotationFromQuaternion(qBike);
    setBone(B.bike, mBike);
    st.spinF += (speed / (R.wheelRadius * size)) * dt; st.spinR = st.spinF;
    for (const [bone, hub, spin] of [[B.wheelF, FH, st.spinF], [B.wheelR, RH, st.spinR], [B.crank, BB, a]]) {
      mRot.makeRotationAxis(X, spin).setPosition(hub);
      setBone(bone, mTmp.multiplyMatrices(mBike, mRot));
    }

    // pelvis: blended offset, plus the standing bob and sway over the pushing pedal
    const breathe = Math.sin(st.t * 2.4) * 0.008;
    hc.set(HC.x + P.pelvis[0] - 0.022 * Math.sin(a) * ws, HC.y + P.pelvis[1] + 0.012 * Math.cos(2 * a) * ws, HC.z + P.pelvis[2]);
    const pelvisRoll = 0.07 * Math.sin(a) * ws + 0.012 * Math.sin(a) * W.seated;
    rotXZ(P.pelvisPitch, pelvisRoll, rotP);

    // feet ride the pedals; hips must reach them (drop the pelvis if a leg would over-straighten)
    let drop = 0;
    for (const L of sides) {
      const ang = a + L.phase;
      L.pedal.set(L.sign * R.pedalX, BB.y + Math.cos(ang) * R.crank, BB.z + Math.sin(ang) * R.crank).applyMatrix4(mBike);
      // ankling; out of the saddle the heel lifts through the bottom of the stroke (toes point down)
      const toe = 0.1 + 0.18 * Math.sin(ang) + ws * 0.32 * (0.5 - 0.5 * Math.cos(ang));
      rotFoot.makeRotationAxis(X, toe - (0.1 + 0.18 * Math.sin(L.restAngle))).premultiply(mBike);
      L.ankle.copy(L.ankleFromPedal).applyMatrix4(rotFoot).add(L.pedal);
      place(L.bones.foot, L.ankle, rotFoot);
      L.hip.copy(J['HIP' + L.s]).sub(HC).applyMatrix4(rotP).add(hc);
      const d = t1.subVectors(L.ankle, L.hip);
      const max = LEG * 0.985, horiz = d.x * d.x + d.z * d.z;
      if (d.lengthSq() > max * max && horiz < max * max) drop = Math.max(drop, -Math.sqrt(max * max - horiz) - d.y);
    }
    if (drop > 0) hc.y -= drop;
    mTmp.copy(rotP).setPosition(hc); setBone(B.pelvis, mTmp);

    for (const L of sides) {
      L.hip.copy(J['HIP' + L.s]).sub(HC).applyMatrix4(rotP).add(hc);
      // knee bends forward, pulled in toward the top tube in the tuck
      n1.set(-L.sign * P.kneeIn * 0.5, 0, 1).applyQuaternion(qBike);
      solve2(L.hip, L.ankle, R.thigh, R.shin, n1, L.knee);
      t2.subVectors(L.ankle, L.hip).cross(n1).normalize();
      place(L.bones.thigh, L.hip, limbRotation(L.thighT, t1.subVectors(L.knee, L.hip), t2, mRot));
      place(L.bones.shin, L.knee, limbRotation(L.shinT, t1.subVectors(L.ankle, L.knee), t2, mRot));
    }

    // [fans and animation] his head: into the bend, and upright in it; his shoulders work when he goes over his FTP in the saddle
    st.look += (Math.max(-0.34, Math.min(0.34, -lean * 0.62)) - st.look) * (dt > 0 ? 1 - Math.exp(-dt / 0.35) : 1);
    st.tire += (Math.max(0, Math.min(1, effort?.ftp > 0 ? (effort.power / effort.ftp - 0.95) * 2.2 : 0)) * W.seated * (1 - ew) - st.tire) * (dt > 0 ? 1 - Math.exp(-dt / 1.6) : 0);
    // chest pivots at the lumbar; the head keeps looking up the road
    lb.copy(LB).sub(HC).applyMatrix4(rotP).add(hc);
    rotC.makeRotationFromEuler(_e.set(P.chestPitch + breathe * (1 + st.tire), (eb ? (eb[2] || 0) * ew : 0) + turned + 0.018 * Math.sin(a) * st.tire, -0.035 * Math.sin(a) * ws + (eb ? (eb[1] || 0) * ew : 0) + 0.028 * Math.sin(a) * st.tire, 'YXZ'));
    place(B.chest, lb, rotC);
    nb.copy(NB).sub(LB).applyMatrix4(rotC).add(lb);
    if (st.up && !look) nb.add(_w1.fromArray(EMOTE_RULES.up.headUp).multiplyScalar(st.up));
    rotH.makeRotationFromEuler(_e.set(P.headPitch + 0.02 * Math.sin(2 * a) * st.tire, st.look + (eh ? eh[1] * ew : 0) + turned * 1.25, 0.01 * Math.sin(a) * ws - lean * 0.35 + (eh ? eh[2] * ew : 0), 'YXZ'));
    if (look) look.neck({ rotC, lb, LB, NB, nb, rotH, chest: P.chestPitch, neck: P.neck, yaw: _e.y, roll: _e.z, place });
    place(B.head, nb, rotH); if (hair) { _hair.rotH = rotH; _hair.nb = nb; _hair.chest = P.chestPitch; _hair.yaw = st.look + (eh ? eh[1] * ew : 0) + turned; _hair.crank = a; _hair.up = ws; _hair.speed = speed; _hair.t = st.t; _hair.gone = mesh.material.userData.uGone.value; hair.tick(_hair); }

    // hands on the hoods (or the drops); arms reach from the shoulders
    rotHand.makeRotationAxis(X, P.handPitch).premultiply(mBike);
    for (const L of sides) {
      if (tt) L.grip.copy(tt.grip[L.s]).lerp(tt.horn[L.s], ws).applyMatrix4(mBike);
      else L.grip.copy(J['G' + L.s]).lerp(J['D' + L.s], P.grip).applyMatrix4(mBike);
      L.wrist.copy(L.wristFromGrip).applyMatrix4(rotHand).add(L.grip);
      L.sh.copy(J['SH' + L.s]).sub(LB).applyMatrix4(rotC).add(lb);
      n1.copy(L.armPole); n1.y -= P.elbowDown; n1.x *= 1 - 0.4 * P.elbowDown; n1.normalize();
      const D = ew > 0 ? st.emote?.def : null, arm = D?.arms[L.s];   // ([1.3.1] an emote's arm: off the bars)
      if (arm) {
        side3(arm(et), L.sign, _ev).applyAxisAngle(_yUp, turned).add(L.sh);      // (turn: he twists in the saddle, and his arms with him)
        L.wrist.lerp(_ev, ew);
        const po = D.pole?.[L.s]; n1.lerp((po ? side3(po, L.sign, _ep) : _ep.set(L.sign, -0.25, -0.35)).normalize().applyAxisAngle(_yUp, turned), ew).normalize();
        const reach = t1.subVectors(L.wrist, L.sh), most = (R.upperArm + R.forearm) * 0.995; if (reach.lengthSq() > most * most) L.wrist.copy(L.sh).addScaledVector(reach.normalize(), most);   // (never farther than his arm)
      } else if (D?.flick && L.s === 'R') n1.lerp(_ep.set(L.sign, 0.35, 0.1).normalize(), 0.85 * D.flick(et) * ew).normalize();
      place(L.bones.hand, L.wrist, rotHand);
      solve2(L.sh, L.wrist, R.upperArm, R.forearm, n1, L.elbow);
      t2.subVectors(L.wrist, L.sh).cross(n1).normalize();
      place(L.bones.upper, L.sh, limbRotation(L.upperT, t1.subVectors(L.elbow, L.sh), t2, mRot));
      place(L.bones.fore, L.elbow, limbRotation(L.foreT, t1.subVectors(L.wrist, L.elbow), t2, mRot));
      const free = arm && ew > 0.22, off = L.s === 'R' ? 'x' : 'y'; if (arm) place(L.bones.hand, L.wrist, mRot); offBar[off] = free ? 1 : 0;
      if (free) {   // [fans and animation] a hand of its own while it is off the bars (rider-hands.js), and what it holds
        if (!hands) { hands = new RiderHands(mesh, { shadow: mesh.castShadow }); hands.colour(st.glove); }
        const val = (q) => (typeof q === 'function' ? q(et) : q), fw = _w1.subVectors(L.wrist, L.elbow).normalize(), aim = val(D.aim?.[L.s]); if (aim) fw.lerp(side3(aim, L.sign, _w2).normalize().applyAxisAngle(_yUp, turned), ew).normalize();
        const pa = side3(val(D.palm?.[L.s]) || [0, 0, 1], L.sign, _w2).normalize().applyAxisAngle(_yUp, turned); hands.show(L.s, val(D.hand?.[L.s]) || 'open', L.wrist, fw, pa);
        const it = D.props?.[L.s]; if (it && et >= (it.from ?? 0.25) && et <= (it.to ?? D.dur - 0.3)) { const g = _w3.copy(L.wrist).addScaledVector(fw, 0.058).addScaledVector(pa, 0.022); hands.hold(L.s, it.kind, g, side3(it.axis(et), L.sign, _w2)); L.held = (L.held || new THREE.Vector3()).copy(g); L.pour = it.stream?.(et); } else { hands.hide(`thing ${L.s}`); L.held = null; }
      } else if (hands) { hands.none(L.s); L.held = null; }
    }
    if (hands) { const [r, l] = sides; if (r.held && l.held && r.pour) hands.pour(_w1.copy(r.held).add(_w2.set(0.17, -0.06, 0.01)), _w3.copy(l.held).add(_w2.set(0, 0.02, 0))); else hands.hide('stream'); }
    if (st.glow) mesh.material.userData.kitU.uZs.value.x = .50 + .22 * Math.sin(st.t * 1.7) + .10 * Math.sin(st.t * 4.3);
    if (st.emote?.def.storm && !storm) stormKit(); storm?.tick(dt, speed, sides[0].wrist, st.emote?.def.storm ? st.emote.t : null);
  }

  // ---------- [olympus treatment] wings, sparks and the thunderbolt (rider-storm.js)
  let storm = null, stormP0 = null;
  const stormKit = () => (stormP0 ||= import('./rider-storm.js').then((x) => { if (gone) return null; const h = R.bones.find((b) => b.name === 'head'); return (storm = new x.StormKit({ group, head: B.head, headPivot: h.pivot, chest: B.chest, chestPivot: R.bones.find((b) => b.name === 'chest').pivot, helmetBox: geometry.userData.partBox.helmet, hubs: [FH.z, RH.z], radius: R.wheelRadius })); }).catch((err) => { stormP0 = null; console.warn?.(`storm kit: ${err?.message || err}`); return null; }));

  // ---------- [1.3.0] the bike's variants: a frame shape, a wheelset (the parts they replace hidden on the rider's mesh)
  const shown = {}, want = {};
  let tt = null, depthMat = null, gone = false;
  const uHideV = mesh.material.userData.uHide.value;
  function applyHide() {
    let x = 0, y = 0, z = 0, w = 0;
    for (const v of Object.values(shown)) for (const r of v.replaces) {
      if (r === 'Frame') x = 1; else if (r === 'cockpit' || r === 'tape') y = 1; else if (r === 'wheelF' || r === 'wallF') z = 1; else if (r === 'wheelR' || r === 'wallR') w = 1;
    }
    uHideV.set(x, y, z, w);
    if ((x || y || z || w) && !depthMat) depthMat = hidingDepthMaterial(mesh.material.userData.uHide, mesh.material.userData.kitU.uTrack, mesh.material.userData.kitU.uOffBar);
    mesh.customDepthMaterial = x || y || z || w ? depthMat : undefined;
    tt = Object.values(shown).find((v) => v.rig?.tt)?.rig || null;
  }
  function setVariant(slot, name) {
    want[slot] = name || null;
    if ((shown[slot]?.name || null) === (name || null)) return Promise.resolve();
    const cur = shown[slot];
    if (cur) { cur.mesh.removeFromParent(); cur.mesh.material.dispose(); delete shown[slot]; applyHide(); }
    if (!name) return Promise.resolve();
    return loadVariant(name).then((v) => {
      if (gone || want[slot] !== name || shown[slot]) return;
      const mat = riderMaterial(mesh.material.map, null, { kitU: mesh.material.userData.kitU, uKit: mesh.material.userData.uKit, uGone: mesh.material.userData.uGone });
      const vm = new THREE.SkinnedMesh(v.geometry, mat);
      vm.name = `bike-${name}`; vm.boundingSphere = mesh.boundingSphere; vm.castShadow = true; vm.receiveShadow = true;
      vm.bind(mesh.skeleton, new THREE.Matrix4());
      mesh.add(vm);   // (the rider's mesh's child: leans with it, skinned by its bones)
      shown[slot] = { name, mesh: vm, replaces: v.replaces, rig: v.rig };
      applyHide();
    }).catch((err) => { console.warn?.(`bike variant ${name}: ${err?.message || err}`); });
  }

  let track = null;   // [velodrome broadcast] the track bike and its helmet (rider-track.js)
  // [new riders, 2 Jan 2027] the people of js/world/rider-look.js on this bike; what he wears and who he is: redress()
  let worn = null; const redress = () => (look ? look.set(st.body, worn, !!track).then(() => { mesh.geometry = look.bike; const h = look.hangs; if (h || hair) { hair ||= new RiderHair({ mesh, headPivot: NB, shadow: mesh.castShadow }); hair.wear(h, look.hairColor); hair.shift = look.hangAt; } }).catch((err) => console.warn?.(`rider: ${err?.message || err}`)) : Promise.resolve());
  if (opts.look !== false && !OLD_RIDER) {
    const KU = mesh.material.userData; look = await import('./rider-look.js').then((x) => { if (MOBILE) x.phoneSheets(); return x.makeLook({ mesh, geometry: geo, shadow: group.children[1], light: !!light, first: opts.body?.face || 'm1', material: (q) => riderMaterial(q.map, null, { kitU: KU.kitU, uKit: KU.uKit, uGone: KU.uGone, ...q }) }); }).catch((err) => { console.warn?.(`rider: ${err?.message || err}`); return null; });
    look?.joints((h) => { for (const L of sides) { const s = L.s; J[`SH${s}`].fromArray(h.shoulder[s]); J[`ELB${s}`].fromArray(h.elbow[s]); J[`D${s}`].set(h.drop[0] * L.sign, h.drop[1], h.drop[2]); const n = new THREE.Vector3().subVectors(J[`WR${s}`], J[`SH${s}`]).cross(L.armPole).normalize(); L.upperT = L.restT(J[`SH${s}`], J[`ELB${s}`], n); L.foreT = L.restT(J[`ELB${s}`], J[`WR${s}`], n); } });
    st.body = opts.body || null; await redress();
  }
  update(new THREE.Vector3(), new THREE.Vector3(0, 0, 1), 0, 0, 0);
  const shadow = group.children[1];
  return {
    group, mesh, update,
    /** [mobile quality] the shape that casts this rider's shadow on a phone (phone-looks.js): the light model, null until it's in. */
    castGeometry: () => (lodGeometry ? shaped(lodGeometry, shape) : MOBILE ? void loadLod() : null),
    /** [rider body, 30 Dec 2026] His size, shape and hair (js/kit/body.js): { scale, shape: 'man' | 'woman' | 'neutral', hair, color }. The bike is sized with him, so the fit stays right. */
    setBody(b) { size = b?.scale || 1; shape = b?.shape || 'neutral'; group.scale.setScalar(size); if (look) { st.body = b; return redress(); } mesh.geometry = dressed(); if (b?.hair || hair) { hair ||= new RiderHair({ mesh, headPivot: NB, shadow: mesh.castShadow }); hair.wear(b?.hair, b?.color, !!track); st.body = b; } },
    get body() { return { scale: size, shape, hair: hair?.style || '' }; },
    /** [review 27 Nov] This rider's own GPU parts: its material, bone texture and ground shadow (the geometry and the
     *  atlases are shared by every rider: disposeRiderAssets). */
    dispose() {
      group.removeFromParent(); hands?.dispose(); hair?.dispose(); look?.dispose(); storm?.dispose(); track?.dispose();
      gone = true; for (const v of Object.values(shown)) v.mesh.material.dispose(); depthMat?.dispose();
      mesh.material.dispose(); mesh.skeleton?.dispose();
      shadow.geometry.dispose(); shadow.material.map?.dispose(); shadow.material.dispose();
    },
    get triangles() { return look ? look.triangles : geo.index.count / 3; }, get look() { return look?.state || null; },
    /**
     * [7.5] Lean the bike and rider into a turn: radians, + to the rider's right. The whole model (bike, rider, the
     * pedalling) rolls about the tyres' contact line (the model's ground line along its length), so the wheels stay
     * on the road; the shadow stays flat on it. The caller eases it (js/world/pose.js stepLean).
     */
    setLean(rad) { mesh.rotation.z = rad || 0; },
    /** [monza, 28 Dec 2026] The road itself leans (core/road-bank.js): the soft shadow lies on it. */
    setSlope(rad) { slope = rad || 0; shadow.rotation.y = -(rad || 0); },
    /** [velodrome broadcast, 28 Dec 2026] Put him on a track bike in an aero helmet, whatever bike his kit has (the velodrome only). K: a TrackKit's class (rider-track.js). */
    setTrackBike(K) { if (track || light) return; track = new K({ bike: B.bike, head: B.head, headPivot: R.bones.find((b) => b.name === 'head').pivot }); mesh.material.userData.kitU.uTrack.value = 1; if (look) { const h = track.all[2]; h.rotation.x = -.20; h.position.y = -.026; h.position.z = -.006; }      // (its tail along his back, on a head carried lower)
      if (!Object.keys(want).length) this.setKit(null); if (st.body || look) this.setBody(st.body); },
    /**
     * [rider kit, 13 Dec] Dress the rider in a kit (js/kit/catalog.js resolveKit): { jersey: { a, b, p, q, pattern },
     * shorts, frame: { a, b }, wheels } as CSS colours; null: the atlas as painted (or the hue turn, kitHue). The hue turn
     * is switched off while a kit is on.
     */
    setKit(kit) {
      const U = mesh.material.userData.kitU, uk = mesh.material.userData.uKit.value; worn = kit; const bodyP = kit?.body ? this.setBody(kit.body) : redress();      // ([rider body] who wears it)
      st.glove = kit?.gloves || null; hands?.colour(st.glove);
      if (!kit) { U.uKS.value.x = 0; U.uSv.value.w = U.uLg.value.w = U.uSk.value.w = U.uHm.value.w = U.uGl.value.w = U.uSo.value.w = U.uGv.value.w = 0; U.uLogoOn.value = 0; uk.z = turned; track?.paint(null); storm?.wear({}); st.glow = 0; return Promise.all([setVariant('frame', track ? 'frame-tt' : null), setVariant('wheels', track ? 'wheels-disc' : null)]).then(() => {}); }
      if (track) { kit = { ...kit, bike: 'tt', wheelset: 'disc' }; track.paint(kit); }
      uk.z = 0;   // (a kit has its own colours: the hue turn on top of it turned the skin and spoiled them)
      const tb = geometry.userData.partBox?.trunk;
      const h = tb ? tb.max[1] - tb.min[1] : 1;   // (the jersey's own height on the trunk: from 30 % up to 13 % under its top — the shorts below)
      U.uKS.value.set(1, PATTERNS[kit.jersey?.pattern] ?? 0, tb ? tb.min[1] + h * .3 : 0, tb ? tb.max[1] - h * .13 : 1);
      const set = (u, css, fb) => u.value.set(css || fb);   // (three's colour management: CSS sRGB in, linear stored)
      set(U.uJA, kit.jersey?.a, '#ff7a1a'); set(U.uJB, kit.jersey?.b, '#1f2a44'); set(U.uJP, kit.jersey?.p, '#ffffff'); set(U.uJQ, kit.jersey?.q, '#000000');
      set(U.uSh, kit.shorts, '#121418'); set(U.uFA, kit.frame?.a, '#1f2a44'); set(U.uFB, kit.frame?.b, '#ff7a1a'); set(U.uWh, kit.wheels, '#16171a');
      { const on = (u, css) => { if (css) { const q = new THREE.Color(css); u.value.set(q.r, q.g, q.b, 1); } else u.value.w = 0; }; on(U.uSv, kit.long?.arms); on(U.uLg, kit.long?.legs); long = kit.long || null; mesh.geometry = dressed(); }      // ([philadelphia] long sleeves, long trousers)
      if (kit.skin) { const sc = new THREE.Color(kit.skin); U.uSk.value.set(sc.r, sc.g, sc.b, 1); } else U.uSk.value.w = 0;
      // ([home, 14 Dec] the helmet's own colour, or the kit's; socks to 11 % up the leg from its lowest point)
      if (kit.helmet) { const hc = new THREE.Color(kit.helmet); U.uHm.value.set(hc.r, hc.g, hc.b, 1); } else U.uHm.value.w = 0;
      if (kit.glasses) { const gc = new THREE.Color(kit.glasses); U.uGl.value.set(gc.r, gc.g, gc.b, 1); } else U.uGl.value.w = 0;
      const lb = geometry.userData.partBox?.legR;
      if (kit.socks && lb) { const so = new THREE.Color(kit.socks); U.uSo.value.set(so.r, so.g, so.b, 1); U.uSoY.value = lb.min[1] + (lb.max[1] - lb.min[1]) * .11; } else U.uSo.value.w = 0;
      // ([1.3.0] the bar tape, the tyres' sidewalls, the gloves, the frame's design; the frame shape and wheelset: variants)
      const v4 = (u, css, w = 1) => { const c = new THREE.Color(css); u.value.set(c.r, c.g, c.b, w); };
      if (kit.tape?.a) { v4(U.uTp, kit.tape.a); v4(U.uTp2, kit.tape.b || kit.tape.a, TAPE_PATTERNS[kit.tape.pattern] ?? 0); } else U.uTp.value.w = 0;
      if (kit.tyres) v4(U.uTy, kit.tyres); else U.uTy.value.w = 0;
      if (kit.gloves) v4(U.uGv, kit.gloves); else U.uGv.value.w = 0;
      U.uFD.value = FRAME_DESIGNS[kit.frame?.design] ?? 0;
      // ([olympus treatment] a kit that glows, and the parts that are more than paint: rider-storm.js, loaded when first asked for)
      const Zk = kit.storm || {}; st.glow = kit.jersey?.pattern === 'storm' || kit.frame?.design === 'storm' || Zk.shorts || Zk.sparks ? 1 : 0; U.uZs.value.set(st.glow * .55, Zk.shorts ? 1 : 0, Zk.sparks ? 1 : 0, 0); if (st.glow) U.uZc.value.set(Zk.color || '#ffc83a');
      const stormP = Zk.wings || Zk.sparks || Zk.hat || Zk.hood || storm ? stormKit().then((z) => { z?.wear({ wings: Zk.wings && !(look && ['cap', 'bare'].includes(look.state?.head)), sparks: Zk.sparks, hat: look ? null : Zk.hat, hood: Zk.hood }); offBar.z = z && Zk.hat && !look ? 1 : 0; }) : null;
      const bikeP = Promise.all([stormP, setVariant('frame', kit.bike && kit.bike !== 'road' ? `frame-${kit.bike}` : null),
        setVariant('wheels', kit.wheelset && kit.wheelset !== 'mid' ? `wheels-${kit.wheelset}` : null)]);
      const logo = kit.jersey?.logo;
      U.uLogoOn.value = 0; U.uLogo.value = BLANK_LOGO; this._logo = logo || null;
      // (returns when the logo is on: a still that renders once — tools/rider-preview.html — waits for it)
      return Promise.all([bodyP, bikeP, logo ? logoTexture(logo).then((t) => { if (this._logo === logo) { U.uLogo.value = t; U.uLogoOn.value = 1; } }).catch(() => {}) : null]).then(() => {});
    },
    get lean() { return mesh.rotation.z; },
    /** Force a posture ('seated' | 'standing' | 'sprint' | 'tuck'), or null to let grade + effort decide. */
    setPosture(p) { st.forced = p && POSTURES[p] ? p : null; st.since = 99; },
    get posture() { return st.posture; },
    /** [1.3.1] Play an emote (EMOTES): it waits (up to EMOTE_RULES.waitS) until the arms can leave the bars. */
/** where his hand is now, in the world, into v */ handAt(side, v) { const L = sides.find((q) => q.s === side); if (!L) return null; v.copy(L.wrist); v.y += .06; return group.localToWorld(v); },
    emote(name, { force = false, slow = 1 } = {}) { if (!EMOTES[name] && !HABITS[name]) return false; st.emoteQ = { name, at: st.t, force, slow }; return true; },
    /** The emote playing, or waiting, or null. */
    get emoting() { return st.emote?.name || st.emoteQ?.name || null; },
    /** [1.3.0] the bike's variants shown: { frame, wheels } (names, or null). */
    get bike() { return { frame: shown.frame?.name || null, wheels: shown.wheels?.name || null, tt: !!tt }; },
    get blend() { return { ...st.w }; },
  };
}
