// A rider's body: eight people (four men, four women), their build, beard, hair, and what they wear on their heads. [new riders, 2 Jan 2027] The bike and the shoes stay those of models/rider.json;
// the rest is models/look/ (tools/people-look: rider_build.py, gear.py), one mesh put together here from the parts asked for and skinned by the same bones, with a neck of two joints more.
//   const K = await makeLook({ mesh, geometry, shadow, material, light })      await K.set(body, kit) · K.neck(…) · K.joints(fn) · K.dispose()
import * as THREE from '../../vendor/three.js';

const at = (f) => new URL(`../../models/look/${f}`, import.meta.url), TYPES = { int16: Int16Array, int8: Int8Array, uint16: Uint16Array, uint8: Uint8Array, uint32: Uint32Array, float32: Float32Array };
export const FACES = ['m1', 'm2', 'm3', 'm4', 'f1', 'f2', 'f3', 'f4'];
/** A .bin of tools/people-look/lib.py pack(): { ...header, arrays: { name: typed array } } */
export function parse(b) { const n = new DataView(b).getUint32(4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))), A = {}; for (const [k, [t, shape, o]] of Object.entries(h.arrays)) A[k] = new TYPES[t](b, 8 + n + o, shape.reduce((x, y) => x * y, 1)); return { ...h, bytes: b.byteLength, arrays: A }; }
export async function unpack(file) { const q = await fetch(at(file)); if (!q.ok) throw new Error(`${file}: ${q.status}`); return parse(await q.arrayBuffer()); }
/** On a phone a sheet is halved as it comes in: a quarter of the memory. */
let most = 1e9; export const phoneSheets = () => { most = 2048; };
const halved = (t) => { const m = t.image; if (!(m?.width > most)) return t; const c = document.createElement('canvas'); c.width = m.width / 2; c.height = m.height / 2; c.getContext('2d').drawImage(m, 0, 0, c.width, c.height); t.image = c; return t; };
export function sheet(file, srgb) { return new Promise((ok, no) => new THREE.TextureLoader().load(at(file).href, (t) => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.flipY = false; t.anisotropy = 8; ok(halved(t)); }, undefined, () => no(new Error(`${file} failed to load`)))); }
/** How far each posture turns him from the saddle's (radians, + down). up: sat up for a win. */
export const POSE = { neck: { standing: -.26, sprint: .17, tuck: .38, up: -1.15 }, head: { standing: -.04, sprint: .04, tuck: .10, up: -.34 }, chest: { tuck: -.24, sprint: 0 }, pelvis: { tuck: -.08 } };
/** Where his fists close on the drops' bend (the left; x mirrored). */
export const DROP = [.245, .865, .689];
// a corner's part (tools/people-look: PART, gear.py P). The bike's own are below 32 (rider.js PART_IDS)
const ARMS = 40, LEGS = 41, HEAD = 42, CROWN = 43, STRAP = 47, TOP = 52, CLOTH = 4, OLD_BODY = new Set([4, 5, 6, 7, 8, 9, 10]);
/** The hair a style is made of: shells on his head (gear-*.bin), and what hangs (rider-hair.js). */
export const HAIR = { short: ['hair-short'], curls: ['hair-curls'], afro: ['hair-afro'], bob: ['hair-bob'], bun: ['hair-bun'], shoulder: ['hair-long'], ponytail: [null, 'ponytail'], braid: [null, 'braid'], plaits: [null, 'plaits'] };
export const BEARDS = { stubble: [.34, 0], short: [.86, .0022], full: [.97, .0075] };
/** How far down the calf a sock begins (1 the knee, 2 the ankle). */
export const SOCKS = { low: 1.80, mid: 1.60, high: 1.38 };

