// Toolbox figures: farm animals (CNY, SKAN; user, 23 Nov 2026: "Animal models - farmland"). Chose: dairy cows
// (Holsteins, some Jerseys), horses in paddocks (some in turnout blankets), sheep and goats, chickens, a barn cat,
// geese and ducks on the ponds; kept at a medium distance from the road; minimal animation (grazing head bob, tail
// swish, a few walking slowly); no reaction to the rider; the style of the realistic people (soft shapes, muted
// natural colours, no outlines).
//
// One small geometry per breed / coat (+Z forward, ground y = 0), built from soft blobs (ellipsoids, rods). Per
// vertex aAnim: (part, pivot y, pivot z, amplitude): part 0 body, 1 head and neck (pitched down to graze about
// the neck's root), 2 tail (swishes about its root), 3–6 the legs (FL, FR, BL, BR: swing about the hip when
// walking), 8 a soft contact shadow under the animal (drawn dark), 9 a Holstein coat (black patches from a noise
// in the shader). Per instance (instanceColor, as data): r phase 0–1, g walking 0/1, b walking circle radius / 20.
// A walker goes slowly round a small circle about its spot (a pond bird drifts round it); the rest stand grazing.
// Animation is all in the vertex shader (uTime): no per-frame CPU work.
import { islandicHorses } from './animals-iceland.js';
import { mustangs } from './animals-mustang.js';      // [buttevalley treatment]
import * as THREE from '../../../../../vendor/three.js';
import { VehBuilder } from './vehicles.js';
import { vhash } from '../../core/random.js';
import { moreAnimals } from './animals-more.js';
import { riderAnimals } from './animals-riders.js';   // [cairo]
import { northAnimals } from './animals-north.js';
import { groveAnimals } from './animals-grove.js';
import { highlandAnimals } from './animals-highland.js';
import { musterAnimals } from './animals-muster.js';      // [crownrange treatment]
import { alpineAnimals } from './animals-alps.js';      // [tremola treatment]
import { eastAnimals } from './animals-east.js';
import { capeAnimals } from './animals-cape.js';   // [capepoint treatment]
import { HASH_GLSL } from '../../materials/glsl-noise.js';   // [review 27 Nov] the shared sin-free hash and value noise
import { anchor } from '../../core/shader-patch.js';   // [review 27 Nov] T8: a missing shader anchor throws

const PART_ANIM = { BODY: 0, HEAD: 1, TAIL: 2, FL: 3, FR: 4, BL: 5, BR: 6, SHADOW: 8, PATCH: 10 };   // (PATCH: + a part, a Holstein's coat)
const P = PART_ANIM;

class AnimalBuilder extends VehBuilder {
  constructor() { super(false); }
  /** colour and part; pivot (y, z) and amplitude for the moving parts */
  paint(color, part = P.BODY, py = 0, pz = 0, amp = 0) { this.set(color, part); this.st.wheel = [py, pz, amp]; return this; }
  /** an ellipsoid pitched by `pitch` (radians, nose down positive) about its centre */
  blob(c, r, pitch = 0, lat = 5, lon = 8) {
    const base = this.p.length / 3;
    this.ellipsoid(c, r, lat, lon);
    if (pitch) {
      const cs = Math.cos(pitch), sn = Math.sin(pitch);
      for (let k = base; k < this.p.length / 3; k++) {
        const y = this.p[k * 3 + 1] - c[1], z = this.p[k * 3 + 2] - c[2], ny = this.n[k * 3 + 1], nz = this.n[k * 3 + 2];
        this.p[k * 3 + 1] = c[1] + y * cs - z * sn; this.p[k * 3 + 2] = c[2] + y * sn + z * cs;
        this.n[k * 3 + 1] = ny * cs - nz * sn; this.n[k * 3 + 2] = ny * sn + nz * cs;
      }
    }
    return this;
  }
  /** the soft contact shadow: a flat dark ellipse just above the ground */
  shadow(rx, rz, z = 0) {
    this.paint('#2b2f22', P.SHADOW); rx *= 0.8; rz *= 0.85;
    const seg = 10, base = this.v(0, 0.025, z, 0, 1, 0);
    for (let k = 0; k <= seg; k++) { const a = k / seg * Math.PI * 2; this.v(Math.cos(a) * rx, 0.025, z + Math.sin(a) * rz, 0, 1, 0); }
    for (let k = 0; k < seg; k++) this.tri(base, base + 2 + k, base + 1 + k);
    return this;
  }
  /** four legs: hips at (±x, hipY, zF / zB), down to the ground; hooves (or feet) in `hoof` */
  legs(x, hipY, zF, zB, r, col, hoof, amp = 0.32, seg = 5) {
    const parts = [[x, zF, P.FL], [-x, zF, P.FR], [x, zB, P.BL], [-x, zB, P.BR]];
    for (const [lx, lz, part] of parts) {
      this.paint(col, part, hipY, lz, amp).rod([lx, hipY, lz], [lx, 0.12, lz + 0.02], r, seg);
      this.paint(hoof, part, hipY, lz, amp).rod([lx, 0.12, lz + 0.02], [lx, 0.0, lz + 0.03], r * 0.95, seg);
    }
    return this;
  }
  geometry() {
    const g = super.geometry();
    g.setAttribute('aAnim', g.attributes.aVeh); g.deleteAttribute('aVeh');
    return g;
  }
}

// ---------------------------------------------------------------- the animals
function cow(M, { coat = '#f2f0ea', patches = true, nose = '#d9a59a', jersey = false, face = '#8a6040' } = {}) {
  const body = patches ? P.PATCH + P.BODY : P.BODY, dark = jersey ? '#3a2a20' : '#1d1c1c';
  M.shadow(0.55, 1.15);
  M.paint(coat, body).blob([0, 1.02, -0.05], [0.36, 0.38, 0.95], 0, 6, 10);           // barrel
  M.paint(coat, body).blob([0, 0.86, 0.0], [0.33, 0.3, 0.7], 0, 4, 8);               // belly
  M.paint(coat, body).blob([0, 1.12, -0.72], [0.34, 0.3, 0.35], 0, 4, 8);            // hips
  M.paint('#e8b9ae').blob([0, 0.66, -0.55], [0.17, 0.12, 0.17], 0, 3, 6);             // udder
  // neck and head: pitched down to graze about the neck's root (0, 1.18, 0.78)
  const H = [P.HEAD, 1.18, 0.78, 0.95];
  M.paint(coat, patches ? P.PATCH + P.HEAD : P.HEAD, ...H.slice(1)).blob([0, 1.14, 1.0], [0.2, 0.26, 0.34], -0.35, 4, 8);
  M.paint(jersey ? face : dark, P.HEAD, ...H.slice(1)).blob([0, 1.12, 1.42], [0.15, 0.17, 0.27], 0.55, 4, 8);
  M.paint(jersey ? '#2c2420' : nose, P.HEAD, ...H.slice(1)).blob([0, 0.98, 1.62], [0.11, 0.09, 0.08], 0.3, 3, 6);
  M.paint(dark, P.HEAD, ...H.slice(1)); for (const s of [1, -1]) M.blob([s * 0.17, 1.28, 1.28], [0.1, 0.04, 0.06], 0, 2, 5);
  // tail
  M.paint(coat, P.TAIL, 1.3, -1.0, 0.45).rod([0, 1.3, -1.0], [0, 0.62, -1.08], 0.035, 4);
  M.paint(dark, P.TAIL, 1.3, -1.0, 0.45).blob([0, 0.56, -1.08], [0.05, 0.11, 0.05], 0, 2, 5);
  M.legs(0.2, 0.85, 0.62, -0.68, 0.075, coat, '#2b2622');
}
function horse(M, { coat = '#6b3e22', mane = '#1e1612', socks = null, blanket = null, lean = -0.62 } = {}) {
  M.shadow(0.5, 1.05);
  M.paint(coat).blob([0, 1.28, -0.05], [0.3, 0.33, 0.82], 0, 6, 10);
  M.paint(coat).blob([0, 1.33, -0.62], [0.3, 0.3, 0.33], 0, 4, 8);
  M.paint(coat).blob([0, 1.33, 0.55], [0.29, 0.31, 0.32], 0, 4, 8);
  if (blanket) {   // a turnout blanket over the back and barrel, a band round the chest
    M.paint(blanket).blob([0, 1.36, -0.05], [0.335, 0.31, 0.86], 0, 5, 10);
    M.paint('#d8d2c2').blob([0, 1.12, -0.05], [0.338, 0.05, 0.8], 0, 2, 10);
  }
  const H = [1.55, 0.78, 1.15];
  M.paint(coat, P.HEAD, ...H).blob([0, 1.7, 0.96], [0.12, 0.34, 0.17], lean, 4, 8);   // the neck, raised
  M.paint(coat, P.HEAD, ...H).blob([0, 1.92, 1.26], [0.095, 0.115, 0.3], 0.85, 4, 8);   // the head
  M.paint('#2a2220', P.HEAD, ...H).blob([0, 1.72, 1.48], [0.09, 0.09, 0.1], 0.6, 3, 6);
  M.paint(mane, P.HEAD, ...H).blob([0, 1.86, 0.92], [0.05, 0.3, 0.2], lean, 3, 6);
  M.paint(coat, P.HEAD, ...H); for (const s of [1, -1]) M.blob([s * 0.07, 2.12, 1.14], [0.03, 0.08, 0.03], 0, 2, 4);
  M.paint(mane, P.TAIL, 1.45, -0.92, 0.4).blob([0, 1.0, -1.02], [0.07, 0.45, 0.08], -0.2, 3, 6);
  const sock = socks || coat;
  for (const [lx, lz, part] of [[0.17, 0.55, P.FL], [-0.17, 0.55, P.FR], [0.17, -0.6, P.BL], [-0.17, -0.6, P.BR]]) {
    M.paint(coat, part, 1.05, lz, 0.3).rod([lx, 1.05, lz], [lx, 0.35, lz + 0.02], 0.065, 5);
    M.paint(sock, part, 1.05, lz, 0.3).rod([lx, 0.35, lz + 0.02], [lx, 0.06, lz + 0.03], 0.05, 5);
    M.paint('#2a2420', part, 1.05, lz, 0.3).rod([lx, 0.06, lz + 0.03], [lx, 0.0, lz + 0.04], 0.06, 5);
  }
}
/** [out-west] A mule deer: a slim grey-brown body on long thin legs, the big mule ears, a white rump patch and a small
 *  black-tipped tail, the head down to browse (a buck: forked antlers). */
