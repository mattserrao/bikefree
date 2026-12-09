// Building kit: Breton shop fronts (Long Valley visual pass, 9 Dec 2026 — user: "storefront/house details", chose shop
// types and signs, window displays with depth, street life at the shops, the whole Kerbrume loop; the photo look only).
//
// A shop of a style with shopKit 'breton' (presets.js: kerbrume-shops, port-lantern) gets, in place of the plain awning:
//   - a type (boulangerie, crêperie, poissonnerie, café, épicerie, fleuriste, accastillage, librairie) and an invented
//     Breton name (no real firm), painted on its fascia board and on a blade sign;
//   - display windows with depth: a room 1.4 m deep behind the glass (interior mapping: the back wall a picture of the
//     type's goods, the sides and floor from it), the sky's sheen on the glass, glazing bars; lit at night;
//   - an awning on some (the type's colours), and street life by type where the sidewalk has room: a terrace (tables,
//     chairs, a parasol) for cafés and crêperies, crates of produce, fish on ice, flower buckets, a chalkboard, bikes;
//     and people: sitting at the terraces, looking in the windows, at the stalls (world.tileSpots: graph-life.js).
//
// One canvas atlas (1024², ~5.6 MB with mips; built once, only when a Breton shop is drawn) and one mesh per city tile
// (kit-adapter.js) with its own small material; the furniture goes into the kit's detail writer (no new draw).
//   bretonShop(ctx, fs, fr, P3)   assemble.js: records the shop on the detail writer (d.shops, d.spots) and draws its dressing
//   makeShopMesh(list, name, night)  the tile's boards, signs and windows: a Mesh (null: none)
import * as THREE from '../../../../../vendor/three.js';
import { S } from './presets.js';
import { anchor } from '../../core/shader-patch.js';

export const SHOP_TYPES = [
  { type: 'boulangerie', names: ['Boulangerie Le Goff', 'Boulangerie Ty Bara', 'Fournil de la Brume'], awn: ['#b8862f', '#f1e6cc'], fascia: ['#6b3a22', '#f2e3bf'], life: 'crates' },
  { type: 'creperie', names: ['Crêperie Ty Avel', 'Crêperie des Remparts', 'Crêperie Kreiz Kêr'], awn: ['#a7372f', '#f4ead6'], fascia: ['#7a2a2a', '#f4ead0'], life: 'terrace' },
  { type: 'poissonnerie', names: ['Poissonnerie Kervella', 'Marée du Port', 'Poissonnerie Le Bihan'], awn: ['#2f5d7a', '#eef2f2'], fascia: ['#1f3f5a', '#eef0ea'], life: 'fish' },
  { type: 'cafe', names: ['Café du Port', 'Bar Ty Mad', 'Café des Halles'], awn: ['#2c4a3a', '#efe6cf'], fascia: ['#203b2e', '#e8d39a'], life: 'terrace' },
  { type: 'epicerie', names: ['Épicerie Morvan', 'Primeurs Kerbrat', 'Épicerie du Quai'], awn: ['#3f6b3a', '#f2ecd8'], fascia: ['#33522e', '#f0e2b0'], life: 'crates' },
  { type: 'fleuriste', names: ['Fleurs de Lande', 'Ar Bleuñv', 'Fleuriste Gwenn'], awn: ['#8a4a6a', '#f6eef0'], fascia: ['#5a3f5c', '#f4ead6'], life: 'flowers' },
  { type: 'accastillage', names: ['Accastillage Tanguy', 'Voilerie du Môle', 'Shipchandler Le Gall'], awn: ['#24344f', '#f0f0ea'], fascia: ['#24344f', '#f0e2b0'], life: 'bikes' },
  { type: 'librairie', names: ['Librairie Ar Vro', 'Presse du Boulevard', 'Bouquiniste Kerlann'], awn: ['#5a4632', '#efe6cf'], fascia: ['#3b2b22', '#e8c878'], life: 'books' },
];
export const SHOP_COUNT = SHOP_TYPES.length * 3;   // names (24)

// the atlas' layout (pixels, 1024²): fascia strips 512 × 42 (2 × 12), blade signs 128 × 96 (8 × 3), interiors 128² (8),
// a chalkboard 64 × 96
const AW = 1024, FW = 512, FH = 42, BW = 128, BH = 96, BY = 512, IW = 128, IY = BY + 3 * BH, CHX = 0, CHY = IY + IW;
const uvOf = (x, y, w, h) => [x / AW, 1 - (y + h) / AW, (x + w) / AW, 1 - y / AW];   // (u0, v0, u1, v1; canvas rows top-down)
export const fasciaUV = (k) => uvOf((k % 2) * FW, Math.floor(k / 2) * FH, FW, FH);
export const bladeUV = (k) => uvOf((k % 8) * BW, BY + Math.floor(k / 8) * BH, BW, BH);
export const interiorUV = (t) => uvOf(t * IW, IY, IW, IW);
export const chalkUV = () => uvOf(CHX, CHY, 64, 96);

