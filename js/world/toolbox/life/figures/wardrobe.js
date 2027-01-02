// The people of every map: one body, a wardrobe of cuts, four levels of detail, one draw a level. [people v2, 19 Dec 2026]
// (owner: "work on the people … balance triangles and draw difficulty so they do not weigh down the runs … the changes to people should be universal"; his choices: natural,
//  slightly stylised; up to one and a half times the old cost; clothes by region and weather; no visible switch near you)
//
// The pieces are modelled by tools/people/wardrobe.py. A person is a net of PIECES (top, legs, head, skirt or coat-tail, hat, hair, hands, shoes, bag, phone); each piece's net is the same
// for all its cuts, and where its corners are for a cut is read from a small table in the vertex shader (by the corner's number). So a suit, a coat and a tee are one instanced draw,
// and a piece not worn folds away. What is finer than a triangle (folds, buttons, faces) is in two sheets: wardrobe-n (bent normal, shade), wardrobe-m (which cloth is where).
//
//   dress(look) → { top, legs, tail, head, hat, hair, bag, phone, shoe, bits, shirt, pants, accent, shoes }      what a look (people.js randomLook) wears here, in this weather
//   setClimate({ region, tempC, wet })      the place: set by the world before its people are made. Nothing set: a mild day, anywhere
//   bodyGeometry(level) · wardrobeUniforms() · WARD_GLSL …      for people.js; posedBody(look, …) the same on the CPU
import * as THREE from '../../../../../vendor/three.js';
import { WARDROBE, CORNERS } from './wardrobe-data.js';
import { FACE_GLSL } from './face.js';
/** Where the head's middle is and its size against the spectators' (tools/people/wardrobe.py HO, HS): the face is painted by it. [spectators, second round, 2 Jan 2027] */
const HEAD_AT = 'vec3(0., 1.652, -.002)', HEAD_K = '.90', WHO = { woman: .32, woman_b: .32, elder: .62, elder_w: .82, teen: .92, child: .92 };

export const LEVEL = { hi: 0, mid: 1, lo: 2, far: 3 };
export const PIECE = Object.fromEntries(WARDROBE.pieces.map((n, i) => [n, i]));
export const CUT = Object.fromEntries(WARDROBE.pieces.map((n) => [n, Object.fromEntries(WARDROBE.cuts[n].map((c, i) => [c, i]))]));
const NP = WARDROBE.pieces.length, MAXC = 16, W = 1024;
const bytes = (t) => (typeof atob === 'function' ? Uint8Array.from(atob(t), (c) => c.charCodeAt(0)) : new Uint8Array(Buffer.from(t, 'base64')));
let RAW = null, TABLE = null, SHEETS = null;
const raw = () => (RAW ||= (() => { const b = bytes(CORNERS); return { b, i16: new Int16Array(b.buffer), n: b.length / 16, lv: WARDROBE.levels.map((L) => ({ ...L, uv: new Uint16Array(bytes(L.uv).buffer), tri: new Uint16Array(bytes(L.tri).buffer) })) }; })());

/** Every cut's corners (16 bytes each), and after them, from row `ROWS`, where each cut begins and its tile: [level × pieces × 16]. */
export const ROWS = Math.ceil(atobLength(CORNERS) / 16 / W);
function atobLength(t) { return t.length / 4 * 3 - (t.endsWith('==') ? 2 : t.endsWith('=') ? 1 : 0); }
function table() {
  if (TABLE) return TABLE;
  const R = raw(), d = new Uint32Array(W * (ROWS + 1) * 4); d.set(new Uint32Array(R.b.buffer)); let k = W * ROWS * 4;
  for (const L of R.lv) WARDROBE.pieces.forEach((p, i) => { for (let c = 0; c < MAXC; c++, k += 4) { const at = L.pieces[p]?.cuts[c], t = WARDROBE.tiles[p][c]; if (at == null || !t) continue; d[k] = at; d[k + 1] = t[0] | t[1] << 16; d[k + 2] = t[2] | t[3] << 16; d[k + 3] = 1; } });
  const t = new THREE.DataTexture(d, W, ROWS + 1, THREE.RGBAIntegerFormat, THREE.UnsignedIntType); t.internalFormat = 'RGBA32UI'; t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return (TABLE = t);
}
let HALF = false;
/** Light: the sheets at half size (a quarter of the memory). Before the first person is made. */
export const setSheets = ({ half = false } = {}) => { HALF = half; };
function sheets() {
  if (SHEETS) return SHEETS;
  const load = (f, c) => {
    const px = new Uint8Array(c), t = new THREE.DataTexture(px, 1, 1, THREE.RGBAFormat); t.needsUpdate = true; const u = { value: t };
    if (typeof Image !== 'undefined' && typeof document !== 'undefined' && document.createElement('canvas').getContext?.('2d')) new THREE.ImageLoader().load(new URL(`../../../../../models/people/${f}`, import.meta.url).href, (img) => {
      let src = img; if (HALF) { const cv = document.createElement('canvas'); cv.width = cv.height = img.width / 2; const g = cv.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(img, 0, 0, cv.width, cv.height); src = cv; }
      const T = new THREE.Texture(src); T.flipY = false; T.colorSpace = THREE.NoColorSpace; T.anisotropy = HALF ? 1 : 4; T.generateMipmaps = true; T.minFilter = THREE.LinearMipmapLinearFilter; T.needsUpdate = true; u.value = T; t.dispose(); SHEETS.ready = (SHEETS.ready || 0) + 1;
    }, undefined, () => console.warn(`people: ${f} did not load; they are drawn plain`));
    return u;
  };
  SHEETS = {}; SHEETS.n = load('wardrobe-n.webp', [128, 128, 212, 255]); SHEETS.m = load('wardrobe-m.webp', [255, 0, 0, 255]); return SHEETS;
}
export const wardrobeUniforms = () => { const s = sheets(); return { uWard: { value: table() }, uWardN: s.n, uWardM: s.m }; };
export const sheetsReady = () => (SHEETS?.ready || 0) >= 2;