function muleDeer(M, { buck = false } = {}) {
  const coat = '#8c7a66', pale = '#e6ddd0';
  M.shadow(0.36, 0.78);
  M.paint(coat).blob([0, 1.0, -0.05], [0.21, 0.24, 0.6], 0, 6, 10);                  // barrel
  M.paint(coat).blob([0, 1.04, -0.45], [0.21, 0.22, 0.24], 0, 4, 8);                 // haunch
  M.paint(pale).blob([0, 1.06, -0.66], [0.15, 0.17, 0.06], 0, 3, 6);                 // the white rump
  M.paint(pale).blob([0, 0.84, 0.0], [0.17, 0.08, 0.45], 0, 3, 8);                   // the pale belly
  const H = [P.HEAD, 1.18, 0.42, 0.9];
  M.paint(coat, ...H).blob([0, 1.14, 0.62], [0.09, 0.24, 0.12], -0.75, 4, 8);         // the neck, reaching down
  M.paint('#6f6152', ...H).blob([0, 0.96, 0.86], [0.08, 0.09, 0.2], 0.9, 4, 8);       // the head
  M.paint('#1f1a16', ...H).blob([0, 0.86, 1.0], [0.04, 0.04, 0.04], 0, 2, 4);         // the nose
  M.paint(coat, ...H); for (const s of [1, -1]) M.blob([s * 0.13, 1.1, 0.8], [0.1, 0.05, 0.03], 0.3, 2, 5);   // the mule ears
  if (buck) { M.paint('#cbbfa8', ...H); for (const s of [1, -1]) { M.rod([s * 0.05, 1.1, 0.78], [s * 0.18, 1.34, 0.7], 0.018, 3); M.rod([s * 0.18, 1.34, 0.7], [s * 0.2, 1.45, 0.8], 0.014, 3); M.rod([s * 0.18, 1.34, 0.7], [s * 0.26, 1.42, 0.6], 0.014, 3); } }
  M.paint(pale, P.TAIL, 1.12, -0.7, 0.3).blob([0, 1.0, -0.73], [0.04, 0.1, 0.03], -0.2, 2, 5);
  M.paint('#1f1a16', P.TAIL, 1.12, -0.7, 0.3).blob([0, 0.9, -0.74], [0.035, 0.04, 0.03], 0, 2, 4);
  M.legs(0.12, 0.85, 0.4, -0.48, 0.036, '#7e6d5a', '#2a2420', 0.3, 4);
}
/** [out-west] A black-tailed jackrabbit: crouched, the huge black-tipped ears up, long hind feet. */
function jackrabbit(M) {
  const fur = '#9a8468';
  M.shadow(0.12, 0.22);
  M.paint(fur).blob([0, 0.16, -0.03], [0.1, 0.12, 0.2], -0.2, 4, 7);
  M.paint('#e6ddd0').blob([0, 0.1, 0.02], [0.08, 0.06, 0.14], 0, 3, 6);
  M.paint(fur).blob([0, 0.06, -0.12], [0.05, 0.04, 0.14], 0, 3, 5);   // the hind feet
  const H = [P.HEAD, 0.24, 0.12, 0.35];
  M.paint(fur, ...H).blob([0, 0.26, 0.17], [0.06, 0.065, 0.08], 0.2, 3, 6);
  M.paint(fur, ...H); for (const s of [1, -1]) M.blob([s * 0.035, 0.42, 0.12], [0.022, 0.13, 0.04], -0.15, 2, 5);
  M.paint('#2a2420', ...H); for (const s of [1, -1]) M.blob([s * 0.035, 0.53, 0.1], [0.018, 0.03, 0.03], 0, 2, 4);
  M.paint('#2a2420', P.TAIL, 0.2, -0.22, 0.3).blob([0, 0.2, -0.23], [0.03, 0.035, 0.03], 0, 2, 4);
  M.legs(0.05, 0.12, 0.1, -0.05, 0.016, fur, '#8a7458', 0.2, 3);
}
/** [out-west] A coyote: lean, grizzled grey-tan, a bushy black-tipped tail hanging low, the nose down to scent. */
function coyote(M, { fur = '#9c8466', pale = '#d9cbb4' } = {}) {   // ([11 Dec] the colours: the Lande's border collie is a black-and-white coyote)
  M.shadow(0.22, 0.5);
  M.paint(fur).blob([0, 0.5, 0], [0.13, 0.15, 0.4], 0, 5, 9);
  M.paint(pale).blob([0, 0.42, 0.05], [0.1, 0.07, 0.3], 0, 3, 7);
  const H = [P.HEAD, 0.58, 0.32, 0.6];
  M.paint(fur, ...H).blob([0, 0.58, 0.42], [0.08, 0.1, 0.12], -0.4, 3, 6);
  M.paint(fur, ...H).blob([0, 0.52, 0.56], [0.06, 0.06, 0.12], 0.5, 3, 6);
  M.paint('#2a2420', ...H).blob([0, 0.46, 0.66], [0.025, 0.025, 0.025], 0, 2, 4);
  M.paint(fur, ...H); for (const s of [1, -1]) M.rod([s * 0.04, 0.64, 0.46], [s * 0.05, 0.74, 0.44], 0.025, 3);
  M.paint(fur, P.TAIL, 0.5, -0.38, 0.3).blob([0, 0.36, -0.5], [0.06, 0.16, 0.06], 0.4, 3, 6);
  M.paint('#2a2420', P.TAIL, 0.5, -0.38, 0.3).blob([0, 0.23, -0.55], [0.04, 0.05, 0.04], 0, 2, 4);
  M.legs(0.07, 0.42, 0.28, -0.28, 0.025, fur, '#5a4a3a', 0.35, 4);
}
/** [out-west] A side-blotched lizard basking on the rock: a low, flat body, a long tapering tail. */
function lizard(M) {
  const skin = '#8a7a5c';
  M.paint(skin).blob([0, 0.025, 0], [0.025, 0.018, 0.06], 0, 3, 6);
  M.paint(skin, P.HEAD, 0.03, 0.06, 0.3).blob([0, 0.03, 0.075], [0.018, 0.014, 0.025], 0, 2, 5);
  M.paint('#6a5a44', P.TAIL, 0.02, -0.06, 0.5).rod([0, 0.02, -0.055], [0.02, 0.012, -0.17], 0.01, 3);
  for (const [x, z, part] of [[0.03, 0.04, P.FL], [-0.03, 0.04, P.FR], [0.03, -0.035, P.BL], [-0.03, -0.035, P.BR]]) M.paint(skin, part, 0.02, z, 0.1).rod([x * .6, 0.02, z], [x * 1.4, 0.003, z + 0.01], 0.006, 3);
}
function sheep(M, { wool = '#e6dfcd', face = '#efe9dc' } = {}) {
  M.shadow(0.36, 0.6);
  M.paint(wool).blob([0, 0.68, 0], [0.3, 0.3, 0.52], 0, 5, 9);
  M.paint(wool).blob([0, 0.74, -0.25], [0.28, 0.27, 0.3], 0, 4, 8);
  const H = [0.78, 0.42, 0.75];
  M.paint(wool, P.HEAD, ...H).blob([0, 0.82, 0.5], [0.17, 0.2, 0.17], 0, 4, 7);
  M.paint(face, P.HEAD, ...H).blob([0, 0.84, 0.7], [0.09, 0.11, 0.17], 0.55, 4, 7);
  M.paint(face, P.HEAD, ...H); for (const s of [1, -1]) M.blob([s * 0.13, 0.9, 0.62], [0.07, 0.025, 0.04], 0, 2, 4);
  M.paint(wool, P.TAIL, 0.75, -0.5, 0.35).blob([0, 0.62, -0.56], [0.06, 0.11, 0.05], 0, 2, 5);
  M.legs(0.13, 0.5, 0.3, -0.32, 0.035, face === '#1f1b18' ? '#1f1b18' : '#d8cfbd', '#2a2420', 0.35, 4);
}
function goat(M, { coat = '#ece8de', horn = '#8c8070' } = {}) {
  M.shadow(0.3, 0.55);
  M.paint(coat).blob([0, 0.7, 0], [0.21, 0.24, 0.48], 0, 5, 9);
  const H = [0.82, 0.4, 0.8];
  M.paint(coat, P.HEAD, ...H).blob([0, 0.92, 0.48], [0.09, 0.19, 0.12], -0.5, 3, 6);
  M.paint(coat, P.HEAD, ...H).blob([0, 1.05, 0.64], [0.08, 0.09, 0.17], 0.5, 3, 6);
  M.paint(horn, P.HEAD, ...H); for (const s of [1, -1]) M.rod([s * 0.04, 1.12, 0.6], [s * 0.07, 1.24, 0.5], 0.018, 3);
  M.paint(coat, P.HEAD, ...H); for (const s of [1, -1]) M.blob([s * 0.11, 1.08, 0.58], [0.07, 0.025, 0.035], 0, 2, 4);
  M.paint(coat, P.TAIL, 0.82, -0.46, 0.5).rod([0, 0.82, -0.46], [0, 0.95, -0.52], 0.025, 3);
  M.legs(0.12, 0.55, 0.3, -0.3, 0.035, coat, '#3a3028', 0.35, 4);
}
function chicken(M, { plumage = '#f2efe6' } = {}) {
  M.shadow(0.12, 0.15);
  M.paint(plumage).blob([0, 0.26, 0], [0.1, 0.11, 0.15], -0.2, 4, 7);
  M.paint(plumage, P.TAIL, 0.3, -0.12, 0.3).blob([0, 0.34, -0.15], [0.03, 0.09, 0.06], 0.4, 2, 5);
  const H = [0.3, 0.08, 0.9];
  M.paint(plumage, P.HEAD, ...H).blob([0, 0.4, 0.12], [0.05, 0.07, 0.05], 0, 3, 6);
  M.paint('#c8231b', P.HEAD, ...H).blob([0, 0.47, 0.13], [0.012, 0.03, 0.035], 0, 2, 4);
  M.paint('#d89a2a', P.HEAD, ...H).blob([0, 0.39, 0.18], [0.015, 0.012, 0.025], 0, 2, 4);
  for (const [s, part] of [[1, P.FL], [-1, P.FR]]) M.paint('#d6a43a', part, 0.18, 0, 0.5).rod([s * 0.04, 0.18, 0], [s * 0.04, 0.0, 0.02], 0.01, 3);
}
function cat(M, { fur = '#4a4038' } = {}) {   // sitting, upright, by the barn
  M.shadow(0.12, 0.18);
  M.paint(fur).blob([0, 0.14, -0.02], [0.1, 0.14, 0.13], 0, 4, 7);
  M.paint(fur).blob([0, 0.2, 0.06], [0.07, 0.13, 0.06], -0.3, 3, 6);
  const H = [0.26, 0.07, 0.25];
  M.paint(fur, P.HEAD, ...H).blob([0, 0.33, 0.08], [0.06, 0.055, 0.055], 0, 3, 6);
  M.paint(fur, P.HEAD, ...H); for (const s of [1, -1]) M.rod([s * 0.03, 0.37, 0.08], [s * 0.04, 0.41, 0.08], 0.014, 3);
  M.paint(fur, P.TAIL, 0.04, -0.14, 0.6).rod([0, 0.04, -0.14], [0.1, 0.02, -0.02], 0.016, 3).rod([0.1, 0.02, -0.02], [0.14, 0.02, 0.1], 0.015, 3);
}
function goose(M, { plumage = '#f1efe8', bill = '#e08a2a', swim = true } = {}) {
  if (!swim) M.shadow(0.18, 0.3);
  const y = swim ? 0.06 : 0.38;
  M.paint(plumage).blob([0, y + 0.05, 0], [0.15, 0.13, 0.3], -0.1, 4, 8);
  M.paint(plumage, P.TAIL, y + 0.12, -0.28, 0.2).blob([0, y + 0.13, -0.3], [0.07, 0.04, 0.08], 0.4, 2, 5);
  const H = [y + 0.15, 0.2, swim ? 0.25 : 0.8];
  M.paint(plumage, P.HEAD, ...H).rod([0, y + 0.12, 0.2], [0, y + 0.42, 0.27], 0.04, 4);
  M.paint(plumage, P.HEAD, ...H).blob([0, y + 0.45, 0.3], [0.045, 0.05, 0.07], 0, 3, 6);
  M.paint(bill, P.HEAD, ...H).blob([0, y + 0.43, 0.39], [0.02, 0.018, 0.05], 0, 2, 4);
  if (!swim) for (const [s, part] of [[1, P.FL], [-1, P.FR]]) M.paint(bill, part, y - 0.05, 0, 0.4).rod([s * 0.06, y - 0.05, 0], [s * 0.06, 0.0, 0.03], 0.015, 3);
}
function duck(M, { body = '#f3efe2', head = null, bill = '#e9a43a' } = {}) {
  const y = 0.04;
  M.paint(body).blob([0, y + 0.04, 0], [0.1, 0.08, 0.19], -0.1, 4, 7);
  M.paint(body, P.TAIL, y + 0.08, -0.17, 0.25).blob([0, y + 0.1, -0.19], [0.04, 0.03, 0.05], 0.5, 2, 4);
  const H = [y + 0.1, 0.12, 0.3];
  M.paint(head || body, P.HEAD, ...H).blob([0, y + 0.19, 0.15], [0.045, 0.05, 0.055], 0, 3, 6);
  M.paint(bill, P.HEAD, ...H).blob([0, y + 0.17, 0.22], [0.02, 0.012, 0.04], 0, 2, 4);
}