let atlas = null;
/** The shop atlas (built once, on the first Breton shop mesh). */
export function shopAtlas() {
  if (atlas) return atlas;
  const c = document.createElement('canvas'); c.width = c.height = AW;
  const x = c.getContext('2d');
  x.fillStyle = '#777'; x.fillRect(0, 0, AW, AW);
  const fit = (t, size, maxW, family = "Georgia, 'Times New Roman', serif", weight = 'bold') => { let s = size; do { x.font = `${weight} ${s}px ${family}`; s -= 1; } while (x.measureText(t).width > maxW && s > 9); };
  SHOP_TYPES.forEach((T, ti) => T.names.forEach((nm, j) => {
    const k = ti * 3 + j, [bg, fg] = T.fascia;
    // the fascia: the name in serif capitals between two gold lines
    const X = (k % 2) * FW, Y = Math.floor(k / 2) * FH;
    x.fillStyle = bg; x.fillRect(X, Y, FW, FH);
    x.fillStyle = 'rgba(0,0,0,.25)'; x.fillRect(X, Y + FH - 4, FW, 4); x.fillStyle = 'rgba(255,255,255,.12)'; x.fillRect(X, Y, FW, 3);
    x.fillStyle = '#c9a54e'; x.fillRect(X + 10, Y + 6, FW - 20, 1.5); x.fillRect(X + 10, Y + FH - 8, FW - 20, 1.5);
    x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle';
    fit(nm.toUpperCase(), 26, FW - 60); x.fillText(nm.toUpperCase(), X + FW / 2, Y + FH / 2 + 1);
    // the blade sign: a board with a border, the type's emblem and the name's last word
    const bx = (k % 8) * BW, by = BY + Math.floor(k / 8) * BH;
    x.fillStyle = bg; x.fillRect(bx, by, BW, BH);
    x.strokeStyle = fg; x.lineWidth = 3; x.strokeRect(bx + 6, by + 6, BW - 12, BH - 12);
    x.fillStyle = fg; emblem(x, T.type, bx + BW / 2, by + 36, 18);
    const last = nm.split(' ').slice(-1)[0];
    fit(last, 20, BW - 22); x.fillText(last, bx + BW / 2, by + 72);
  }));
  // the interiors: the back wall of each type's shop (shelves and goods), lit warm
  SHOP_TYPES.forEach((T, ti) => interior(x, T.type, ti * IW, IY, IW));
  // the chalkboard
  x.fillStyle = '#5a4030'; x.fillRect(CHX, CHY, 64, 96); x.fillStyle = '#23292a'; x.fillRect(CHX + 4, CHY + 4, 56, 88);
  x.fillStyle = '#e8e8e0'; x.font = 'bold 11px sans-serif'; x.textAlign = 'center';
  ['MENU', 'galettes', 'crêpes', 'cidre', 'café'].forEach((t, i) => x.fillText(t, CHX + 32, CHY + 20 + i * 15));
  atlas = new THREE.CanvasTexture(c); atlas.colorSpace = THREE.SRGBColorSpace; atlas.anisotropy = 4;
  atlas.generateMipmaps = true; atlas.minFilter = THREE.LinearMipmapLinearFilter;
  return atlas;
}

function emblem(x, type, cx, cy, r) {
  x.beginPath();
  if (type === 'boulangerie') { x.ellipse(cx, cy, r * 1.2, r * .55, -.3, 0, 7); x.fill(); }
  else if (type === 'creperie') { x.arc(cx, cy, r, 0, 7); x.fill(); x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.arc(cx, cy, r * .6, 0, 7); x.fill(); x.globalCompositeOperation = 'source-over'; }
  else if (type === 'poissonnerie') { x.ellipse(cx - 3, cy, r * 1.1, r * .45, 0, 0, 7); x.fill(); x.beginPath(); x.moveTo(cx + r * .9, cy); x.lineTo(cx + r * 1.5, cy - r * .5); x.lineTo(cx + r * 1.5, cy + r * .5); x.fill(); }
  else if (type === 'cafe') { x.fillRect(cx - r * .7, cy - r * .5, r * 1.2, r); x.beginPath(); x.arc(cx + r * .55, cy, r * .3, -1.5, 1.5); x.lineWidth = 3; x.stroke(); }
  else if (type === 'epicerie') { for (const [a, b] of [[-.6, .2], [.1, .25], [.6, .1], [-.2, -.4], [.4, -.45]]) { x.beginPath(); x.arc(cx + a * r, cy + b * r, r * .32, 0, 7); x.fill(); } }
  else if (type === 'fleuriste') { for (let i = 0; i < 5; i++) { const a = i / 5 * 6.283; x.beginPath(); x.arc(cx + Math.cos(a) * r * .5, cy + Math.sin(a) * r * .5, r * .38, 0, 7); x.fill(); } }
  else if (type === 'accastillage') { x.lineWidth = 3; x.arc(cx, cy - r * .55, r * .22, 0, 7); x.stroke(); x.beginPath(); x.moveTo(cx, cy - r * .35); x.lineTo(cx, cy + r * .8); x.moveTo(cx - r * .7, cy + r * .2); x.quadraticCurveTo(cx, cy + r * 1.2, cx + r * .7, cy + r * .2); x.stroke(); }
  else { x.fillRect(cx - r, cy - r * .55, r * .9, r * 1.1); x.fillRect(cx + r * .1, cy - r * .55, r * .9, r * 1.1); }
}