const GEO = new Map();
/** A level's net: `position` holds (piece, corner's number in it, level), the rest is looked up. (`normal` is the same numbers: without one the renderer shades every triangle flat.) */
export function bodyGeometry(level = 0) {
  const L = raw().lv[level], g = new THREE.BufferGeometry(), p = new Float32Array(L.n * 3), u = new Float32Array(L.n * 2), at = WARDROBE.pieces.map((n) => L.pieces[n]?.at ?? 0);
  for (let i = 0; i < L.n; i++) { const k = L.uv[i * 3 + 2]; p[i * 3] = k; p[i * 3 + 1] = i - at[k]; p[i * 3 + 2] = level; u[i * 2] = L.uv[i * 3] / 65535; u[i * 2 + 1] = L.uv[i * 3 + 1] / 65535; }
  const a = new THREE.BufferAttribute(p, 3); g.setAttribute('position', a); g.setAttribute('normal', a); g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); g.setIndex(new THREE.BufferAttribute(L.tri.slice(), 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 1.5); g.boundingBox = new THREE.Box3(new THREE.Vector3(-.8, 0, -.8), new THREE.Vector3(.8, 2.2, .8)); g.userData.body = level; return g;
}
export const bodyTriangles = (level) => raw().lv[level].tri.length / 3;
/** The triangles a look really shows at a level (what isn't worn has no area). */
export const wornTriangles = (look, level) => { const w = dress(look), L = raw().lv[level]; return WARDROBE.pieces.reduce((n, p) => n + (cutOf(w, p) >= 0 && L.pieces[p] ? L.pieces[p].tris : 0), 0); };

