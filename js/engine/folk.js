// The spectators' bodies: fourteen people, modelled heads on real clothes (tools/people-look/folk_build.py, folk_head.py → models/look/folk.bin, folk.webp), three levels each, in the rest and with the joints fans.js poses. [new riders, 2 Jan 2027]
//   folk.ready → Promise · folk.dress(kind, level, cloth, own) → { position, normal, aB, aF, index } or null until it is there · folk.map { value: the sheet of their clothes' folds }
import * as THREE from '../../vendor/three.js';
import { unpack, sheet } from '../world/rider-look.js';

/** fans.js's kinds, in order: a cap and sunglasses, a skirt, a sun hat, a man, a woman, stout, a bob and a hooded top, an old man, an afro, a grandmother, a lad, a big woman; then a boy and a girl. */
export const WHO = ['cap', 'skirt', 'hat', 'man', 'woman', 'stout', 'hood', 'old', 'afro', 'gran', 'lad', 'big', 'boy', 'girl'], BOY = 12, GIRL = 13;
/** How full each is by nature (−1 slight … 1.5 very): everyone has his own besides. */
export const FULL = [.1, -.2, -.35, .05, -.1, 1.05, -.1, .25, .1, .6, -.55, 1.15, .25, .2];
const LONG = new Set(['hood', 'old', 'stout', 'gran', 'lad']), SHORTS = new Set(['hat', 'hood', 'boy']);
let D = null; const plain = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); plain.needsUpdate = true;
/** region → fans.js's wear: 0 skin, 1 top, 2 legs, 3 hair, 4 shoes, 5 dark, 7 hat; −1: not worn. cloth: false summer, 'mild', true for snow. */
function wears(who, cloth) {
  const snow = cloth === true, warm = !!cloth, sleeve = warm || LONG.has(who) ? 1 : 0, vest = who === 'old' ? 2 : 1, hat = snow || who === 'cap' || who === 'hat';
  return [vest, 1, sleeve, snow ? 5 : 0, 2, warm || !(SHORTS.has(who) || who === 'skirt') ? 2 : 0, 4, 0, snow && who === 'afro' ? -1 : 3, 5, 2, snow ? -1 : 7, snow ? -1 : 5, snow ? 7 : -1, hat ? -1 : 3];
}
export const folk = { map: { value: plain }, ready: null,
  load() { return (folk.ready ||= Promise.all([unpack('folk.bin'), sheet('folk.webp')]).then(([d, t]) => { D = d; t.generateMipmaps = true; folk.map.value = t; return true; }).catch((e) => { folk.ready = null; console.warn?.(`spectators: ${e.message}`); return false; })); },
  get loaded() { return !!D; },
  /** (the tests hand it the file themselves) */
  use(d) { D = d; },
  /** woman, hat: dressed as people here; only: these regions and no others (a costume's wearer shows his face, hands and shoes) */
  dress(kind, level, cloth, { woman = false, hat = false, skirt = false, only = null } = {}) {
    if (!D) return null; const who = WHO[kind] || (skirt ? 'skirt' : woman ? 'woman' : 'man'), [a0, n, i0, ni] = D.at[`${who}${level}`], A = D.arrays, W = wears(who, cloth), pos = new Float32Array(n * 3), B = new Float32Array(n * 3), F = new Float32Array(n * 3), N = A.nrm.slice(a0 * 4, (a0 + n) * 4), I = [];
    for (let i = 0; i < n; i++) { const o = (a0 + i), r = A.part[o * 4]; for (let k = 0; k < 3; k++) pos[i * 3 + k] = A.pos[o * 3 + k] / 8000; B[i * 3] = W[r]; B[i * 3 + 1] = A.part[o * 4 + 1] - 8; B[i * 3 + 2] = A.part[o * 4 + 2] / 255; const bare = A.uv[o * 2] === 65535; F[i * 3] = bare ? -1 : A.uv[o * 2] / 65535; F[i * 3 + 1] = A.uv[o * 2 + 1] / 65535; F[i * 3 + 2] = A.part[o * 4 + 3] / 255; }
    for (let i = i0; i < i0 + ni; i += 3) { const r = A.part[(a0 + A.idx[i]) * 4]; if (only ? !only.includes(r) : W[r] < 0 || (hat && r > 10)) continue; I.push(A.idx[i], A.idx[i + 1], A.idx[i + 2]); }
    return { pos, N, B, F, I };
  } };
if (typeof document !== 'undefined') folk.load();