const once = {}, load = (k, f) => (once[k] ||= f().catch((e) => { delete once[k]; throw e; }));
const body = (face, light) => load(`${face}${light}`, () => unpack(`rider-${face}${light ? '-lod' : ''}.bin`)), gear = (sex) => load(`gear-${sex}`, () => unpack(`gear-${sex}.bin`));
const sheets = (face, light) => load(light ? 'atlas' : `s-${face}`, () => (light ? Promise.all([sheet('riders-color.webp', true), null, sheet('riders-mask.webp')]) : Promise.all([sheet(`rider-${face}-color.webp`, true), sheet(`rider-${face}-normal.webp`), sheet(`rider-${face}-mask.webp`)])).then(([map, normal, mask]) => ({ map, normal, mask })));
/** Off the GPU with the world that drew them (rider.js disposeRiderAssets); the next world sends them up again. */
export function disposeLooks() { for (const g of made.values()) g.dispose(); for (const k of Object.keys(once)) if (k === 'atlas' || k.startsWith('s-')) once[k].then((s) => { s.map.dispose(); s.normal?.dispose(); s.mask.dispose(); }, () => {}); }

const made = new Map();      // one geometry for each way of looking, shared by all who have it
/** s: { face, build −1…1, beard, hair, head: 'road' | 'aero' | 'trail' | 'cap' | 'hat' | 'bare' | 'track', glasses: a shape or null, arms, legs: long sleeves, trousers } */
export function dress(s, B, G, light) {
  const key = JSON.stringify([s, light]), had = made.get(key); if (had) { made.delete(key); made.set(key, had); return had; }
  const a = B.arrays, n0 = a.part.length, bare = s.head === 'bare', hat = !bare, pieces = [], tail = light ? '-lod' : '', own = ['road', 'aero', 'trail'].includes(s.head);
  if (own) pieces.push(`helmet-${s.head}`); else if (s.head === 'cap') pieces.push('cap'); else if (s.head === 'hat') pieces.push('woolly'); if (s.glasses) pieces.push(`glasses-${s.glasses}`); const h = HAIR[s.hair]?.[0]; if (h && s.head !== 'track') pieces.push(h);
  const P = pieces.map((k) => G.pieces[k + tail] || G.pieces[k]).filter(Boolean), nv = n0 + P.reduce((x, p) => x + p[1], 0), pos = new Float32Array(nv * 3), nrm = new Int8Array(nv * 4), uv = new Uint16Array(nv * 2), si = new Uint8Array(nv * 4), sw = new Uint8Array(nv * 4), sh = new Uint8Array(nv * 2), part = new Uint8Array(nv), cloth = new Int16Array(nv * 3), idx = [];
  nrm.set(a.nrm); uv.set(a.uv); si.set(a.si); sw.set(a.sw); sh.set(a.shade); part.set(a.part); cloth.set(a.cloth); const bd = BEARDS[s.beard]?.[1] || 0, full = s.beard === 'full';
  for (let i = 0; i < n0; i++) {
    const q = part[i]; let x = a.pos[i * 3] / 8000, y = a.pos[i * 3 + 1] / 8000, z = a.pos[i * 3 + 2] / 8000; const nx = a.nrm[i * 4] / 127, ny = a.nrm[i * 4 + 1] / 127, nz = a.nrm[i * 4 + 2] / 127, k = s.build * 1.35 / 8000; x += a.girth[i * 3] * k; y += a.girth[i * 3 + 1] * k; z += a.girth[i * 3 + 2] * k;
    let o = 0; if (bd && q === HEAD) { const w = a.beard[i] / 255; const t = w * w * (3 - 2 * w); o = bd * t; if (full) y -= .004 * t; }
    if (s.arms && q === ARMS) o = .0075 + .0022 * Math.sin(y * 74 + x * 31) * Math.sin(z * 41); else if (s.arms && q === CLOTH && y > 1.02) o = .0035;
    if (s.legs && (q === LEGS || (q === CLOTH && y < .98))) { const foot = y < .30 ? 1 - Math.max(0, (.30 - y) / .10) : 1; o = q === LEGS ? .003 + .016 * Math.max(0, foot) + .0035 * Math.sin(y * 58 + z * 23) * Math.sin(x * 60) : .010 + .002 * Math.sin(y * 40 + z * 30); }
    pos[i * 3] = x + nx * o; pos[i * 3 + 1] = y + ny * o; pos[i * 3 + 2] = z + nz * o;
  }
  const I = a.idx; for (let i = 0; i < I.length; i += 3) { const q = part[I[i]]; if ((q === CROWN && hat) || (q === STRAP && !own)) continue; idx.push(I[i], I[i + 1], I[i + 2]); }
  // what is worn on the head, turned with it into the saddle's pose
  const F = B.frame, C = B.skull, head = B.bones.indexOf('head'), g = G.arrays; let v = n0; const cell = B.cell || [0, 0, 1, 1];
  P.forEach((p, j) => {
    const [a0, an, i0, ic] = p, gl = pieces[j].startsWith('glasses'), dy = gl ? B.eye[1] - G.eye[1] : 0, dz = gl ? Math.max(B.nose, B.eye[2] + .022) - Math.max(G.nose, G.eye[2] + .022) : 0;
    for (let i = a0; i < a0 + an; i++, v++) {
      let x = g.pos[i * 3] / 64000, y = g.pos[i * 3 + 1] / 64000 + dy, z = g.pos[i * 3 + 2] / 64000 + dz; if (hat && g.part[i] === 44) { const t = Math.max(0, Math.min(1, (y + .065) / .060)), q = Math.hypot(x / (G.size[0] + .004), z / ((z > 0 ? G.size[2] : G.size[3]) + .004)); if (q > 1) { const k = 1 + (1 / q - 1) * t; x *= k; z *= k; } }      // (thick hair is pressed in where the helmet sits on it)
      const l = g.nrm[i * 4], m = g.nrm[i * 4 + 1], n = g.nrm[i * 4 + 2]; for (let r = 0; r < 3; r++) { pos[v * 3 + r] = F[r * 3] * x + F[r * 3 + 1] * y + F[r * 3 + 2] * z + C[r]; nrm[v * 4 + r] = F[r * 3] * l + F[r * 3 + 1] * m + F[r * 3 + 2] * n; }
      uv[v * 2] = (cell[0] + g.uv[i * 2] / 65535 * cell[2]) * 65535; uv[v * 2 + 1] = (cell[1] + g.uv[i * 2 + 1] / 65535 * cell[3]) * 65535; si[v * 4] = head; sw[v * 4] = 255; sh[v * 2] = Math.min(255, g.shade[i * 2] * 1.75); sh[v * 2 + 1] = g.shade[i * 2 + 1]; part[v] = g.part[i];
    }
    const b = v - an; for (let i = i0; i < i0 + ic; i += 3) { if (hat && g.part[a0 + g.idx[i]] === TOP) continue; idx.push(b + g.idx[i], b + g.idx[i + 1], b + g.idx[i + 2]); }
  });
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(pos, 3)); o.setAttribute('normal', new THREE.BufferAttribute(nrm, 4, true)); o.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true)); o.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); o.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true)); o.setAttribute('aShade', new THREE.BufferAttribute(sh, 2, true)); o.setAttribute('aPart', new THREE.BufferAttribute(part, 1)); o.setAttribute('aCloth', new THREE.BufferAttribute(cloth, 3)); o.setIndex(new THREE.BufferAttribute(nv < 65536 ? Uint16Array.from(idx) : Uint32Array.from(idx), 1));
  made.set(key, o); if (made.size > 90) { const [k, old] = made.entries().next().value; if (!old.userData.worn) { made.delete(k); old.dispose(); } } return o;
}
/** What holds the bike to the road where no sun falls: a tight dark line under the tyres in a wide soft one, a little above the road (the old oval's depth offset turned it under the road in the engine, whose depth runs the other way). */
let shade = null;
function ground(shadow) {
  if (!shade) { const c = document.createElement('canvas'); c.width = 128; c.height = 256; const x = c.getContext('2d'), spot = (X, Y, rx, ry, a) => { x.save(); x.translate(X, Y); x.scale(rx, ry); const g = x.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, `rgba(0,0,0,${a})`); g.addColorStop(.5, `rgba(0,0,0,${a * .55})`); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(-1, -1, 2, 2); x.restore(); };
    spot(64, 128, 62, 126, .88); spot(64, 128, 34, 116, .70); spot(64, 66, 12, 46, .95); spot(64, 186, 12, 46, .95); shade = c; }
  shadow.material.map?.dispose(); shadow.geometry.dispose(); shadow.geometry = new THREE.PlaneGeometry(1.0, 2.25); shadow.material.map = new THREE.CanvasTexture(shade); shadow.material.polygonOffset = false; shadow.material.needsUpdate = true; shadow.position.set(0, .035, .08);
}
const bikes = new WeakMap();      // the old model's bike and shoes: a shorter index of it
export function bikeOf(g) {
  if (bikes.has(g)) return bikes.get(g); const part = g.attributes.aPart.array, I = g.index.array, keep = []; for (let i = 0; i < I.length; i += 3) if (!OLD_BODY.has(part[I[i]] % 64)) keep.push(I[i], I[i + 1], I[i + 2]);
  const o = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(g.attributes)) o.setAttribute(k, a); o.setIndex(keep); o.boundingSphere = g.boundingSphere; o.userData = g.userData; bikes.set(g, o); return o;
}
/** The old head's middle: hats, wings and hanging hair were made round it (see neck). */
const OLD = new THREE.Vector3(0, 1.4193, .4273);