function interior(x, type, X, Y, W) {
  const r = (a) => { const s = Math.sin(a * 91.7 + X * .13) * 43758.5; return s - Math.floor(s); };
  const wall = { boulangerie: '#d9b98a', creperie: '#e3d2b4', poissonnerie: '#cfdde0', cafe: '#a87d55', epicerie: '#d8c9a0', fleuriste: '#e9e1d6', accastillage: '#b9c4c9', librairie: '#8a6a4a' }[type];
  x.fillStyle = wall; x.fillRect(X, Y, W, W);
  // a warm light from above, a darker floor band
  const g = x.createLinearGradient(0, Y, 0, Y + W); g.addColorStop(0, 'rgba(255,240,200,.25)'); g.addColorStop(.75, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(40,25,15,.45)');
  x.fillStyle = g; x.fillRect(X, Y, W, W);
  const shelf = (y) => { x.fillStyle = '#5d4128'; x.fillRect(X + 4, Y + y, W - 8, 4); };
  if (type === 'boulangerie') {
    for (const y of [34, 64, 94]) { shelf(y); for (let i = 0; i < 6; i++) { x.fillStyle = ['#b9772f', '#d39a4a', '#a8652a'][i % 3]; x.beginPath(); x.ellipse(X + 14 + i * 20, Y + y - 7, 9, 6, r(i + y) - .5, 0, 7); x.fill(); } }
    x.fillStyle = '#e9dcc4'; x.fillRect(X + 10, Y + 104, W - 20, 24);   // the counter
  } else if (type === 'creperie' || type === 'cafe') {
    x.fillStyle = '#3d2a1c'; x.fillRect(X + 8, Y + 86, W - 16, 42);   // the bar
    shelf(30); for (let i = 0; i < 12; i++) { x.fillStyle = ['#2f5a3a', '#7a3a2a', '#c9b080', '#335070'][i % 4]; x.fillRect(X + 8 + i * 9.5, Y + 12, 6, 18); }
    for (let i = 0; i < 4; i++) { x.fillStyle = '#f3e7cf'; x.beginPath(); x.arc(X + 22 + i * 28, Y + 58, 7, 0, 7); x.fill(); }
    x.fillStyle = 'rgba(255,214,140,.55)'; for (const i of [0, 1, 2]) { x.beginPath(); x.arc(X + 24 + i * 40, Y + 6, 6, 0, 7); x.fill(); }
  } else if (type === 'poissonnerie') {
    x.fillStyle = '#e8f0f2'; x.fillRect(X + 4, Y + 70, W - 8, 40);   // the ice
    for (let i = 0; i < 9; i++) { x.fillStyle = ['#8fa3ad', '#b8c3c6', '#c98a6a'][i % 3]; x.beginPath(); x.ellipse(X + 14 + (i % 5) * 24, Y + 80 + Math.floor(i / 5) * 16, 10, 4, .2, 0, 7); x.fill(); }
    x.fillStyle = '#2f5d7a'; x.fillRect(X + 4, Y + 110, W - 8, 18);
    shelf(36);
  } else if (type === 'epicerie') {
    for (const y of [30, 60, 90]) { shelf(y); for (let i = 0; i < 9; i++) { x.fillStyle = ['#c0392b', '#e1a43a', '#6c8f3a', '#d9c27a', '#8a3a5a'][(i + y) % 5]; x.fillRect(X + 8 + i * 13, Y + y - 14, 9, 14); } }
    for (let i = 0; i < 4; i++) { x.fillStyle = ['#6c8f3a', '#e06a2a', '#c0392b', '#e1c43a'][i]; x.fillRect(X + 6 + i * 30, Y + 104, 26, 20); }
  } else if (type === 'fleuriste') {
    for (let i = 0; i < 40; i++) { x.fillStyle = ['#d04a6a', '#f0d04a', '#f2f2f2', '#8a4ab0', '#e06a3a', '#4a8a3a'][i % 6]; x.beginPath(); x.arc(X + 8 + r(i) * (W - 16), Y + 30 + r(i + 9) * 70, 4 + r(i + 3) * 5, 0, 7); x.fill(); }
    for (let i = 0; i < 5; i++) { x.fillStyle = '#6a6a6a'; x.fillRect(X + 8 + i * 24, Y + 100, 18, 22); }
  } else if (type === 'accastillage') {
    shelf(40); shelf(80);
    for (let i = 0; i < 5; i++) { x.strokeStyle = ['#e8d8a0', '#2f5d7a', '#c0392b'][i % 3]; x.lineWidth = 3; x.beginPath(); x.arc(X + 16 + i * 24, Y + 26, 9, 0, 7); x.stroke(); }
    for (let i = 0; i < 4; i++) { x.fillStyle = ['#e0602a', '#f2f2f2', '#e8c83a', '#2f7a5a'][i]; x.beginPath(); x.arc(X + 20 + i * 30, Y + 66, 10, 0, 7); x.fill(); }
    x.fillStyle = '#e8e2d2'; x.beginPath(); x.moveTo(X + 30, Y + 124); x.lineTo(X + 64, Y + 86); x.lineTo(X + 64, Y + 124); x.fill();
  } else {
    for (const y of [28, 56, 84, 112]) { shelf(y); for (let i = 0; i < 20; i++) { x.fillStyle = ['#7a2a2a', '#24344f', '#e0d6b8', '#2f5a3a', '#b8862f', '#3b2b22'][(i * 7 + y) % 6]; x.fillRect(X + 6 + i * 5.8, Y + y - 18 + r(i + y) * 4, 4.6, 18 - r(i + y) * 4); } }
  }
}

// -------------------------------------------------------------------------------------------------- the dressing
const h01 = (a, b) => { const x = Math.sin(a * 12.9898 + b * 78.233 + 4.1414) * 43758.5453; return x - Math.floor(x); };
const srgbU8 = (hex) => { const c = new THREE.Color(hex); return c; };

/**
 * A Breton shop's front: records its boards and windows (d.shops) and its people (d.spots), draws its awning and street
 * dressing into d. ctx: assemble.js's (R, d, gv, C, L); fs: frontSegment(R).
 */
export function bretonShop(ctx, fs) {
  const { R, d, gv, C, L } = ctx;
  if (!fs || fs.len < 3.4 || R.party?.[R.front]) return;
  const ti = Math.floor(h01(R.seed, 11) * SHOP_TYPES.length), T = SHOP_TYPES[ti], k = ti * 3 + Math.floor(h01(R.seed, 12) * 3);
  const fr = { cx: fs.p[0], cz: fs.p[1], ux: fs.t[0], uz: fs.t[1], vx: fs.n[0], vz: fs.n[1] };
  const P3 = (u, b, y) => [fs.p[0] + fs.t[0] * u + fs.n[0] * b, y, fs.p[1] + fs.t[1] * u + fs.n[1] * b];
  const bw = fs.bays.w, doorU = (Math.floor(fs.bays.n / 2) + .5) * bw;
  const shop = { p: fs.p, t: fs.t, n: fs.n, y: gv, len: fs.len, k, ti, wins: [], blade: null, chalk: null };
  // the windows: either side of the door (the shader's door bay), from the stallriser to under the fascia
  const a0 = .35, a1 = doorU - .62, b0 = doorU + .62, b1 = fs.len - .35;
  if (a1 - a0 > .9) shop.wins.push([a0, a1]);
  if (b1 - b0 > .9) shop.wins.push([b0, b1]);
  if (!shop.wins.length) return;
  // the fascia's frame and the stallriser: wood in the fascia's colour (the boards' faces are the shop mesh's)
  d.set({ code: S.WOOD, col: C(srgbU8(T.fascia[0])), win: [0, 0, 0, 0], L: 1 });
  d.box(fr, .2, fs.len - .2, 0, .1, gv + 2.42, gv + 3.22);
  for (const [u0, u1] of shop.wins) d.box(fr, u0 - .08, u1 + .08, 0, .07, gv - .1, gv + .55);   // the stallriser
  for (const u of [.2, fs.len - .2, doorU - .55, doorU + .55]) d.box(fr, u - .09, u + .09, 0, .09, gv - .1, gv + 2.5);   // the pilasters
  // the awning (half the shops, over the windows): the type's colour with the canvas' stripes in the shader's awning
  const space = L.wayDist ? L.wayDist(fs.p[0] + fs.t[0] * fs.len / 2 + fs.n[0] * .3, fs.p[1] + fs.t[1] * fs.len / 2 + fs.n[1] * .3, 8) : 3;
  if (h01(R.seed * 13.3, 2) < .55 && space > 1.6) {
    const u0 = .3, u1 = fs.len - .3, yT = gv + 2.44, yF = gv + 2.08, bo = Math.min(1.25, space - .4);
    d.set({ code: S.AWNING, col: C(srgbU8(T.awn[0])), win: [0, 0, 0, 0], L: u1 - u0 });
    const slope = [P3(u0, .1, yT), P3(u1, .1, yT), P3(u1, bo, yF), P3(u0, bo, yF)];
    if (!faceUp(slope)) slope.reverse();
    d.poly(slope, slope.map((p) => [(p[0] - slope[0][0]) * fs.t[0] + (p[2] - slope[0][2]) * fs.t[1], 0]));
    d.poly(slope.map((p) => [p[0], p[1] - .02, p[2]]).reverse(), slope.map(() => [0, 0]));
    d.poly([P3(u0, bo, yF - .22), P3(u1, bo, yF - .22), P3(u1, bo, yF), P3(u0, bo, yF)], [[0, 0], [u1 - u0, 0], [u1 - u0, .22], [0, .22]]);
  }
  // the blade sign on its iron bracket at the end away from the door
  if (h01(R.seed * 7.1, 5) < .85 && space > 1.2) {
    const u = doorU < fs.len / 2 ? fs.len - .45 : .45, y = gv + 3.45;
    d.set({ code: S.STEEL, col: C(srgbU8('#25282b')), win: [0, 0, 0, 0], L: 1 });
    d.box(fr, u - .015, u + .015, .04, .95, y + .3, y + .33); d.box(fr, u - .015, u + .015, .04, .1, y - .05, y + .33);
    shop.blade = { u, b: .55, y };
  }
  // street life by type, where the sidewalk has room (space: from the wall to the carriageway's edge)
  const spots = d.spots, at = (u, b) => ({ x: fs.p[0] + fs.t[0] * u + fs.n[0] * b, z: fs.p[1] + fs.t[1] * u + fs.n[1] * b });
  const yaw = Math.atan2(fs.n[0], fs.n[1]), inYaw = yaw + Math.PI;
  const wood = C(srgbU8('#7a5a3a')), steel = C(srgbU8('#2c2f31'));
  const crate = (u, b, col) => {
    d.set({ code: S.WOOD, col: wood, win: [0, 0, 0, 0], L: 1 }); d.box(fr, u - .3, u + .3, b - .2, b + .2, gv, gv + .28);
    d.set({ code: S.PLAIN, col: C(srgbU8(col)), win: [0, 0, 0, 0], L: 1 }); d.box(fr, u - .27, u + .27, b - .17, b + .17, gv + .28, gv + .36);
  };
  const life = T.life;
  if ((life === 'terrace') && space > 3.4) {
    // two or three tables with chairs, a parasol over one
    const n = Math.min(3, Math.floor((fs.len - 1) / 2.2));
    for (let i = 0; i < n; i++) {
      const u = .9 + i * 2.2 + .2 * h01(R.seed, 20 + i), b = Math.min(space - 1.2, 1.9);
      d.set({ code: S.STEEL, col: steel, win: [0, 0, 0, 0], L: 1 });
      d.box(fr, u - .03, u + .03, b - .03, b + .03, gv, gv + .72);                                   // the table's leg
      d.set({ code: S.WOOD, col: C(srgbU8('#e9e3d2')), win: [0, 0, 0, 0], L: 1 }); d.box(fr, u - .32, u + .32, b - .32, b + .32, gv + .72, gv + .75);
      for (const s of [-1, 1]) {
        const cu = u + s * .55;
        d.set({ code: S.WOOD, col: C(srgbU8(['#2f5d7a', '#a7372f', '#3f6b3a'][i % 3])), win: [0, 0, 0, 0], L: 1 });
        d.box(fr, cu - .2, cu + .2, b - .2, b + .2, gv + .42, gv + .46);
        d.box(fr, s > 0 ? cu + .17 : cu - .2, s > 0 ? cu + .2 : cu - .17, b - .2, b + .2, gv + .46, gv + .86);
        d.set({ code: S.STEEL, col: steel }); for (const [p, q] of [[-.17, -.17], [.17, .17], [-.17, .17], [.17, -.17]]) d.box(fr, cu + p - .015, cu + p + .015, b + q - .015, b + q + .015, gv, gv + .42);
        if (spots && h01(R.seed * 3.7, i * 2 + s) < .55) { const q = at(cu, b); spots.push({ x: q.x, z: q.z, y: gv, yaw: Math.atan2(-s * fs.t[0], -s * fs.t[1]), kind: 'sit' }); }
      }
      if (i === 0 && h01(R.seed, 31) < .7) {   // a parasol: a pole and an eight-sided canopy
        d.set({ code: S.STEEL, col: C(srgbU8('#d8d2c2')), win: [0, 0, 0, 0], L: 1 }); d.box(fr, u - .025, u + .025, b - .025, b + .025, gv + .75, gv + 2.3);
        d.set({ code: S.AWNING, col: C(srgbU8(T.awn[0])), L: 1 });
        const ring = [], R0 = 1.25; for (let q = 0; q < 8; q++) { const a = q / 8 * Math.PI * 2; ring.push(P3(u + Math.cos(a) * R0, b + Math.sin(a) * R0, gv + 2.05)); }
        const top = P3(u, b, gv + 2.45);
        for (let q = 0; q < 8; q++) { const A = ring[q], B = ring[(q + 1) % 8]; const tri = [A, B, top]; if (tri[0][1] !== undefined) d.poly(upFacing(tri), [[0, 0], [1, 0], [.5, 1]]); }
      }
    }
    shop.chalk = { u: Math.max(.3, doorU - .9), b: .5 };
  } else if (life === 'crates' || life === 'fish' || life === 'flowers') {
    if (space > 1.8) {
      const b = .45, n = Math.min(4, Math.floor((fs.len - 1.5) / .8));
      for (let i = 0; i < n; i++) {
        const u = (i < n / 2 ? .5 + i * .7 : fs.len - .5 - (n - 1 - i) * .7);
        if (Math.abs(u - doorU) < .8) continue;
        if (life === 'flowers') {
          d.set({ code: S.METAL, col: C(srgbU8('#8a9093')), win: [0, 0, 0, 0], L: 1 }); d.box(fr, u - .18, u + .18, b - .18, b + .18, gv, gv + .42);
          d.set({ code: S.LEAF, col: C(srgbU8(['#d04a6a', '#f0d04a', '#f2f2f2', '#8a4ab0', '#e06a3a'][i % 5])), L: 1 }); d.box(fr, u - .24, u + .24, b - .24, b + .24, gv + .42, gv + .72);
        } else crate(u, b, life === 'fish' ? '#dfe8ea' : ['#c0392b', '#e1a43a', '#6c8f3a', '#d9c27a'][i % 4]);
      }
      if (life === 'fish' && spots && h01(R.seed, 41) < .7) { const q = at(.9, 1.3); spots.push({ x: q.x, z: q.z, y: gv, yaw: inYaw, kind: 'stand' }); }
      shop.chalk = h01(R.seed, 42) < .5 ? { u: doorU + (doorU < fs.len / 2 ? 1 : -1), b: .55 } : null;
    }
  } else if (life === 'bikes' && space > 1.6) {
    for (let i = 0; i < 2; i++) bike(d, fr, C, fs.len - .8 - i * .7, .35, gv, i);
  } else if (life === 'books' && space > 1.6) {
    d.set({ code: S.WOOD, col: wood, win: [0, 0, 0, 0], L: 1 }); d.box(fr, .4, 1.4, .3, .75, gv, gv + .8);
    d.set({ code: S.PLAIN, col: C(srgbU8('#e2d8c0')), L: 1 }); d.box(fr, .45, 1.35, .35, .7, gv + .8, gv + .86);
  }
  // someone looking in the window (a third of the shops)
  if (spots && space > 1.4 && h01(R.seed, 51) < .33) { const [u0, u1] = shop.wins[0], q = at((u0 + u1) / 2, .55); spots.push({ x: q.x, z: q.z, y: gv, yaw: inYaw, kind: 'stand' }); }
  // a bike leaning on the wall here and there
  if (life !== 'bikes' && space > 1.6 && h01(R.seed, 61) < .25) bike(d, fr, C, doorU < fs.len / 2 ? fs.len - .7 : .7, .32, gv, 0);
  if (shop.chalk) {   // the chalkboard's A-frame legs (its face is the shop mesh's)
    d.set({ code: S.WOOD, col: C(srgbU8('#5a4030')), win: [0, 0, 0, 0], L: 1 });
    const { u, b } = shop.chalk; d.box(fr, u - .3, u - .27, b - .2, b + .2, gv, gv + .9); d.box(fr, u + .27, u + .3, b - .2, b + .2, gv, gv + .9);
  }
  d.shops?.push(shop);
}

/** A bicycle leaning on the wall: two wheels (thin rings of boxes), a frame. */
function bike(d, fr, C, u, b, gv, i) {
  d.set({ code: S.STEEL, col: C(srgbU8('#1d1f21')), win: [0, 0, 0, 0], L: 1 });
  for (const w of [-.52, .52]) for (let q = 0; q < 10; q++) {
    const a = q / 10 * Math.PI * 2, a2 = (q + 1) / 10 * Math.PI * 2, r = .33;
    const p0 = u + w + Math.cos(a) * r, p1 = u + w + Math.cos(a2) * r, y0 = gv + .34 + Math.sin(a) * r, y1 = gv + .34 + Math.sin(a2) * r;
    d.box(fr, Math.min(p0, p1) - .015, Math.max(p0, p1) + .015, b - .015, b + .015, Math.min(y0, y1) - .01, Math.max(y0, y1) + .01);
  }
  d.set({ code: S.STEEL, col: C(srgbU8(['#a7372f', '#2f5d7a', '#3f6b3a'][i % 3])) });
  d.box(fr, u - .5, u + .5, b - .02, b + .02, gv + .62, gv + .66);   // the top tube
  d.box(fr, u - .1, u - .06, b - .02, b + .02, gv + .34, gv + .66);  // the seat tube
  d.box(fr, u + .46, u + .5, b - .02, b + .02, gv + .34, gv + .9);   // the head tube and bars
  d.box(fr, u + .4, u + .56, b - .2, b + .2, gv + .88, gv + .92);
  d.box(fr, u - .2, u, b - .06, b + .06, gv + .72, gv + .76);        // the saddle
}

/** Does polygon P (points [x, y, z]) face up (its Newell normal's y > 0)? */
const faceUp = (P) => { let ny = 0; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; ny += (p[2] - q[2]) * (p[0] + q[0]); } return ny > 0; };
const upFacing = (tri) => (faceUp(tri) ? tri : [tri[0], tri[2], tri[1]]);