// ---- [route polish 5, 17 Dec 2026] the regions' own animals ("Animals that fit the region"), the same soft shapes and the same shader
/** A camelid: llama, alpaca, vicuña (a long neck carried high; wool; banana ears). */
function llama(M, { coat = '#e9e0cd', saddle = null, face = null, slim = 1, wool = 1, neck = 1 } = {}) {
  M.shadow(0.36, 0.7);
  M.paint(coat).blob([0, 0.98, 0], [0.25 * slim * wool, 0.28 * wool, 0.56], 0, 6, 9);
  M.paint(saddle || coat).blob([0, 1.1, -0.12], [0.24 * slim * wool, 0.19 * wool, 0.4], 0, 4, 8);
  M.paint(coat).blob([0, 1.0, -0.42], [0.23 * slim * wool, 0.26, 0.22], 0, 4, 7);
  const H = [P.HEAD, 1.15, 0.42, 0.5], f = face || coat, t = 1.15 + 0.72 * neck;
  M.paint(coat, ...H).blob([0, 1.15 + 0.34 * neck, 0.55], [0.115 * wool, 0.46 * neck, 0.13 * wool], 0.12, 5, 8);
  M.paint(f, ...H).blob([0, t, 0.7], [0.085, 0.09, 0.17], 0.25, 4, 7);
  M.paint('#3a2f28', ...H).blob([0, t - 0.05, 0.85], [0.04, 0.035, 0.035], 0, 2, 5);
  M.paint(f, ...H); for (const s of [1, -1]) M.blob([s * 0.055, t + 0.17, 0.62], [0.022, 0.1, 0.03], 0, 3, 5);
  if (wool > 1.1) M.paint(coat, ...H).blob([0, t + 0.08, 0.62], [0.1, 0.09, 0.1], 0, 3, 6);   // an alpaca's topknot
  M.paint(coat, P.TAIL, 1.12, -0.58, 0.3).blob([0, 1.08, -0.66], [0.07, 0.12, 0.07], 0.5, 3, 5);
  M.legs(0.13, 0.8, 0.36, -0.4, 0.055 * wool * slim, coat, '#3a3028', 0.32, 5);
}
/** A dromedary: one hump, a long curved neck, a saddle cloth if it is a working one. */
function dromedary(M, { coat = '#c79a66', cloth = null } = {}) {
  M.shadow(0.6, 1.2);
  M.paint(coat).blob([0, 1.5, 0], [0.38, 0.42, 0.88], 0, 6, 10); M.paint(coat).blob([0, 1.94, -0.1], [0.24, 0.34, 0.4], 0, 5, 8);
  M.paint(coat).blob([0, 1.5, -0.6], [0.34, 0.36, 0.36], 0, 4, 8);
  if (cloth) { M.paint(cloth).blob([0, 1.7, -0.05], [0.405, 0.3, 0.46], 0, 5, 9); M.paint('#e8dcc0').blob([0, 1.56, -0.05], [0.41, 0.05, 0.47], 0, 2, 9); }
  const H = [P.HEAD, 1.5, 0.75, 0.45];
  M.paint(coat, ...H).blob([0, 1.42, 1.0], [0.14, 0.17, 0.4], 0.1, 4, 8); M.paint(coat, ...H).blob([0, 1.82, 1.38], [0.1, 0.46, 0.13], 0.22, 5, 8);
  M.paint(coat, ...H).blob([0, 2.24, 1.62], [0.1, 0.11, 0.25], 0.15, 4, 7); M.paint('#6b4a30', ...H).blob([0, 2.17, 1.84], [0.06, 0.05, 0.05], 0, 2, 5);
  M.paint(coat, ...H); for (const s of [1, -1]) M.blob([s * 0.09, 2.36, 1.48], [0.03, 0.05, 0.03], 0, 2, 4);
  M.paint('#8a6238', P.TAIL, 1.6, -0.9, 0.35).rod([0, 1.6, -0.92], [0, 0.95, -1.0], 0.03, 4);
  M.legs(0.2, 1.3, 0.6, -0.62, 0.075, coat, '#8a6a48', 0.28, 5);
}
/** A donkey: grey-brown, long ears, the pale muzzle and belly. */
function donkey(M, { coat = '#7d746a' } = {}) {
  M.shadow(0.4, 0.8);
  M.paint(coat).blob([0, 0.92, 0], [0.26, 0.28, 0.62], 0, 6, 9); M.paint('#d8cfc0').blob([0, 0.78, 0.02], [0.22, 0.16, 0.48], 0, 3, 8); M.paint(coat).blob([0, 0.95, -0.45], [0.25, 0.25, 0.25], 0, 4, 7);
  const H = [P.HEAD, 1.08, 0.5, 1.0];
  M.paint(coat, ...H).blob([0, 1.2, 0.68], [0.1, 0.3, 0.14], 0.6, 4, 7); M.paint(coat, ...H).blob([0, 1.34, 0.95], [0.085, 0.1, 0.24], 0.8, 4, 7); M.paint('#e2dacb', ...H).blob([0, 1.18, 1.11], [0.075, 0.075, 0.08], 0.5, 3, 6);
  M.paint('#5c544c', ...H); for (const s of [1, -1]) M.blob([s * 0.06, 1.58, 0.84], [0.028, 0.16, 0.035], -0.2, 3, 5); M.blob([0, 1.3, 0.64], [0.03, 0.26, 0.1], 0.6, 3, 5);
  M.paint('#4a433c', P.TAIL, 1.0, -0.66, 0.4).rod([0, 1.0, -0.66], [0, 0.5, -0.72], 0.028, 4);
  M.legs(0.14, 0.75, 0.4, -0.45, 0.048, coat, '#2a2622', 0.3, 5);
}
/** A mule in its towing harness: collar, bridle, girth, traces to a bar behind it, a folded blanket. [eriecanal treatment] */
function towMule(M, { coat = '#6b4a34', dark = '#2f2019', rug = '#a8382c' } = {}) {
  M.shadow(0.42, 0.85);
  M.paint(coat).blob([0, 0.97, 0.02], [0.255, 0.27, 0.6], 0, 5, 9).blob([0, 1.0, 0.4], [0.215, 0.285, 0.25], 0, 4, 8).blob([0, 1.03, -0.44], [0.25, 0.27, 0.28], 0, 4, 8);
  for (const s of [1, -1]) M.blob([s * 0.135, 0.76, 0.41], [0.085, 0.26, 0.115], 0.05, 3, 7).blob([s * 0.145, 0.78, -0.47], [0.095, 0.29, 0.15], -0.12, 3, 7);
  M.paint('#a88a6c').blob([0, 0.8, 0.0], [0.17, 0.125, 0.44], 0, 3, 7);
  const H = [P.HEAD, 1.08, 0.5, 1.0];
  M.paint(coat, ...H).blob([0, 1.22, 0.64], [0.105, 0.33, 0.165], 0.6, 4, 8).blob([0, 1.47, 0.88], [0.092, 0.12, 0.15], 0.5, 3, 7).blob([0, 1.36, 1.02], [0.07, 0.085, 0.2], 0.95, 3, 7);
  M.paint('#c9b195', ...H).blob([0, 1.23, 1.135], [0.066, 0.075, 0.075], 0.5, 3, 7);
  M.paint(dark, ...H); for (const s of [1, -1]) M.blob([s * 0.066, 1.72, 0.79], [0.03, 0.17, 0.04], -0.18, 3, 5).blob([s * 0.083, 1.47, 0.95], [0.014, 0.018, 0.02], 0, 2, 4).blob([s * 0.03, 1.235, 1.2], [0.011, 0.014, 0.01], 0, 2, 4);
  for (let k = 0; k < 6; k++) M.blob([0, 1.17 + k * 0.083, 0.44 + k * 0.066], [0.024, 0.085, 0.05], 0.6, 2, 4);
  M.paint('#8a2f22', ...H).blob([0, 1.31, 1.06], [0.079, 0.018, 0.088], -0.6, 2, 7).blob([0, 1.55, 0.85], [0.1, 0.018, 0.12], 0.5, 2, 7); for (const s of [1, -1]) M.rod([s * 0.078, 1.32, 1.05], [s * 0.088, 1.54, 0.85], 0.011, 4);
  M.paint('#3a2216').blob([0, 1.07, 0.55], [0.25, 0.335, 0.062], 0.42, 4, 9); M.paint('#c9a24a').blob([0, 1.4, 0.46], [0.035, 0.06, 0.035], 0.42, 3, 6);
  M.paint(rug).blob([0, 1.09, -0.02], [0.262, 0.185, 0.24], 0, 3, 9); M.paint('#e6d3a0').blob([0, 1.085, -0.205], [0.262, 0.187, 0.024], 0, 3, 9).blob([0, 1.085, 0.165], [0.262, 0.187, 0.024], 0, 3, 9);
  M.paint('#3a2216').blob([0, 0.965, 0.27], [0.262, 0.31, 0.03], 0, 3, 9); for (const s of [1, -1]) M.rod([s * 0.255, 1.0, 0.52], [s * 0.285, 0.86, -0.78], 0.015, 4); M.rod([-0.31, 0.86, -0.79], [0.31, 0.86, -0.79], 0.024, 5);
  M.paint(dark, P.TAIL, 1.12, -0.68, 0.4).rod([0, 1.12, -0.68], [0, 0.86, -0.78], 0.024, 5).blob([0, 0.68, -0.79], [0.042, 0.2, 0.042], 0, 3, 5);
  M.legs(0.14, 0.75, 0.42, -0.5, 0.052, coat, '#1f1712', 0.3, 6);
}
/** A kangaroo on its haunches: the tail a third leg; the head up, then down to graze. */
function kangaroo(M, { coat = '#9a7f66', pale = '#d9cab4' } = {}) {
  M.shadow(0.3, 0.55, -0.15);
  M.paint(coat).blob([0, 0.58, -0.12], [0.22, 0.32, 0.3], -0.35, 5, 9); M.paint(coat).blob([0, 0.88, 0.1], [0.15, 0.32, 0.17], 0.35, 5, 8); M.paint(pale).blob([0, 0.72, 0.1], [0.13, 0.28, 0.12], 0.1, 3, 7);
  for (const s of [1, -1]) { M.paint(coat).blob([s * 0.17, 0.42, -0.06], [0.09, 0.22, 0.22], 0.3, 4, 7); M.paint('#6f5a48', s > 0 ? P.FL : P.FR, 0.05, 0.1, 0).blob([s * 0.16, 0.05, 0.1], [0.05, 0.045, 0.27], 0, 3, 6); M.paint(coat).rod([s * 0.12, 0.95, 0.22], [s * 0.1, 0.66, 0.36], 0.03, 4); }
  const H = [P.HEAD, 1.12, 0.2, 0.7];
  M.paint(coat, ...H).blob([0, 1.2, 0.22], [0.07, 0.14, 0.08], 0.2, 3, 6); M.paint(coat, ...H).blob([0, 1.33, 0.32], [0.07, 0.08, 0.14], 0.35, 4, 7); M.paint('#3a2e26', ...H).blob([0, 1.28, 0.45], [0.035, 0.03, 0.03], 0, 2, 4);
  M.paint(coat, ...H); for (const s of [1, -1]) M.blob([s * 0.06, 1.48, 0.25], [0.03, 0.1, 0.025], -0.1, 3, 5);
  M.paint(coat, P.TAIL, 0.42, -0.35, 0.18).rod([0, 0.42, -0.36], [0, 0.08, -0.78], 0.075, 5).rod([0, 0.08, -0.78], [0, 0.04, -1.2], 0.045, 5);
}
/** A big running bird: the ostrich (black and white, pink neck) and the emu (shaggy brown, dark neck). */
function ratite(M, { body = '#26221f', wing = '#efeadf', neck = '#d8a592', leg = '#c9988a', s = 1 } = {}) {
  M.shadow(0.4 * s, 0.5 * s);
  M.paint(body).blob([0, 1.2 * s, 0], [0.32 * s, 0.31 * s, 0.5 * s], -0.1, 6, 9); M.paint(wing); for (const k of [1, -1]) M.blob([k * 0.28 * s, 1.16 * s, -0.12 * s], [0.07 * s, 0.17 * s, 0.32 * s], 0.15, 4, 7);
  M.paint(wing, P.TAIL, 1.3 * s, -0.4 * s, 0.25).blob([0, 1.32 * s, -0.52 * s], [0.18 * s, 0.17 * s, 0.14 * s], 0.5, 4, 7);
  const H = [P.HEAD, 1.4 * s, 0.4 * s, 1.5];
  M.paint(neck, ...H).rod([0, 1.35 * s, 0.4 * s], [0, 1.75 * s, 0.56 * s], 0.06 * s, 6).rod([0, 1.75 * s, 0.56 * s], [0, 2.2 * s, 0.56 * s], 0.045 * s, 6); M.paint(neck, ...H).blob([0, 2.24 * s, 0.61 * s], [0.06 * s, 0.065 * s, 0.1 * s], 0.1, 4, 7); M.paint('#8a6a4a', ...H).blob([0, 2.21 * s, 0.72 * s], [0.03 * s, 0.018 * s, 0.06 * s], 0, 2, 5);
  for (const [k, part] of [[1, P.FL], [-1, P.FR]]) { M.paint(body, part, 1.0 * s, 0, 0.4).blob([k * 0.14 * s, 0.9 * s, 0], [0.09 * s, 0.2 * s, 0.11 * s], 0, 3, 6); M.paint(leg, part, 1.0 * s, 0, 0.4).rod([k * 0.14 * s, 0.82 * s, 0], [k * 0.13 * s, 0.42 * s, -0.04 * s], 0.036 * s, 4).rod([k * 0.13 * s, 0.42 * s, -0.04 * s], [k * 0.13 * s, 0.03, 0.02 * s], 0.026 * s, 4); M.paint(leg, part, 1.0 * s, 0, 0.4).blob([k * 0.13 * s, 0.03, 0.08 * s], [0.04 * s, 0.025, 0.1 * s], 0, 2, 5); }
}
/** Deer by coat: reindeer (heavy, pale neck, swept antlers), red deer, sika (white spots), chamois and springbok (short hooked horns). */
function deer(M, { coat = '#8c6a48', neck = null, belly = '#d9c8ae', rump = '#e8dcc6', antler = null, horns = null, spots = false, s = 1, thick = 1, mask = null } = {}) {
  M.shadow(0.36 * s, 0.75 * s); const q = (a) => a.map((v) => v * s);
  M.paint(coat).blob(q([0, 0.98, -0.02]), q([0.22 * thick, 0.25 * thick, 0.6]), 0, 6, 9); M.paint(belly).blob(q([0, 0.83, 0]), q([0.18 * thick, 0.12, 0.46]), 0, 3, 8); M.paint(coat).blob(q([0, 1.0, -0.42]), q([0.21 * thick, 0.23, 0.24]), 0, 4, 7); M.paint(rump).blob(q([0, 1.0, -0.63]), q([0.14, 0.15, 0.06]), 0, 3, 6);
  if (spots) { M.paint('#f2e8d6'); for (let i = 0; i < 14; i++) { const a = i * 2.4, z = -0.5 + (i % 9) * 0.11, y = 1.02 + (i % 3) * 0.07, w = 0.215 * Math.sqrt(Math.max(0, 1 - ((y - 0.98) / 0.25) ** 2)); for (const k of [a > 0 ? 1 : 1, -1]) M.blob(q([k * w, y, z]), q([0.012, 0.022, 0.022]), 0, 2, 4); } }
  const H = [P.HEAD, 1.12 * s, 0.42 * s, 1.0], n = neck || coat;
  M.paint(n, ...H).blob(q([0, 1.22, 0.58]), q([0.1 * thick, 0.29, 0.14 * thick]), 0.55, 4, 8); M.paint(mask || coat, ...H).blob(q([0, 1.4, 0.8]), q([0.075, 0.085, 0.2]), 0.5, 4, 7); M.paint('#1f1a16', ...H).blob(q([0, 1.31, 0.96]), q([0.035, 0.035, 0.035]), 0, 2, 4);
  M.paint(coat, ...H); for (const k of [1, -1]) M.blob(q([k * 0.13, 1.5, 0.68]), q([0.08, 0.035, 0.03]), 0, 2, 5);
  if (antler) { M.paint(antler, ...H); for (const k of [1, -1]) { const A = (a, b, r) => M.rod(q([k * a[0], a[1], a[2]]), q([k * b[0], b[1], b[2]]), r * s, 4); A([0.04, 1.48, 0.72], [0.2, 1.75, 0.5], 0.02); A([0.2, 1.75, 0.5], [0.3, 2.05, 0.62], 0.017); A([0.12, 1.62, 0.6], [0.12, 1.66, 0.86], 0.014); A([0.22, 1.8, 0.52], [0.34, 1.9, 0.4], 0.013); A([0.27, 1.95, 0.58], [0.2, 2.08, 0.7], 0.012); } }
  if (horns) { M.paint(horns, ...H); for (const k of [1, -1]) { M.rod(q([k * 0.04, 1.48, 0.72]), q([k * 0.07, 1.68, 0.68]), 0.018 * s, 4); M.rod(q([k * 0.07, 1.68, 0.68]), q([k * 0.075, 1.72, 0.58]), 0.013 * s, 4); } }
  M.paint(rump, P.TAIL, 1.05 * s, -0.64 * s, 0.35).blob(q([0, 0.98, -0.68]), q([0.035, 0.09, 0.03]), -0.2, 2, 5);
  M.legs(0.12 * s, 0.85 * s, 0.4 * s, -0.46 * s, 0.037 * s * thick, coat, '#241f1b', 0.3, 5);
}
/** An African penguin: upright, black back, white front, a pink brow. */
function penguin(M) {
  M.shadow(0.14, 0.14);
  M.paint('#1f2226').blob([0, 0.3, -0.02], [0.13, 0.25, 0.12], 0, 5, 8); M.paint('#f2efe6').blob([0, 0.29, 0.035], [0.105, 0.22, 0.09], 0, 4, 7); M.paint('#1f2226'); for (const s of [1, -1]) M.blob([s * 0.135, 0.32, 0], [0.025, 0.16, 0.06], 0.1, 3, 5);
  const H = [P.HEAD, 0.48, 0, 0.35]; M.paint('#1f2226', ...H).blob([0, 0.56, 0.01], [0.065, 0.075, 0.07], 0, 4, 7); M.paint('#f2efe6', ...H); for (const s of [1, -1]) M.blob([s * 0.05, 0.56, 0.02], [0.02, 0.05, 0.04], 0, 2, 5); M.paint('#2a2a2a', ...H).blob([0, 0.55, 0.1], [0.015, 0.015, 0.045], 0, 2, 4);
  for (const [s, part] of [[1, P.FL], [-1, P.FR]]) M.paint('#3a3432', part, 0.08, 0, 0.5).blob([s * 0.05, 0.02, 0.05], [0.035, 0.02, 0.06], 0, 2, 5);
}
/** A zebra: the horse's shape, its white coat striped in the shader (a part + 20). */
function zebra(M) { const own = M.paint; M.paint = function (c, part = P.BODY, ...r) { return own.call(this, c, c === '#f0ebe0' ? part + 20 : part, ...r); }; horse(M, { coat: '#f0ebe0', mane: '#1e1a18', lean: 0.62 }); M.paint = own; }
/** A zebu: the white humped cattle of the Cauca valley. */
function zebu(M) { cow(M, { coat: '#ece7dc', patches: false, jersey: true, face: '#d5cdbd' }); M.paint('#d9d3c6').blob([0, 1.4, 0.45], [0.16, 0.21, 0.26], -0.2, 4, 8); }