// ---------------------------------------------------------------------------------------------------------------- what they wear
let CLIMATE = { region: '', tempC: 17, wet: 0 };
export const setClimate = (c = {}) => { CLIMATE = { region: '', tempC: 17, wet: 0, ...c }; SEASON++; };
export const climate = () => CLIMATE;
/** Goes up whenever people should change their clothes (race-day.js makes its cards again). */
export const season = () => SEASON;
let SEASON = 0;
const B = { SLEEVES: 1, LONG_PANTS: 2, SKIRT: 4, LONG_HAIR: 8, CAP: 16, PACK: 32, PROP: 64, HELMET: 128, JACKET: 256, HOOD: 512, BEANIE: 1024, ROD: 2048, STYLE: 4096 };
const col = (h) => new THREE.Color(h), cache = new Map(), C = (h) => { let c = cache.get(h); if (!c) cache.set(h, c = col(h)); return c; };
const COATS = ['#2a2d33', '#3a3f4a', '#6b5a48', '#8a7a64', '#4a3f3a', '#2f3b4d', '#a8957a', '#5a6258', '#1f2226', '#7a3b34'], PUFF = ['#23272e', '#2f4660', '#5d3a3a', '#4a5a48', '#a33d2e', '#c98a2b', '#6e7780', '#31505a'], SHELL = ['#a8483a', '#c79a3c', '#3a6a80', '#4a7560', '#2b4058', '#7f8a90', '#bdb8a8', '#54506e', '#2d3436'];
const ACCENT = ['#e9e4d8', '#22262e', '#7a2d2a', '#33506e', '#b98b3a', '#4d5a4a', '#8c8f92', '#d7c3a5'], BOOTS = ['#231f1d', '#4a3426', '#2c3442'], SHOES = ['#231f1d', '#4a3426', '#e4e0d6', '#2c3442', '#6d6a66', '#8a6a48'];
const DYES = ['#efe6d2', '#e6d8ba', '#d9c08a', '#c98a4a', '#b5583a', '#8a9a62', '#5f86a8', '#f2ecdf', '#a8455a', '#e8dcc4'], WOOLS = ['#7a3428', '#5a4a34', '#3f4f5c', '#6b5a48', '#4d5a40', '#8a6a3c', '#54404a', '#6e3b30'], LINENS = ['#e6dcc6', '#d8c9a8', '#cdb9a0', '#b9c0bd', '#e0d2b4', '#c9a27c'], SKIRTS = ['#5c3a30', '#3f4a58', '#6e5a3a', '#7a3a34', '#4a5344', '#8a6f4a', '#4a3a42'], BREECHES = ['#b8a880', '#6a5a44', '#4a4438', '#8a7a5c', '#3c3a38', '#7a6248'], OLD = { legs: 'bare', hat: null, same: true, whole: true };
// what is a little more often worn somewhere (a minority among ordinary clothes), by the region's name
const LOCAL = {
  japan: [['f', .03, { top: 'kimono', tail: 'robe', legs: 'bare', hair: 'bun', hat: null, shirts: ['#2f3f63', '#8a3b4a', '#c9b7c4', '#41604f', '#d8d3c4'] }]],
  andes: [['f', .16, { top: 'shawl', tail: 'pollera', legs: 'tights', hat: 'bowler', hair: 'tail', shirts: ['#a3364a', '#c2582f', '#2f6a6a', '#7a3a78', '#b98a2e'], pants: ['#7a2340', '#24406a', '#2f5a3f', '#4a2a5a', '#20242c'] }], ['m', .16, { hat: 'chullo' }]],
  maghreb: [['m', .26, { top: 'coat', tail: 'robe', legs: 'chinos', shirts: ['#b7a27f', '#6b5a48', '#8f8a7c', '#4a5a6e', '#d9cfb8'] }], ['f', .5, { hat: 'scarf', tail: 'robe', top: 'blouse', shirts: ['#7a5566', '#4f6a70', '#a88f72', '#3f3f4d'] }]],
  alps: [['m', .07, { hat: 'flat' }]], france: [['m', .07, { hat: 'flat' }]], italy: [['m', .06, { hat: 'flat' }]], spain: [['m', .05, { hat: 'flat' }]], greece: [['m', .06, { hat: 'flat' }]], britain: [['m', .08, { hat: 'flat' }]], balkans: [['f', .08, { hat: 'scarf' }]],
  // [olympus treatment, 26 Dec 2026] the people of a myth: tunics, long chitons, a cloak over one shoulder; bare legs, nothing carried (scene "people": { "region": "ancient" })
  ancient: [['f', .55, { ...OLD, top: 'tank', tail: 'long', hair: 'bun', shirts: DYES }], ['f', 1, { ...OLD, top: 'shawl', tail: 'robe', hair: 'long', shirts: DYES }], ['m', .5, { ...OLD, top: 'teef', tail: 'skirt', shirts: DYES }], ['m', .8, { ...OLD, top: 'shawl', tail: 'robe', shirts: DYES }], ['m', 1, { ...OLD, top: 'tank', tail: 'long', shirts: DYES }]],
  // [sleepy hollow treatment, 28 Dec 2026] a small town about 1900 on a cool evening: long skirts with a jacket or a pale blouse, shawls; long coats and jackets, bowlers, flat caps; nothing carried (scene "people": { "region": "gaslight" })
  gaslight: [['f', .38, { whole: true, legs: 'tights', top: 'blazer', tail: 'long', hat: 'sun', shirts: WOOLS, pants: SKIRTS }], ['f', .66, { whole: true, legs: 'tights', top: 'blouse', tail: 'long', hat: null, hair: 'bun', shirts: LINENS, pants: SKIRTS }], ['f', .84, { whole: true, legs: 'tights', top: 'shawl', tail: 'long', hat: null, hair: 'bun', shirts: WOOLS, pants: SKIRTS }], ['f', 1, { whole: true, legs: 'tights', top: 'blazer', tail: 'long', hat: null, hair: 'bun', shirts: WOOLS, pants: SKIRTS }],
    ['m', .36, { whole: true, top: 'coat', tail: 'coat', legs: 'chinos', hat: 'bowler', shirts: WOOLS, pants: BREECHES }], ['m', .62, { whole: true, top: 'blazer', tail: null, legs: 'chinos', hat: 'flat', shirts: WOOLS, pants: BREECHES }], ['m', .8, { whole: true, top: 'blazer', tail: null, legs: 'chinos', hat: 'bowler', shirts: WOOLS, pants: BREECHES }], ['m', 1, { whole: true, top: 'coat', tail: 'coat', legs: 'chinos', hat: 'flat', shirts: WOOLS, pants: BREECHES }]],
  norway: [['a', .22, { top: 'knit' }]], colombia: [['a', .16, { hat: 'sun' }]], australia: [['a', .2, { hat: 'sun' }]], africa: [['a', .12, { hat: 'sun' }]],
};
/** What a look wears: its own outfit bits, then the weather, then the place. Pure: the same look, the same clothes (until the climate changes). */
export function dress(look, y = null) {
  if (y != null && look._y == null) look._y = y;   // (how high up they stand: the first time they are placed)
  if (look._w && look._w.key === look.bits && look._w.season === SEASON && look._w.s0 === look.shirt && look._w.p0 === look.pants) return look._w;
  const bits = look.bits, seed = Math.abs(Math.sin(look.h * 913.7 + look.g * 377.1 + look.hair * 7.7) * 43758.5453), h = (k) => { const v = Math.sin(seed + k * 12.9898) * 43758.5453; return v - Math.floor(v); }, pick = (k, a) => a[Math.floor(h(k) * a.length) % a.length];
  const style = bits / B.STYLE & 7, kid = look.h < .86, has = (b) => (bits & b) !== 0, fem = look.fem ?? (has(B.SKIRT) || has(B.LONG_HAIR) || style === 2 || (style === 1 && h(1) < .85) || (style === 0 && h(2) < .18)), T = look.sporty ? 17 : CLIMATE.tempC - 6 * Math.max(0, look._y ?? 0) / 1000, fixed = !!look.fixed, plain = !look.styled;
  let old = false, top, legs, tail = null, hat = has(B.CAP) ? 'cap' : has(B.BEANIE) ? 'beanie' : null, jacket = has(B.JACKET), hood = has(B.HOOD), sleeves = has(B.SLEEVES), long = has(B.LONG_PANTS), skirt = has(B.SKIRT), shirt = look.shirt, pants = look.pants, accent = C(pick(3, ACCENT));
  // the weather: what is warm enough, what keeps the rain off
  if (!fixed) {
    if (T >= 24) { if (jacket && h(4) < .85) jacket = false; hood &&= h(4) < .2; if (hat === 'beanie') hat = 'cap'; sleeves &&= h(5) < .45; long &&= h(6) < .7; if (!hat && h(7) < .16) hat = 'sun'; }
    else if (T < 13) { long ||= !skirt && h(6) < (T < 8 ? 1 : .8); sleeves = true; if (!hood && h(4) < (T < 6 ? .95 : .6)) jacket = true; if (!hat && h(7) < (T < 6 ? .55 : .2)) hat = 'beanie'; if (hat === 'cap' && T < 4) hat = 'beanie'; }
  }
  const wet = CLIMATE.wet > .25 && !fixed && !look.sporty, coat = T < 6 ? (h(8) < .72 ? 'puffer' : 'coat') : T < 14 ? pick(8, ['coat', 'coat', 'puffer', 'rain', fem ? 'blazer' : 'suit']) : pick(8, fem ? ['blazer', 'blazer', 'rain', 'coat'] : ['suit', 'blazer', 'rain', 'suit']);
  if (wet && h(9) < .5) { top = 'rain'; if (h(10) < .62) hat = 'hood'; sleeves = true; } else if (jacket) top = kid && (coat === 'suit' || coat === 'blazer' || coat === 'coat') ? 'puffer' : coat; else if (hood) top = 'hoodie'; else if (sleeves) top = fem ? pick(11, ['blouse', 'knit', 'blouse', 'shirt']) : pick(11, ['shirt', 'knit', 'shirt', 'knit']); else top = fem ? pick(11, T >= 22 ? ['teef', 'tank', 'teef', 'polo'] : ['teef', 'teef', 'polo']) : pick(11, ['tee', 'tee', 'polo']);
  if (top === 'blazer' && !fem) top = 'suit';
  if (skirt) { tail = pick(12, kid ? ['pleats', 'skirt'] : ['skirt', 'pleats', 'pencil', 'long', 'dress', 'skirt']); if (tail === 'dress' && (top === 'rain' || top === 'coat' || top === 'puffer' || top === 'suit' || top === 'blazer' || top === 'hoodie')) tail = 'skirt'; legs = T < 14 || (T < 19 && h(13) < .5) ? 'tights' : 'bare'; }
  else legs = !long ? 'shorts' : look.sporty ? 'slim' : top === 'suit' || top === 'blazer' ? 'chinos' : pick(12, fem ? ['slim', 'jeans', 'wide', 'chinos', 'jeans'] : ['chinos', 'jeans', 'jeans', 'chinos', T < 10 ? 'hiking' : 'wide']);
  if (top === 'coat' && !skirt) tail = 'coat';
  if (look.sporty) { top = fem ? (h(11) < .4 ? 'tank' : 'teef') : 'tee'; if (hat === 'sun') hat = 'cap'; }
  let hair = look.hair >= 7 ? 'bald' : has(B.LONG_HAIR) ? (h(14) < .34 ? 'bob' : 'long') : ['short', 'tail', 'bun', 'curly', 'buzz'][style] || 'short'; if (hair === 'short') hair = fem ? (h(15) < .6 ? 'bob' : 'side') : h(15) < .45 ? 'side' : 'short'; if (hair === 'curly' && h(15) < .35) hair = 'afro';
  // ([people plan P1, 21 Dec] ten heads, each its own shape: the teens of the taller children, broad and fuller faces, the old women their own)
  let head = kid ? ((look.h || 0) > .76 ? 'teen' : 'child') : look.hair >= 5 && look.hair < 7 ? (fem ? 'elder_w' : 'elder') : fem ? pick(16, ['woman', 'woman_b', 'woman', 'woman_b', 'woman']) : pick(16, ['man', 'man_b', 'stubble', 'beard', 'man', 'man_b', 'stubble']);
  // what shirts and coats are coloured: a fan's or a uniform's colour stays; an everyday one is quieter than paint
  if (!fixed && !look.forced && plain) { if (top === 'suit' || top === 'blazer' || top === 'coat') shirt = C(pick(17, COATS)); else if (top === 'puffer') shirt = C(pick(17, PUFF)); else if (top === 'rain') shirt = C(pick(17, SHELL)); if (top === 'suit') pants = shirt; else if (legs === 'jeans') pants = C(pick(18, ['#34465f', '#2a3547', '#50657f', '#23272e', '#6b7c90'])); }
  if (!fixed && !look.sporty) for (const [who, share, o] of LOCAL[CLIMATE.region] || []) { if ((who === 'f' && !fem) || (who === 'm' && fem) || (!o.whole && ((kid && (o.tail || o.hat === 'flat')) || look.forced || (wet && hat === 'hood')))) continue; if (h(20) < share) { if (o.top) top = o.top; if (o.tail !== undefined) tail = o.tail; if (o.legs) legs = o.legs; if (o.hat !== undefined) hat = o.hat; if (o.hair) hair = o.hair; if (o.shirts) shirt = C(pick(21, o.shirts)); if (o.pants) pants = C(pick(22, o.pants)); if (o.same) pants = shirt; if (o.whole) old = true; break; } }
  if (look.top) { top = look.top; if (look.tail !== undefined) tail = look.tail; else if (tail === 'coat') tail = null; } if (look.hat !== undefined) hat = look.hat; if (look.legs) legs = look.legs; if (look.accent) accent = look.accent;
  if (hat) { if (['hood', 'scarf', 'beanie', 'chullo'].includes(hat) && ['bun', 'afro', 'curly', 'side'].includes(hair)) hair = 'short'; if (hair === 'afro' || (hair === 'bun' && hat !== 'cap')) hair = 'short'; if (hat === 'hood') { accent = shirt; if (hair === 'long' || hair === 'tail' || hair === 'bob') hair = 'short'; } if (hat === 'scarf') hair = 'short'; if (hat === 'bowler') accent = C('#2a2320'); if (hat === 'sun') accent = C(pick(23, ['#d9c79c', '#c9b27c', '#e6dcc2'])); }
  const shoe = !old && (look.sporty || kid || legs === 'shorts' || h(24) < .42) ? 'trainer' : T < 8 ? 'boot' : h(24) < .85 ? 'shoe' : 'boot', shoes = C(old ? (CLIMATE.region === 'gaslight' ? '#2b211b' : '#8a6a48') : shoe === 'trainer' ? pick(25, ['#e4e0d6', '#2c3442', '#e4e0d6', '#6d6a66', '#2c3442', '#6d6a66', '#a33d2e']) : pick(25, T < 0 ? BOOTS : SHOES));
  const full = { hoodie: 1, knit: 1, shirt: 1, blouse: 1, puffer: 1, suit: 1, blazer: 1, coat: 1, rain: 1, vest: 1, shawl: 1 }[top], patterned = { tee: 1, teef: 1, knit: 1, shirt: 1, blouse: 1, polo: 1, tank: 1 }[top] && !look.fixed;
  return (look._w = { key: bits, season: SEASON, s0: look.shirt, p0: look.pants, top, legs, tail, head, hat, hair, bag: has(B.PACK) && !old ? (h(26) < .6 ? 'pack' : 'tote') : null, phone: old ? null : has(B.PROP) ? 'phone' : has(B.ROD) ? 'rod' : null, shoe, shirt, pants, accent, shoes,
    sleeves: !!full, long: !(legs === 'shorts' || legs === 'bare'), patterned: !!patterned && !old, skirted: !!tail && tail !== 'coat', coated: tail === 'coat' || top === 'puffer' || top === 'rain' || top === 'hoodie', dark: legs === 'tights' });
}
function cutOf(w, p) { if (p === 'LEGS' && (w.tail === 'long' || w.tail === 'robe')) return -1; const n = { TOP: w.top, LEGS: w.legs, HEAD: w.head, TAIL: w.tail, HAT: w.hat, HAIR: w.hair, HAND: 'hand', SHOE: w.shoe, BAG: w.bag, PHONE: w.phone }[p]; return n == null ? -1 : CUT[p][n]; }
const pack = (c) => Math.round(c.r * 255) * 65536 + Math.round(c.g * 255) * 256 + Math.round(c.b * 255);
/** A look as the shader reads it: [top, legs, head | tail, hat, hair | shoe, bag, phone, plain? | the second colour], and the shoes' colour by itself. */
export function wearOf(look) {
  const w = dress(look); if (w.code) return w.code; const c = (p) => Math.max(p === 'LEGS' ? 0 : -1, cutOf(w, p));
  return (w.code = [c('TOP') + c('LEGS') * 16 + c('HEAD') * 256, c('TAIL') + 1 + (c('HAT') + 1) * 16 + (c('HAIR') + 1) * 256, c('SHOE') + (c('BAG') + 1) * 4 + (c('PHONE') + 1) * 16 + (w.patterned ? 64 : 0) + SHOECOL.indexOf('#' + w.shoes.getHexString()) * 128, pack(w.accent)]);
}
const SHOECOL = ['#231f1d', '#4a3426', '#e4e0d6', '#2c3442', '#6d6a66', '#8a6a48', '#a33d2e'];
const lin = (hex) => { const c = new THREE.Color(hex); return `vec3(${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)})`; };