// -------------------------------------------------------------------------------------------------- the mesh
const SHOP_GLSL_V = /* glsl */`
attribute vec4 aShop; attribute vec3 aTan; attribute vec4 aCell;
varying vec4 vShop; varying vec3 vTanV; varying vec4 vCell; varying vec2 vLoc;
vec2 uv2Loc(vec4 s, vec2 u) { return s.x > .5 ? vec2(s.y, s.z) : vec2(0.); }`;
const SHOP_GLSL_F = /* glsl */`
varying vec4 vShop; varying vec3 vTanV; varying vec4 vCell; varying vec2 vLoc;
uniform float uShopNight;
// the room behind the glass: (rgb, hit) along the view ray from the window's point loc (m), W × H, D deep
vec3 bfRoom(vec2 loc, vec2 WH, float D, vec3 V, vec4 cell) {
  vec3 d = -V;                                   // (into the room: d.z < 0)
  float tz = D / max(-d.z, 1e-3);
  float tx = d.x > 0. ? (WH.x - loc.x) / max(d.x, 1e-4) : loc.x / max(-d.x, 1e-4);
  float ty = d.y > 0. ? (WH.y - loc.y) / max(d.y, 1e-4) : loc.y / max(-d.y, 1e-4);
  float t = min(tz, min(tx, ty));
  vec3 h = vec3(loc, 0.) + d * t;
  vec2 uvB = vec2(clamp(h.x / WH.x, .02, .98), clamp(h.y / WH.y, .02, .98));
  vec3 back = textureLod(map, cell.xy + uvB * cell.zw, 1.).rgb;   // (an explicit level: no gradient inside the branch — Windows' shader compiler)
  float depth = clamp(-h.z / D, 0., 1.);
  if (t == tz) return back;
  if (t == ty && d.y < 0.) return mix(vec3(.18, .12, .08), back * .5, .3) * (.6 + .4 * depth);   // the floor
  if (t == ty) return back * .55 + vec3(.06, .05, .04);                                             // the ceiling
  return back * mix(.75, .45, depth);                                                               // a side wall
}`;