/** Breeds and coats: the builder, and how it lives (graze: head-down share; walkSpeed m/s; legs: walking swings them). */
export const ANIMALS = {
  holstein: { build: (M) => cow(M), walk: 0.45 },
  jersey: { build: (M) => cow(M, { coat: '#b98552', patches: false, jersey: true }), walk: 0.45 },
  // [big sur treatment, 24 Dec 2026] beef cattle, all one colour: black, and red with a white face
  angus: { build: (M) => cow(M, { coat: '#2b2522', patches: false, jersey: true, face: '#241f1c' }), walk: 0.45 },
  hereford: { build: (M) => cow(M, { coat: '#7c3b22', patches: false, jersey: true, face: '#efe6d6' }), walk: 0.45 },
  horseBay: { build: (M) => horse(M, { coat: '#6a3a20', mane: '#1b1310', socks: '#1b1310' }), walk: 0.7 },
  horseChestnut: { build: (M) => horse(M, { coat: '#9a5228', mane: '#7a3e1c', socks: '#e8e0d0' }), walk: 0.7 },
  horseGrey: { build: (M) => horse(M, { coat: '#bdb8ae', mane: '#8c877e' }), walk: 0.7 },
  horseBlanket: { build: (M) => horse(M, { coat: '#4a2c1c', mane: '#16100c', blanket: '#24415f' }), walk: 0.7 },
  horseBlanketGreen: { build: (M) => horse(M, { coat: '#7a4424', mane: '#2a1810', blanket: '#2f4a33' }), walk: 0.7 },
  sheep: { build: (M) => sheep(M), walk: 0.4 },
  sheepSuffolk: { build: (M) => sheep(M, { face: '#1f1b18' }), walk: 0.4 },
  // [hardknott treatment, 25 Dec 2026] the Lake District's Herdwick: grey fleece, white face; its lambs are nearly black
  herdwick: { build: (M) => sheep(M, { wool: '#8b8a86', face: '#ece8e0' }), walk: 0.4 }, herdlamb: { build: (M) => sheep(M, { wool: '#3d3733', face: '#6a625b' }), walk: 0.5 },
  // [snaefell treatment, 26 Dec 2026] the Isle of Man's Loaghtan: moorit brown, a darker face, four horns
  loaghtan: { build: (M) => { sheep(M, { wool: '#8f6644', face: '#5f412c' }); M.paint('#d2c29c', P.HEAD, 0.78, 0.42, 0.75); for (const s of [1, -1]) for (const [q, r] of [[[[.045, .93, .62], [.10, 1.17, .60], [.17, 1.34, .47]], .026], [[[.09, .91, .62], [.26, .93, .59], [.31, .77, .66], [.24, .66, .76]], .024]]) for (let i = 0; i + 1 < q.length; i++) M.rod([s * q[i][0], q[i][1], q[i][2]], [s * q[i + 1][0], q[i + 1][1], q[i + 1][2]], r * (1 - .22 * i), 4); }, walk: 0.4 },
  goatWhite: { build: (M) => goat(M), walk: 0.4 },
  goatBrown: { build: (M) => goat(M, { coat: '#6b4a30', horn: '#5a5048' }), walk: 0.4 },
  chickenWhite: { build: (M) => chicken(M), walk: 0.25, peck: true },
  chickenRed: { build: (M) => chicken(M, { plumage: '#8a3e1e' }), walk: 0.25, peck: true },
  cat: { build: (M) => cat(M), walk: 0 },
  muleDeer: { build: (M) => muleDeer(M), walk: 0.5 },
  muleDeerBuck: { build: (M) => muleDeer(M, { buck: true }), walk: 0.5 },
  jackrabbit: { build: (M) => jackrabbit(M), walk: 0.35, peck: true },
  coyote: { build: (M) => coyote(M), walk: 0.6 },
  mountainDog: { build: (M) => coyote(M, { fur: '#ece7da', pale: '#fbf9f3' }), walk: .5 },   // [tourmalet treatment, 26 Dec 2026] the great white dog of the Pyrenees' flocks (herdSpots scale 1.5 and up)
  collie: { build: (M) => coyote(M, { fur: '#1c1a1a', pale: '#eeeae2' }), walk: 1.1 },   // ([11 Dec] Long Valley's sheepdog)
  lizard: { build: (M) => lizard(M), walk: 0 },
  // ([route polish 5] the regions': toolbox/life/regional-herds.js)
  llama: { build: (M) => llama(M, { saddle: '#8a6a4c' }), walk: 0.5 }, llamaBrown: { build: (M) => llama(M, { coat: '#7d5638', face: '#e2d6c0' }), walk: 0.5 }, alpaca: { build: (M) => llama(M, { coat: '#f0e8d6', wool: 1.22, neck: .8 }), walk: 0.4 }, vicuna: { build: (M) => llama(M, { coat: '#c98f58', face: '#d9a874', slim: .85, wool: .85 }), walk: 0.7 },
  dromedary: { build: (M) => dromedary(M), walk: 0.6 }, dromedarySaddle: { build: (M) => dromedary(M, { coat: '#b98a58', cloth: '#a5382c' }), walk: 0.6 }, donkey: { build: (M) => donkey(M), walk: 0.5 }, towMule: { build: (M) => towMule(M), walk: 0.5 }, towMuleGrey: { build: (M) => towMule(M, { coat: '#857a6e', rug: '#2f5f8a' }), walk: 0.5 }, donkeyBrown: { build: (M) => donkey(M, { coat: '#5c4636' }), walk: 0.5 },
  kangaroo: { build: (M) => kangaroo(M), walk: 0 }, kangarooRed: { build: (M) => kangaroo(M, { coat: '#b0704a', pale: '#e6d2b8' }), walk: 0 }, emu: { build: (M) => ratite(M, { body: '#5f5042', wing: '#4f4236', neck: '#3f4a55', leg: '#5a5048', s: .8 }), walk: 0.7 }, ostrich: { build: (M) => ratite(M), walk: 0.7 },
  reindeer: { build: (M) => deer(M, { coat: '#7a6858', neck: '#d9d0c0', rump: '#efe8da', antler: '#b8a486', thick: 1.2 }), walk: 0.5 }, redDeer: { build: (M) => deer(M, { coat: '#8f5c38', antler: '#c9b690' }), walk: 0.5 }, redDeerHind: { build: (M) => deer(M, { coat: '#9a6a46' }), walk: 0.5 }, sika: { build: (M) => deer(M, { coat: '#a8693c', spots: true, s: .82 }), walk: 0.5 },
  chamois: { build: (M) => deer(M, { coat: '#6b4c34', horns: '#1f1a16', mask: '#e6d6ba', s: .78, thick: 1.1 }), walk: 0.5 }, springbok: { build: (M) => deer(M, { coat: '#b9794a', horns: '#2a2420', belly: '#f2eadc', mask: '#f2eadc', s: .78 }), walk: 0.6 },
  ponyBay: { build: (M) => horse(M, { coat: '#6a3a20', mane: '#1b1310', socks: '#1b1310', lean: .62 }), walk: .7 }, ponyChestnut: { build: (M) => horse(M, { coat: '#9a5228', mane: '#d9b98a', socks: '#e8e0d0', lean: .62 }), walk: .7 }, ponyGrey: { build: (M) => horse(M, { coat: '#bdb8ae', mane: '#8c877e', lean: .62 }), walk: .7 },
  penguin: { build: (M) => penguin(M), walk: 0.2 }, zebra: { build: (M) => zebra(M), walk: 0.6 }, zebu: { build: (M) => zebu(M), walk: 0.4 },
  brownSwiss: { build: (M) => cow(M, { coat: '#8f7660', patches: false, jersey: true, face: '#5f4c3c' }), walk: 0.4 }, charolais: { build: (M) => cow(M, { coat: '#efe6d2', patches: false, jersey: true, face: '#e8dcc2' }), walk: 0.4 }, angus: { build: (M) => cow(M, { coat: '#2a2624', patches: false }), walk: 0.4 },
  goose: { build: (M) => goose(M), walk: 0.18, swim: true },
  gooseGrey: { build: (M) => goose(M, { plumage: '#8f8a80', bill: '#d27a2a' }), walk: 0.18, swim: true },
  gooseShore: { build: (M) => goose(M, { swim: false }), walk: 0.3, peck: true },
  duckPekin: { build: (M) => duck(M), walk: 0.15, swim: true },
  duckMallard: { build: (M) => duck(M, { body: '#8a7a64', head: '#1f5a3a', bill: '#d8c040' }), walk: 0.15, swim: true },
  ...highlandAnimals(P), ...musterAnimals(P), ...alpineAnimals(P), ...groveAnimals(P), ...eastAnimals(P), ...northAnimals(P), ...islandicHorses(P), ...mustangs(P), ...moreAnimals(P, { cow, deer, horse }), ...riderAnimals(P, { horse, dromedary, donkey }), ...capeAnimals(P, { deer }),   // (the new regions')
};