// ---------------------------------------------------------------------------------------------------------------- the shader's side
const LOOSE = ['tee', 'teef', 'knit', 'hoodie', 'puffer', 'suit', 'blazer', 'coat', 'rain', 'vest', 'tank'], OWN_TAIL = ['skirt', 'pleats', 'pencil', 'long', 'dress', 'pollera'];
export const WARD_V = `
  uniform highp usampler2D uWard; attribute vec4 iWear; varying vec2 vWuv; varying vec3 vWat; varying float vWao; flat varying vec3 vWp; flat varying vec3 vWs; flat varying vec3 vWk; flat varying vec2 vWf; flat varying vec4 vWh;
  const vec3 WARD_SHOES[7] = vec3[7](${SHOECOL.map(lin).join(', ')});
  vec3 wardUnpack(float f) { return vec3(floor(f / 65536.), mod(floor(f / 256.), 256.), mod(f, 256.)) / 255.; }
  int wardPiece, wardCut; vec3 wardP, wardN; float wardAO; ivec2 wardB; float wardW;
  // the corner's place, normal and bones for this person's cut of the piece (false: not worn)
  bool wardCorner() {
    wardPiece = int(position.x + .5); int x = int(iWear.x + .5), y = int(iWear.y + .5), z = int(iWear.z + .5);
    wardCut = wardPiece == ${PIECE.TOP} ? x & 15 : wardPiece == ${PIECE.LEGS} ? (x >> 4) & 15 : wardPiece == ${PIECE.HEAD} ? x >> 8 : wardPiece == ${PIECE.TAIL} ? (y & 15) - 1 : wardPiece == ${PIECE.HAT} ? ((y >> 4) & 15) - 1 : wardPiece == ${PIECE.HAIR} ? (y >> 8) - 1
      : wardPiece == ${PIECE.SHOE} ? z & 3 : wardPiece == ${PIECE.BAG} ? ((z >> 2) & 3) - 1 : wardPiece == ${PIECE.PHONE} ? ((z >> 4) & 3) - 1 : 0;
    if (wardCut < 0) return false;
    uvec4 q = texelFetch(uWard, ivec2((int(position.z + .5) * ${NP} + wardPiece) * ${MAXC} + wardCut, ${ROWS}), 0); if (q.w == 0u) return false;
    int i = int(q.x) + int(position.y + .5); uvec4 c = texelFetch(uWard, ivec2(i % ${W}, i / ${W}), 0);
    vWuv = (vec2(float(q.y & 65535u), float(q.y >> 16)) + 4. + uv * (vec2(float(q.z & 65535u), float(q.z >> 16)) - 8.)) / ${WARDROBE.sheet}.;
    wardP = vec3(float(int(c.x << 16) >> 16), float(int(c.x) >> 16), float(int(c.y << 16) >> 16)) / 8000.; wardN = vec3(float(int(c.y << 8) >> 24), float(int(c.y) >> 24), float(int(c.z << 24) >> 24)) / 127.;
    wardAO = float((c.z >> 8) & 255u) / 255.; uint b = (c.z >> 16) & 255u; wardB = ivec2(int(b & 15u), int(b >> 4)); wardW = float(c.z >> 24) / 255.;
    if (wardPiece == ${PIECE.HAIR} && (y >> 4 & 15) > 0) { vec3 o = vec3(0., 1.64, -.012); wardP = o + (wardP - o) * mix(1., .93, smoothstep(1.64, 1.70, wardP.y)); }   // (under a hat the hair lies flat)
    { int top = x & 15; bool out_ = ${LOOSE.map((c) => `top == ${CUT.TOP[c]}`).join(' || ')}, skirt = ${OWN_TAIL.map((c) => `(y & 15) == ${CUT.TAIL[c] + 1}`).join(' || ')};   // what goes under what: trousers under a loose hem, a shirt into a skirt
      if (wardPiece == ${PIECE.LEGS} && (${['long', 'robe'].map((c) => `(y & 15) == ${CUT.TAIL[c] + 1}`).join(' || ')})) return false;   // (a long skirt hides them, and they would walk through it)
      if (wardPiece == ${PIECE.LEGS} && (out_ || (y & 15) > 0)) wardP.xz *= 1. - .16 * smoothstep(.85, .93, wardP.y); if (wardPiece == ${PIECE.TOP} && skirt && out_) wardP.xz *= 1. - .2 * smoothstep(1.06, 1.0, wardP.y) * step(abs(wardP.x), .185); }
    return true;
  }
  void wardColours(vec3 hair) {
    vec3 ac = wardUnpack(iWear.w); int z = int(iWear.z + .5); vWao = wardAO; vWat = wardP; vWk = iC; vWh = vec4(fract(iLook.x * 91.7 + iLook.y * 37.1 + iC.r * 53.3 + iA.g * 17.9), 0., int(iAnim.x + .5) == 5 ? .9 : int(iAnim.x + .5) == 7 ? .4 : 0., fract(iLook.y * 71.3 + iC.g * 29.7)); vWs = ac; vWp = iA;
    if (wardPiece == ${PIECE.LEGS}) vWp = iB; else if (wardPiece == ${PIECE.HEAD}) { vWp = iC * vec3(.92, .50, .46); vWs = hair * .8; vWh.y = ${WARDROBE.cuts.HEAD.map((n, i, a) => (i < a.length - 1 ? `wardCut == ${i} ? ` : '') + (WHO[n] ?? .02).toFixed(2)).join(' : ')}; } else if (wardPiece == ${PIECE.HAIR}) vWp = hair; else if (wardPiece == ${PIECE.HAT}) { vWp = ac; vWs = iA; }
    else if (wardPiece == ${PIECE.SHOE}) vWp = WARD_SHOES[min(z >> 7, 6)]; else if (wardPiece == ${PIECE.BAG}) vWp = ac * .6; else if (wardPiece == ${PIECE.TAIL}) { if (${WARDROBE.tailOf.map((o, i) => (o === 'pants' ? `wardCut == ${i}` : '')).filter(Boolean).join(' || ')}) vWp = iB; vWs = vWp; }
    vWf = vec2((z & 64) != 0 && wardPiece == ${PIECE.TOP} ? fract(iAnim.y * 3.17 + iLook.y * 11.3 + iLook.x * 5.1) : -1., float(wardPiece));
  }`;