let mat = null;
/** The shop mesh's material: the atlas, the window rooms (aShop.x 1). night: { value } (0–1). */
export function shopMaterial(night) {
  if (mat) return mat;
  mat = new THREE.MeshStandardMaterial({ map: shopAtlas(), roughness: .72, metalness: 0 });
  const uN = night || { value: 0 };
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uShopNight = uN;
    sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${SHOP_GLSL_V}`)
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
vShop = aShop; vCell = aCell; vLoc = uv2Loc(aShop, uv);
vTanV = normalize((modelViewMatrix * vec4(aTan, 0.)).xyz);`);
    sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <map_pars_fragment>'), `#include <map_pars_fragment>\n${SHOP_GLSL_F}`)
      .replace(anchor('#include <map_fragment>'), `#include <map_fragment>
vec3 bfShopGlow = vec3(0.);
if (vShop.x > .5) {
  // a display window: the room through the glass, its bars, the sky's sheen
  vec3 N = normalize(vNormal), T = normalize(vTanV), B = normalize(cross(N, T));
  vec3 Vv = normalize(vViewPosition);
  vec3 V = vec3(dot(Vv, T), dot(Vv, B), dot(Vv, N));
  vec2 WH = vec2(vShop.w, 1.85);
  vec3 room = bfRoom(vLoc, WH, 1.4, V, vCell);
  float pane = WH.x / max(floor(WH.x / .9 + .5), 1.);
  float bar = max(step(abs(vLoc.y - 1.45), .025), step(abs(fract(vLoc.x / pane + .5) - .5) * pane, .018) * step(1.45, vLoc.y));
  float edge = 1. - step(.035, min(min(vLoc.x, WH.x - vLoc.x), min(vLoc.y, WH.y - vLoc.y)));
  float fres = .06 + .5 * pow(1. - abs(V.z), 4.);
  vec3 sheen = vec3(.62, .7, .78) * (.35 + .4 * smoothstep(.2, 1.85, vLoc.y));
  diffuseColor.rgb = mix(vec3(.02), vec3(.13, .12, .11), max(bar, edge));
  bfShopGlow = (1. - max(bar, edge)) * (room * (.42 + 1.1 * uShopNight) * (1. - fres) + sheen * fres * (1. - uShopNight * .7));
}`)
      .replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance += bfShopGlow;');
  };
  mat.customProgramCacheKey = () => 'bf-breton-shops-3';
  return mat;
}