const CACHE = new Map();
/** A breed's geometry (shared; disposeAnimalGeometries()). */
export function animalGeometry(kind) {
  if (!CACHE.has(kind)) { const M = new AnimalBuilder(); (ANIMALS[kind] || ANIMALS.holstein).build(M); const g = M.geometry(); g.userData.kind = kind; CACHE.set(kind, g); }
  return CACHE.get(kind);
}
/** The blobs and rods a breed is built of, in order (js/engine/beasts.js makes one smooth body of them): [{ c, r, pitch } | { a, b, r }, + color, part, wheel]. */
export function animalParts(kind) {
  const M = new AnimalBuilder(), out = [], own = () => ({ color: M.st.color, part: M.st.part, wheel: M.st.wheel });
  M.blob = (c, r, pitch = 0) => { out.push({ c, r, pitch, ...own() }); return M; }; M.rod = (a, b, r) => { out.push({ a, b, r, ...own() }); return M; }; M.shadow = () => M;
  (ANIMALS[kind] || ANIMALS.holstein).build(M); return out;
}
export function disposeAnimalGeometries() { for (const g of CACHE.values()) g.dispose(); CACHE.clear(); }
export function animalStats() { return Object.fromEntries(Object.keys(ANIMALS).map((k) => [k, animalGeometry(k).index.count / 3])); }