export const WARD_F = `
  uniform sampler2D uWardN; uniform sampler2D uWardM; varying vec2 vWuv; varying vec3 vWat; varying float vWao; flat varying vec3 vWp; flat varying vec3 vWs; flat varying vec3 vWk; flat varying vec2 vWf; flat varying vec4 vWh; uniform float uTime; vec3 wardBend; float wardGone; ${FACE_GLSL}`;
/** In place of the colour: the cloths by the sheet, a shirt's stripes, the shade. `wardRaw` is the same without any shade (what the person's card is painted with). */
export const WARD_COLOR = `
  vec3 wardRaw; {
    vec3 wn = texture2D(uWardN, vWuv).rgb, wm = texture2D(uWardM, vWuv).rgb; float rest = max(0., 1. - wm.r - wm.g - wm.b), sh = wn.b * 1.2; wardBend = vec3(wn.rg * 2. - 1., 0.);
    vec3 P = vWp; float fr = vWf.x, x = vWat.x, y = vWat.y; bool top = vWf.y < .5;
    if (vWf.y < 1.5 || vWf.y == 3.) P = mix(vec3(dot(P, vec3(.3, .59, .11))), P, .84) * .95;                              // (cloth is quieter than paint)
    vec3 Q = P;
    if (fr >= 0.) { float sn = fract(fr * 7.31), hue = fract(fr * 13.7); vec3 other = hue < .4 ? vec3(.86, .84, .78) : hue < .7 ? vec3(.05, .07, .13) : mix(vec3(.6, .08, .06), vec3(.75, .5, .08), step(.85, hue));
      float aa = fwidth(y) * 14.;
      if (sn < .2) Q = mix(P, other, smoothstep(.5 - aa, .5 + aa, abs(fract(y * 14.) * 2. - 1.)) * .84); else if (sn < .32) Q = mix(P, other, smoothstep(.012, .0, abs(y - 1.27) - .045) * .88);
      else if (sn > .44 && sn < .56) { vec2 q = abs(fract(vec2(x * 16., y * 13.)) - .5); Q = mix(P, P * .58, step(.34, max(q.x, q.y)) * .55); } }
    wardRaw = (fr >= 0. ? bfShirtFar(vWp, fr) : P) * wm.r + vWs * wm.g + vWk * wm.b + vec3(rest * min(sh, 1.));
    diffuseColor.rgb = ((Q * wm.r + vWs * wm.g + vWk * wm.b) * sh + vec3(rest * sh)) * vWao;
    if (vWf.y == ${PIECE.HEAD}.) { vec3 hp = (vWat - ${HEAD_AT}) / ${HEAD_K}; if (hp.z > .025) { vec3 sk = vWk * wm.b + vWs * wm.g, al = sk; float rr = 1.; bfFace(al, rr, hp, vWh.y, vWh.x, vWh.w, vWk, vWs, vWh.z, uTime); diffuseColor.rgb = al * sh * mix(1., vWao, .8); } } }`;