/** One mesh for a tile's Breton shops (their fascia boards, blade signs, chalkboards and display windows), or null. */
export function makeShopMesh(list, name, night) {
  if (!list.length) return null;
  const P = [], N = [], U = [], I = [], SH = [], TA = [], CE = [];
  const quad = (pts, nrm, tan, uvs, shop = [0, 0, 0, 0], cell = [0, 0, 0, 0]) => {
    const b = P.length / 3;
    for (let q = 0; q < 4; q++) { P.push(...pts[q]); N.push(...nrm); TA.push(...tan); U.push(...uvs[q]); SH.push(...shop); CE.push(...cell); }
    I.push(b, b + 1, b + 2, b, b + 2, b + 3);
  };
  for (const s of list) {
    const [px, pz] = s.p, [tx, tz] = s.t, [nx, nz] = s.n, y = s.y;
    const at = (u, b, yy) => [px + tx * u + nx * b, yy, pz + tz * u + nz * b];
    const nrm = [nx, 0, nz], tan = [tx, 0, tz];
    // the fascia board (its face 11 cm out: in front of the frame's box)
    const [f0, g0, f1, g1] = fasciaUV(s.k);
    quad([at(.28, .105, y + 2.6), at(s.len - .28, .105, y + 2.6), at(s.len - .28, .105, y + 3.14), at(.28, .105, y + 3.14)], nrm, tan, [[f0, g0], [f1, g0], [f1, g1], [f0, g1]]);
    // the display windows: the glass 2 cm out from the wall, from the stallriser to under the fascia
    const [i0, j0, i1, j1] = interiorUV(s.ti);
    for (const [u0, u1] of s.wins) {
      const W = u1 - u0, y0 = y + .56, y1 = y + .56 + 1.85;
      quad([at(u0, .025, y0), at(u1, .025, y0), at(u1, .025, y1), at(u0, .025, y1)], nrm, tan, [[0, 0], [W, 0], [W, 1.85], [0, 1.85]], [1, 0, 0, W], [i0, j0, i1 - i0, j1 - j0]);
    }
    // the blade sign: both faces, along the street
    if (s.blade) {
      const [b0, c0, b1, c1] = bladeUV(s.k), { u, b: bb, y: yb } = s.blade, hw = .3, hh = .22, o = .02;
      for (const side of [1, -1]) {
        const ox = tx * o * side, oz = tz * o * side, c = at(u, bb, yb);
        const L = (a, h) => [c[0] + nx * a * side + ox, yb + h, c[2] + nz * a * side + oz];
        quad([L(-hw, -hh), L(hw, -hh), L(hw, hh), L(-hw, hh)], [tx * side, 0, tz * side], [nx * side, 0, nz * side], [[b0, c0], [b1, c0], [b1, c1], [b0, c1]]);
      }
    }
    // the chalkboard: its face toward the street, leaning a little
    if (s.chalk) {
      const [k0, l0, k1, l1] = chalkUV(), { u, b } = s.chalk;
      quad([at(u - .27, b + .12, y + .05), at(u + .27, b + .12, y + .05), at(u + .27, b - .08, y + .9), at(u - .27, b - .08, y + .9)], [nx * .97, .23, nz * .97], tan, [[k0, l0], [k1, l0], [k1, l1], [k0, l1]]);
    }
  }
  // (the window quads' uv carry their local metres: vLoc is set from aShop's y, z — written per vertex below)
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  // per vertex: the window's local metres in aShop.yz (from its uv), the width in .w
  for (let v = 0; v < SH.length / 4; v++) if (SH[v * 4] > .5) { SH[v * 4 + 1] = U[v * 2]; SH[v * 4 + 2] = U[v * 2 + 1]; }
  g.setAttribute('aShop', new THREE.Float32BufferAttribute(SH, 4));
  g.setAttribute('aTan', new THREE.Float32BufferAttribute(TA, 3));
  g.setAttribute('aCell', new THREE.Float32BufferAttribute(CE, 4));
  g.setIndex(I); g.computeBoundingBox(); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, shopMaterial(night));
  m.name = name; m.castShadow = false; m.receiveShadow = true; m.userData.bake = false; m.userData.box = g.boundingBox; m.userData.reach = 220;
  return m;
}