// the vertex animation, shared by the colour and the shadow-depth materials
const VERT_HEAD = `
  attribute vec4 aAnim; uniform float uGallop; uniform float uTime; uniform float uWalk; uniform float uPeck; uniform float uSwim;
  varying vec3 vAnimP; varying float vAnimPart;
  vec3 aRotX(vec3 p, float py, float pz, float a) { float c = cos(a), s = sin(a), y = p.y - py, z = p.z - pz; return vec3(p.x, py + y * c - z * s, pz + y * s + z * c); }
  vec3 aRotY(vec3 p, float pz, float a) { float c = cos(a), s = sin(a), z = p.z - pz; return vec3(p.x * c + z * s, p.y, pz - p.x * s + z * c); }
  vec3 animate(vec3 p, inout vec3 n) {
    #ifdef USE_INSTANCING_COLOR
      vec3 inst = instanceColor;
    #else
      vec3 inst = vec3(0.);
    #endif
    float ph = inst.r, walking = step(.5, inst.g), R = max(inst.b * 20., .5);
    float t = uTime + ph * 97.;
    float part = mod(aAnim.x, 10.);
    if (part > .5 && part < 1.5) {
      // head: grazing — down most of the time (a slow rhythm), a small chew; pecking birds bob quickly; up when walking
      float down = clamp(sin(t * .21) * 1.8 + .9, 0., 1.);
      if (uPeck > .5) down = step(.55, fract(t * .7)) * (.6 + .4 * sin(t * 9.));
      down = mix(down, .15, walking * (1. - uPeck)); down = mix(down, .30 + .09 * sin(t * abs(uWalk) * 8.976 + .6), uGallop);
      float a = aAnim.w * (down + sin(t * 2.3) * .03 * down);
      p = aRotX(p, aAnim.y, aAnim.z, a); n = aRotX(n, 0., 0., a);
    } else if (part > 1.5 && part < 2.5) {
      // tail: a swish now and then
      if (uGallop > .01) { float up = uGallop * (1.05 + .18 * sin(t * abs(uWalk) * 8.976)); p = aRotX(p, aAnim.y, aAnim.z, up); n = aRotX(n, 0., 0., up); }
      float a = sin(t * 2.6) * aAnim.w * smoothstep(.2, .8, sin(t * .37 + ph * 5.));
      p = aRotY(p, aAnim.z, a); n = aRotY(n, 0., a);
    } else if (part > 2.5 && part < 6.5) {
      // legs: diagonal pairs (FL with BR, FR with BL) when walking
      float side = (part < 3.5 || part > 5.5) ? 0. : 3.1416;
      float a = sin(t * (uWalk / .35) * 3.1416 + side) * aAnim.w * walking;
      if (uGallop > .01) {      // [hellsgate treatment] a gallop: the fore legs reach together, then the hind legs, each knee folded on its way forward
        float f = t * abs(uWalk) * 8.976 + (part < 4.5 ? 0. : 2.5) + ((part > 3.5 && part < 4.5) || part > 5.5 ? .55 : 0.), g = sin(f) * (part < 4.5 ? .74 : .68) + (part < 4.5 ? -.10 : .10), fold = max(0., -cos(f)) * (part < 4.5 ? 1.35 : 1.0) * smoothstep(.06, -.06, p.y - aAnim.y * .52) * uGallop; p = aRotX(p, aAnim.y * .52, aAnim.z, fold); n = aRotX(n, 0., 0., fold); a = mix(a, g, uGallop);
      }
      p = aRotX(p, aAnim.y, aAnim.z, a); n = aRotX(n, 0., 0., a);
    }
    if (uSwim > .5) p.y += sin(t * 1.3) * .012;
    // walking: round a circle of radius R about the spot, facing along it
    if (walking > .5 && uWalk > 0.) {
      float th = t * uWalk / R + ph * 6.2832, c = cos(-th), s = sin(-th);
      p = vec3(p.x * c + p.z * s, p.y, -p.x * s + p.z * c) + vec3(R * cos(th), 0., R * sin(th));
      n = vec3(n.x * c + n.z * s, n.y, -n.x * s + n.z * c);
    }
    return p;
  }`;