/** The folds bend the light. (After the normal is known; \`k\`: how much, as GLSL.) */
export const wardNormal = (k) => `
  { vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(vWuv), s1 = dFdy(vWuv); vec3 a = cross(q1, normal), b = cross(normal, q0), T = a * s0.x + b * s1.x, U = a * s0.y + b * s1.y; float lt = dot(T, T), lu = dot(U, U);
    if (lt > 0. && lu > 0.) normal = normalize(normal * sqrt(max(.05, 1. - dot(wardBend.xy, wardBend.xy))) + (T * inversesqrt(lt) * wardBend.x + U * inversesqrt(lu) * wardBend.y) * ${k}); }`;

// ---------------------------------------------------------------------------------------------------------------- on the CPU
const step3 = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** A look's body in the rest pose at a level: corners with bones, and what each is painted with. each(i, { x, y, z, nx, ny, nz, b0, b1, w, ao, piece, m: [P, S, K, rest] }) → the triangles left. */
export function walkBody(look, level, each) {
  const R = raw(), L = R.lv[level], w = dress(look), keep = new Int32Array(L.n).fill(-1), v = {}; let n = 0;
  for (const p of WARDROBE.pieces) {
    const q = L.pieces[p], c = cutOf(w, p); if (!q || c < 0) continue;
    for (let i = 0; i < q.n; i++) { const o = (q.cuts[c] + i) * 16, b = R.b, s = (k) => (b[k] << 24) >> 24; v.x = R.i16[o / 2] / 8000; v.y = R.i16[o / 2 + 1] / 8000; v.z = R.i16[o / 2 + 2] / 8000; v.nx = s(o + 6) / 127; v.ny = s(o + 7) / 127; v.nz = s(o + 8) / 127; v.ao = b[o + 9] / 255; v.b0 = b[o + 10] & 15; v.b1 = b[o + 10] >> 4; v.w = b[o + 11] / 255; v.piece = p; if (p === 'LEGS' && (w.tail || LOOSE.includes(w.top))) { const k = 1 - .16 * step3(.85, .93, v.y); v.x *= k; v.z *= k; } if (p === 'TOP' && OWN_TAIL.includes(w.tail) && LOOSE.includes(w.top) && Math.abs(v.x) < .185) { const k = 1 - .2 * (1 - step3(1.0, 1.06, v.y)); v.x *= k; v.z *= k; }
      v.m = [b[o + 12] / 255, b[o + 13] / 255, b[o + 14] / 255, b[o + 15] / 255]; keep[q.at + i] = n++; each(v, w); }
  }
  const idx = []; for (let t = 0; t < L.tri.length; t += 3) { const a = keep[L.tri[t]], b = keep[L.tri[t + 1]], c = keep[L.tri[t + 2]]; if (a >= 0 && b >= 0 && c >= 0) idx.push(a, b, c); } return idx;
}
export const tailOfShirt = (cut) => WARDROBE.tailOf[CUT.TAIL[cut]] === 'shirt';