export async function makeLook({ mesh, geometry, shadow, material, light = false, first = 'm1' }) {
  if (shadow) ground(shadow); const B0 = await body(first, light), S0 = await sheets(first, light), mat = material(S0), m = new THREE.SkinnedMesh(new THREE.BufferGeometry(), mat), U = mat.userData.look; m.name = 'rider-look'; m.boundingSphere = mesh.boundingSphere; m.castShadow = m.receiveShadow = true;
  const S = mesh.skeleton, two = ['neckA', 'neckB', 'skull'].map((n) => { const b = new THREE.Bone(); b.name = n; b.matrixAutoUpdate = false; mesh.add(b); return b; }), bones = [...S.bones.map((b) => (b.name === 'head' ? two[2] : b)), two[0], two[1]];
  m.bind(new THREE.Skeleton(bones, bones.map(() => new THREE.Matrix4())), new THREE.Matrix4()); m.visible = false; mesh.add(m);
  const N = [0, 1, 2].map(() => new THREE.Vector3()), C1 = new THREE.Vector3(), tip = new THREE.Matrix4(), p = [0, 1].map(() => new THREE.Vector3()), r = [0, 1].map(() => new THREE.Matrix4()), e = new THREE.Euler(), top = new THREE.Vector3(), hang = new THREE.Vector3(), fit = new THREE.Matrix4(); let B = B0, turn = 0, joint = null, gone = false;
  const K = { mesh: m, bike: bikeOf(geometry), pose: POSE, state: null, size: null,
    /** fn({ shoulder, elbow, drop }): told whenever the person changes. */
    joints(fn) { joint = fn; fn({ ...B, drop: DROP }); },
    /** The neck: two bones more between the chest and the skull; the skull turns on a bone of its own. The old head bone goes where the old head would sit on this skull, so hats, hair and wings keep their fit. */
    neck({ rotC, lb, LB, NB, nb, rotH, chest, neck, yaw, roll, place }) { const a = chest + (neck - chest) * .7; p[0].copy(N[0]).sub(LB).applyMatrix4(rotC).add(lb); r[0].makeRotationFromEuler(e.set(a, yaw * .25, roll * .25, 'YXZ')); p[1].copy(N[1]).sub(N[0]).applyMatrix4(r[0]).add(p[0]); r[1].makeRotationFromEuler(e.set(neck * 2 - a, yaw * .6, roll * .6, 'YXZ')); place(two[0], p[0], r[0]); place(two[1], p[1], r[1]); top.copy(N[2]).sub(N[1]).applyMatrix4(r[1]).add(p[1]); place(two[2], top, rotH); hang.copy(NB).sub(OLD).applyMatrix4(tip).add(C1).sub(N[2]); nb.copy(hang).applyMatrix4(rotH).add(top); rotH.multiply(tip); },
    /** b: js/kit/body.js's body; kit: resolveKit's; track: the velodrome's own helmet is on */
    async set(who, kit = null, track = false) {
      const b = who || {};
      const face = FACES.includes(b.face) ? b.face : b.shape === 'woman' ? 'f2' : 'm1', hat = track ? 'track' : b.headwear === 'cap' ? 'cap' : b.headwear === 'bare' ? 'bare' : kit?.storm?.hat ? 'hat' : kit?.helmetShape || 'road', my = ++turn;
      const s = { face, build: Math.max(-1.2, Math.min(1.2, +b.build || 0)), beard: BEARDS[b.beard] ? b.beard : '', hair: HAIR[b.hair] ? b.hair : '', head: hat, glasses: b.noGlasses || track ? null : kit?.glassesShape || 'shield', arms: !!kit?.long?.arms, legs: !!kit?.long?.legs };
      const [nb, G, sh] = await Promise.all([body(face, light), gear(face[0]), sheets(face, light)]); if (my !== turn || gone) return; const g = dress(s, nb, G, light); K.state = s; K.size = G.size;
      if (B !== nb || !m.visible) {
        B = nb; for (let i = 0; i < 3; i++) N[i].fromArray(nb.neck[i]); C1.fromArray(nb.skull); tip.makeRotationX(nb.skull[3]); const inv = m.skeleton.boneInverses, q = (i, a) => inv[i].makeTranslation(-a[0], -a[1], -a[2]); S.bones.forEach((x, i) => { const side = x.name.slice(-1), k = x.name.slice(0, -1); if (x.name === 'head') q(i, nb.neck[2]); else if (k === 'upperArm') q(i, nb.shoulder[side]); else if (k === 'forearm') q(i, nb.elbow[side]); else inv[i].copy(S.boneInverses[i]); }); q(S.bones.length, nb.neck[0]); q(S.bones.length + 1, nb.neck[1]);
        mat.map = sh.map; mat.normalMap = sh.normal; U.uMask.value = sh.mask; joint?.({ ...nb, drop: DROP });
      }
      if (m.geometry !== g) { if (m.geometry.userData.worn) m.geometry.userData.worn--; else if (!m.geometry.attributes.position) m.geometry.dispose(); m.geometry = g; g.userData.worn = (g.userData.worn || 0) + 1; } m.visible = true;
      U.uTone.value.set(...(nb.tone)); K.hairColor = b.color || ({ blond: '#cfa35c', brown: '#6f4526', dark: '#3a2417', black: '#17120f' })[nb.hair]; const c = new THREE.Color(K.hairColor); U.uHair.value.set(c.r, c.g, c.b); U.uBd.value = BEARDS[s.beard]?.[0] || 0; U.uSock.value = SOCKS[b.socks] || SOCKS.mid;
    },
    get hangs() { return K.state && K.state.head !== 'track' ? HAIR[K.state.hair]?.[1] || '' : ''; },
    /** How far the hanging hair moves in to a head without a helmet. */
    get hangAt() { return ['bare', 'cap', 'hat'].includes(K.state?.head) ? K.state.head === 'bare' ? [0, .008, this.hangs === 'plaits' ? .046 : this.hangs === 'braid' ? .078 : .094] : [0, .010, .052] : [0, .002, .016]; },
    get triangles() { return (m.geometry.index?.count || 0) / 3 + K.bike.index.count / 3; },
    dispose() { gone = true; if (m.geometry.userData.worn) m.geometry.userData.worn--; m.removeFromParent(); mat.dispose(); m.skeleton.dispose(); } };
  return K;
}