function inject(shader, uniforms, depth) {
  Object.assign(shader.uniforms, uniforms);
  shader.vertexShader = shader.vertexShader
    .replace(anchor('#include <common>'), '#include <common>' + VERT_HEAD)
    .replace(anchor('#include <beginnormal_vertex>'), `vec3 objectNormal = normal; vec3 animN = normal; vec3 animP = animate(position, animN); objectNormal = animN;`)
    .replace(anchor('#include <begin_vertex>'), `vec3 transformed = animP; vAnimP = position; vAnimPart = aAnim.x;`);
  if (depth) {
    // (the depth material has no normals: run animate() for the position)
    shader.vertexShader = shader.vertexShader.replace('vec3 transformed = animP;', 'vec3 dn = vec3(0., 1., 0.); vec3 transformed = animate(position, dn);');
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying float vAnimPart;')
      .replace(anchor('#include <clipping_planes_fragment>'), '#include <clipping_planes_fragment>\nif (vAnimPart > 7.5 && vAnimPart < 8.5) discard;');
  }
}

/**
 * The animals' material for one breed: { uTime } shared clock; the breed sets walking speed, pecking and swimming.
 * Holstein patches and the contact shadow in the fragment shader. Also gives .customDepthMaterial (the shadows walk too).
 */
export function animalMaterial(kind, uTime) {
  const info = ANIMALS[kind] || ANIMALS.holstein;
  const uniforms = { uTime, uWalk: { value: info.walk || 0 }, uPeck: { value: info.peck ? 1 : 0 }, uSwim: { value: info.swim ? 1 : 0 }, uGallop: { value: 0 } };
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.88, metalness: 0 });
  m.onBeforeCompile = (shader) => {
    inject(shader, uniforms, false);
    // the instance colour is data, not a tint
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <color_vertex>'), `vColor = vec4(1.0);
      #ifdef USE_COLOR
        vColor.rgb *= color;
      #endif`);
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>
        varying vec3 vAnimP; varying float vAnimPart;
        ${HASH_GLSL}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        float ap = mod(vAnimPart, 10.);
        vec3 furN = vec3(0.); float furRim = 0.;
        if (vAnimPart > 59.5) {   // [hellsgate treatment] a plains zebra's: read from the place on the body, so that no seam between two parts breaks a stripe
          vec3 z = vAnimP; float hn = smoothstep(-.18, -.62, z.z), nk = smoothstep(.48, .72, z.z + (z.y - 1.15) * .55) * smoothstep(1.02, 1.2, z.y), lg = smoothstep(.92, .74, z.y), warp = (vn3(z * vec3(7., 5., 5.)) - .5) * 1.7;
          float s = mix(z.z * 43. - (z.y - 1.) * 34. * hn, dot(z - vec3(0., 1.2, .6), vec3(0., .74, .67)) * 52. + 26., nk); s = mix(s, z.y * 66. + 4., lg) + warp; float w = fwidth(s), bias = mix(.12, -.30, lg) - .5 * smoothstep(1.02, .84, z.y) * (1. - lg);
          float q = clamp(log2(max(w, .01) / .9), 0., 2.99), L = exp2(floor(q)), e = min(w / L, 2.) * .6 + .10, dk = mix(smoothstep(-e, e, sin(s / L) + bias), smoothstep(-e, e, sin(s / L * .5) + bias), smoothstep(.55, 1., fract(q)) * step(q, 2.98));      // (far off, where its stripes would melt into a pale horse, they are drawn broader)
          diffuseColor.rgb = mix(diffuseColor.rgb * (.90 + .16 * vn3(z * 9.)), vec3(.030, .025, .022), mix(dk, .86, smoothstep(6., 12., w)));
        } else if (vAnimPart > 49.5) {   // [buttevalley treatment] a short summer coat: smooth over the muscles, a little darker and lighter from place to place, dust low on the legs
          float c1 = vn3(vAnimP * 3.1 + 5.), c2 = vn3(vAnimP * vec3(11., 7., 6.)); diffuseColor.rgb *= (.84 + .30 * c1) * (.93 + .14 * c2); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.30, .16, .10), .35 * smoothstep(.55, .05, vAnimP.y)); furN = (vec3(c2, vn3(vAnimP * vec3(9., 8., 6.) + 3.), c1) - .5) * .10;
        } else if (vAnimPart > 39.5) {   // fur (animals-north.js): strands that lie back along the body, in clumps, darker on the back's hollows
          float fz = length(vViewPosition), f1 = vn3(vAnimP * vec3(74., 30., 26.) + vn3(vAnimP * 9.) * 2.5), f2 = vn3(vAnimP * vec3(17., 10., 8.)), f3 = vn3(vAnimP * 3.3 + 7.), near_ = smoothstep(26., 5., fz);
          diffuseColor.rgb *= mix(1., .50 + 1.0 * f1, .85 * near_) * mix(1., .74 + .52 * f2, smoothstep(70., 25., fz)) * (.80 + .40 * f3); furN = (vec3(f1, f2, vn3(vAnimP * vec3(60., 34., 30.) + 31.)) - .5) * (.55 * near_ + .20); furRim = 1.;
        } else if (vAnimPart > 29.5) {   // a giraffe's: brown patches with pale seams
          vec3 gp = vAnimP * vec3(4.6, 4.6, 4.6) + vn3(vAnimP * 4.) * .5, gi = floor(gp), gf = fract(gp); float g1 = 9., g2 = 9.; for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) for (int c = -1; c < 2; c++) { vec3 o = vec3(a, b, c), q = o + .5 + .42 * sin(6.283 * vec3(vn3((gi + o) * 1.7 + .3), vn3((gi + o) * 2.3 + 5.1), vn3((gi + o) * 1.9 + 9.7))) - gf; float d = dot(q, q); if (d < g1) { g2 = g1; g1 = d; } else if (d < g2) g2 = d; }
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.235, .095, .030), smoothstep(.10, .17, sqrt(g2) - sqrt(g1)));
        } else if (vAnimPart > 19.5) {   // ([route polish 5] a zebra's: rings round the barrel and the legs, slanting back over the haunch)
          float zs = ap < .5 ? vAnimP.z * 46. + (vAnimP.y - 1.2) * 14. * smoothstep(0., -.7, vAnimP.z) : vAnimP.y * 62.; zs += vn3(vAnimP * 5.) * 3.;
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.03, .027, .025), smoothstep(-.1, .35, sin(zs)));
        } else if (vAnimPart > 9.5) {   // a Holstein's coat: black patches, the legs' lower half and the belly mostly white
          float nz = vn3(vAnimP * 2.6) * .7 + vn3(vAnimP * 6.) * .3;
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.07, .065, .065), smoothstep(.5, .54, nz));
        }
        if (ap > 7.5 && ap < 8.5) { diffuseColor.rgb = vec3(.2, .22, .14); }`)
      .replace(anchor('#include <emissivemap_fragment>'), `#include <emissivemap_fragment>
        if (ap > 7.5 && ap < 8.5) { totalEmissiveRadiance = vec3(0.); }
        if (furRim > .5) { normal = normalize(normal + furN); diffuseColor.rgb *= 1. + 1.1 * pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 3.); }`);
  };
  m.customProgramCacheKey = () => 'bf-animals-5';
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  d.onBeforeCompile = (shader) => inject(shader, uniforms, true);
  d.customProgramCacheKey = () => 'bf-animals-depth-2';
  m.userData.depth = d; m.userData.uniforms = uniforms;
  return m;
}

/**
 * Animals for a tile: add() each (kind, x, y, z, yaw, { walk, radius }), then meshes(materials) gives one
 * InstancedMesh per kind (materials: a Map kind → material, filled on demand with animalMaterial(kind, uTime)).
 */
export class Herds {
  constructor() { this.list = []; }
  // [review 27 Nov] the default phase from the animal's place (was Math.random: TOOLBOX rule 3, a scene builds the same every time)
  add(kind, x, y, z, yaw, { walk = false, radius = 4, phase = vhash(x * .37, z * .37) } = {}) { this.list.push({ kind, x, y, z, yaw, walk, radius, phase }); return this; }
  get count() { return this.list.length; }
  meshes(materials, uTime, name = 'Animals') {
    const by = new Map();
    for (const a of this.list) { if (!by.has(a.kind)) by.set(a.kind, []); by.get(a.kind).push(a); }
    const out = [], m4 = new THREE.Matrix4(), col = new THREE.Color();
    for (const [kind, list] of by) {
      if (!materials.has(kind)) materials.set(kind, animalMaterial(kind, uTime));
      const mat = materials.get(kind);
      const im = new THREE.InstancedMesh(animalGeometry(kind), mat, list.length);
      im.customDepthMaterial = mat.userData.depth;
      list.forEach((a, i) => { im.setMatrixAt(i, m4.makeRotationY(a.yaw).setPosition(a.x, a.y, a.z)); im.setColorAt(i, col.setRGB(a.phase, a.walk ? 1 : 0, Math.min(1, a.radius / 20))); });
      im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere();
      // (walkers leave the spot by their circle's radius)
      im.boundingSphere.radius += 12;
      im.userData.shared = true; im.castShadow = true; im.receiveShadow = true; im.name = `${name} ${kind}`;
      out.push(im);
    }
    return out;
  }
}
