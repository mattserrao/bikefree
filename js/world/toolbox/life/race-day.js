// Race day: the road as it is when the Tour comes through — closed to traffic and lined with people. Crowds by
// stretch (thin in the valleys, groups in the villages, a wall on the final climb, an orange crowd at Dutch Corner),
// flags, camper vans, tents and parked cars on the flat verges, metal crowd barriers, polka-dot summit banners,
// kilometre-to-go banners, the red flame at 1 km, the finish gantry and a TV helicopter. Generic colours and
// slogans only — no sponsors, no trademarks.
//
// Cheap by construction: everything is static and merged or instanced per stretch of road (one draw per kind per
// stretch, hidden past a reach); the cheering, the flags and the rotor move in the shaders. The crowd (race-day
// crowds plan, 27 Nov): nothing per person is built at load — the road's 25 m buckets make their people from their
// own seed as the camera nears; within the pool's reach they are impostor cards from an atlas photographed from the
// figures kit at load (one draw, no shadow cast; life/figures/impostors.js, life/crowd-pool.js), the nearest few
// (Balanced 40, within 12 m) are 3D figures, beyond the reach crowd cards (a strip of heads and shirts drawn by the
// shader) over a soft contact shadow on the ground; the people in the camps' chairs are cards too. Portable: a scene's "raceDay" block.
//
//   "raceDay": {
//     "crowd": [ { "fromM": 111600, "toM": 126900, "perM": 0.9, "rows": 3, "orange": 0.15 },
//                { "fromM": 120600, "toM": 121000, "perM": 1.4, "rows": 4, "orange": 0.85, "name": "Dutch Corner" } ],
//     "camps": [ { "fromM": 112000, "toM": 125000, "perKm": 30 } ],
//     "barriers": [ { "fromM": 123900, "toM": 127000 } ],
//     "kom": [ { "atM": 4800, "title": "Col Bayard" } ],
//     "kmToGo": [10, 5, 4, 3, 2], "flammeRouge": true, "finishM": 126960, "helicopter": true
//   }
import { boardAtlas, countryOf } from './race-boards.js';
import { dressFor } from './regional-dress.js';
import * as THREE from '../../../../vendor/three.js';
import { releaseAfterUpload } from '../core/release.js';   // [alp memory]
import { randomSequence } from '../core/random.js';
import { MeshBuilder } from '../core/mesh-builder.js';
import { roadPaint } from '../effects/road-paint.js';   // [km18, 12 Dec] the sprayed look for a race day's road paint
import { Builder, M, box, cyl, cone } from '../core/model-builder.js';
import { Crowd, CLIP, FIT, randomLook, clipRate, PALETTES , season } from './figures/people.js';
import { inView } from '../core/in-view.js';
import { bakeCrowdAtlas, POSE_OF } from './figures/impostors.js';   // [27 Nov] the crowd as impostor cards
import { easeToCard, EASE, SWAP_M, PERSON_GLSL, STRIP } from './figures/person-light.js';
import { CrowdPool, STRIDE, writePerson } from './crowd-pool.js';
import { staticVehicle, appendToBuilder, PAINTS } from './figures/vehicles.js';
import { staticCar } from './figures/cars.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';   // [review 27 Nov] the shared sin-free hash
import { anchor } from '../core/shader-patch.js';   // [review 27 Nov] T8: a missing shader anchor throws

const ROAD_HALF = 3.5;
const BUCKET_M = 25;          // [27 Nov] the road's crowd buckets: each one's people come from its own seed, when the camera nears
const BUCKET_CACHE = 900;     // buckets kept made (the rest are made again, the same, when you come back)
const CARD_MERGE_M = 5000;    // crowd cards and contact shadows merged per 5 km
const CARD_CHUNK_M = 2000;    // camps and barriers per 2 km
const MOODS = [[CLIP.idle, CLIP.look, CLIP.photo, CLIP.idle], [CLIP.cheer, CLIP.cheer, CLIP.wave], [CLIP.clap]];
const CAMP_KIND = { camper: .2, tent: .55, car: .8, parasol: .95 };   // a camp's kind draw (see the camps below)
const ORANGE = ['#ff7a00', '#ff8c1a', '#f26a00', '#ffa033'];
// generic flags: [stripes direction, colours] (national tricolours and plain fan flags)
const FLAGS = [['v', '#0055a4', '#ffffff', '#ef4135'], ['h', '#ae1c28', '#ffffff', '#21468b'], ['v', '#000000', '#fdda24', '#ef3340'], ['d', '#c8102e', '#ffffff'],
  ['h', '#ffffff', '#005da4', '#ed1c24'], ['h', '#fcd116', '#003893', '#ce1126'], ['h', '#ff7a00', '#ff7a00', '#ff7a00'], ['h', '#d52b1e', '#ffffff', '#d52b1e'],
  ['c', '#d50000', '#009b3a', '#ffffff'], ['h', '#ffffff', '#d52b1e', '#ffffff']];
// ([osnabrueck] a scene's own palette: config.flags, the same [direction, colours…] entries; the default above otherwise)

export function flagAtlas(flags = FLAGS) {
  flags = flags.filter(Array.isArray); if (!flags.length) flags = FLAGS;   // ([visual review, 21 Dec] a stray entry (Glockner's German labels) failed the whole ground build)
  const c = document.createElement('canvas'); c.width = 64 * flags.length; c.height = 48;
  const ctx = c.getContext('2d');
  flags.forEach(([dir, ...cols], i) => {
    const x = i * 64;
    if (dir === 'v') cols.forEach((col, k) => { ctx.fillStyle = col; ctx.fillRect(x + k * 64 / cols.length, 0, 64 / cols.length + 1, 48); });
    else if (dir === 'h' || dir === 'ns' || dir === 'os') cols.forEach((col, k) => { ctx.fillStyle = col; ctx.fillRect(x, k * 48 / cols.length, 64, 48 / cols.length + 1); });
    // ([ascenso polish, 12 Dec] 'co': Colombia — yellow over blue over red, 2:1:1; 'cali': Santiago de Cali — blue, red, white,
    //  red, green, the red stripes a third of the others)
    // [patagonia, 18 Dec] 'cl': Chile, white over red, the white star on its blue square; 'ar': Argentina, sky blue, white, sky blue, the Sun of May
    // [fans and animation, 30 Dec 2026] 'eg': Egypt, red, white and black, the golden eagle on the white
    else if (dir === 'eg') { cols.forEach((col, k) => { ctx.fillStyle = col; ctx.fillRect(x, k * 16, 64, 16.5); }); ctx.fillStyle = '#c09300'; ctx.beginPath(); ctx.moveTo(x + 32, 17.5); ctx.lineTo(x + 34, 20); ctx.lineTo(x + 38, 18.5); ctx.lineTo(x + 37, 27); ctx.lineTo(x + 34, 28); ctx.lineTo(x + 36, 30.5); ctx.lineTo(x + 28, 30.5); ctx.lineTo(x + 30, 28); ctx.lineTo(x + 27, 27); ctx.lineTo(x + 26, 18.5); ctx.lineTo(x + 30, 20); ctx.closePath(); ctx.fill(); }
    else if (dir === 'us') { for (let k = 0; k < 13; k++) { ctx.fillStyle = k % 2 ? '#ffffff' : '#b22234'; ctx.fillRect(x, k * 48 / 13, 64, 48 / 13 + .5); } ctx.fillStyle = '#3c3b6e'; ctx.fillRect(x, 0, 27, 48 * 7 / 13); ctx.fillStyle = '#ffffff'; for (let j = 0; j < 4; j++) for (let i = 0; i < 5; i++) ctx.fillRect(x + 3 + i * 5, 3.4 + j * 6, 1.8, 1.8); }   // [central park] the stars and stripes
    else if (dir === 'cl') { ctx.fillStyle = '#ffffff'; ctx.fillRect(x, 0, 64, 24); ctx.fillStyle = '#d52b1e'; ctx.fillRect(x, 24, 64, 24); ctx.fillStyle = '#0039a6'; ctx.fillRect(x, 0, 24, 24); ctx.fillStyle = '#ffffff'; ctx.beginPath(); for (let q = 0; q < 10; q++) { const a = q * Math.PI / 5 - Math.PI / 2, s = q % 2 ? 3 : 7.6; ctx.lineTo(x + 12 + Math.cos(a) * s, 12.6 + Math.sin(a) * s); } ctx.fill(); }
    else if (dir === 'ar') { ctx.fillStyle = '#75aadb'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#ffffff'; ctx.fillRect(x, 16, 64, 16); ctx.fillStyle = '#f2b21c'; ctx.beginPath(); for (let q = 0; q < 32; q++) { const a = q * Math.PI / 16, s = q % 2 ? 4.2 : 7; ctx.lineTo(x + 32 + Math.cos(a) * s, 24 + Math.sin(a) * s); } ctx.fill(); }
    // [route QC, 21 Dec] 'im': the Isle of Man — red, the three legs (white, bent at the knee, gold feet) turning round the middle
    else if (dir === 'im') { ctx.fillStyle = '#cf142b'; ctx.fillRect(x, 0, 64, 48); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; for (let q = 0; q < 3; q++) { const a = q * 2 * Math.PI / 3 - Math.PI / 2, P = (r, t) => [x + 32 + Math.cos(a + t) * r, 24 + Math.sin(a + t) * r], [kx, ky] = P(9, .25), [fx, fy] = P(13, 1.25); ctx.strokeStyle = '#f4f2ea'; ctx.lineWidth = 3.4; ctx.beginPath(); ctx.moveTo(x + 32, 24); ctx.lineTo(kx, ky); ctx.lineTo(fx, fy); ctx.stroke(); ctx.strokeStyle = '#e8b42a'; ctx.lineWidth = 2.6; ctx.beginPath(); ctx.moveTo(fx, fy); const [tx, ty] = P(13.4, 1.55); ctx.lineTo(tx, ty); ctx.stroke(); } }
    else if (dir === 'co') { ctx.fillStyle = '#fcd116'; ctx.fillRect(x, 0, 64, 24); ctx.fillStyle = '#003893'; ctx.fillRect(x, 24, 64, 12); ctx.fillStyle = '#ce1126'; ctx.fillRect(x, 36, 64, 12); }
    // [icefields treatment] 'ca': Canada, red, white, red, with its maple leaf
    else if (dir === 'ca') { ctx.fillStyle = '#ffffff'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#d80621'; ctx.fillRect(x, 0, 15, 48); ctx.fillRect(x + 49, 0, 15, 48); const L = [[0, -1], [.155, -.70], [.335, -.79], [.245, -.33], [.49, -.58], [.55, -.44], [.83, -.50], [.735, -.23], [.87, -.16], [.42, .22], [.47, .37], [.045, .30], [.06, .80]]; ctx.beginPath(); for (const [u, v] of [...L, ...[...L].reverse().map(([u, v]) => [-u, v])]) ctx.lineTo(x + 32 + u * 17.5, 25 + v * 19); ctx.fill(); }
    // [new regions 2] 'lk': Sri Lanka; 'me': Montenegro (drawn as in js/app/flags.js, 30 × 20)
    else if (dir === 'lk' || dir === 'me') { ctx.save(); ctx.translate(x, 0); ctx.scale(64 / 30, 48 / 20); for (const [col, ...r] of dir === 'lk' ? [['#ffbe29', 0, 0, 30, 20], ['#00534e', 1.2, 1.2, 4, 17.6], ['#eb7400', 5.2, 1.2, 4, 17.6], ['#8d153a', 10.6, 1.2, 18.2, 17.6]] : [['#d3ae3b', 0, 0, 30, 20], ['#c40308', 1, 1, 28, 18]]) { ctx.fillStyle = col; ctx.fillRect(...r); } ctx.fillStyle = dir === 'lk' ? '#ffbe29' : '#d3ae3b'; ctx.fill(new Path2D(dir === 'lk' ? 'M14 14.8V9.4l1.8-1.8h5.4l1.6-2 1.6 1v3.6l-1.4 1.2v3.4h-1.4V12h-4.2v2.8zM23.8 5.2V3.8h.7v9h-.7z' : 'M15 5.4l1.2 1.4 1.4-1-.3 2 4-2.2-1.2 5.6-2.4 1.4.8 2.4-2.2-.8L15 16l-1.3-1.8-2.2.8.8-2.4-2.4-1.4-1.2-5.6 4 2.2-.3-2 1.4 1z')); if (dir === 'me') { ctx.fillStyle = '#1d5e91'; ctx.fillRect(13.9, 8.6, 2.2, 2.8); } ctx.restore(); }
    else if (dir === 'cali') { [['#1b2a7a', 0, 13.1], ['#c8102e', 13.1, 4.4], ['#ffffff', 17.5, 13.1], ['#c8102e', 30.6, 4.4], ['#0a7a3c', 35, 13]].forEach(([col, y0, h]) => { ctx.fillStyle = col; ctx.fillRect(x, y0, 64, h + .5); }); }
    else if (dir === 'valle') { ctx.fillStyle = '#c9ccd0'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#6cb4e4'; ctx.fillRect(x + 2, 2, 60, 22); ctx.fillStyle = '#ffffff'; ctx.fillRect(x + 2, 24, 60, 22); }   // (Valle del Cauca: celeste over white, a silver edge; ordinance 146, 1960)
    // [new regions 2, 22 Dec 2026] 'pk': Pakistan, white at the hoist, green, the crescent and star; 'kg': Kyrgyzstan, the gold sun on red (its forty rays as one ring)
    else if (dir === 'pk') { ctx.fillStyle = '#ffffff'; ctx.fillRect(x, 0, 16, 48); ctx.fillStyle = '#115740'; ctx.fillRect(x + 16, 0, 48, 48); ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(x + 39, 25, 12, 0, 6.3); ctx.fill(); ctx.fillStyle = '#115740'; ctx.beginPath(); ctx.arc(x + 42.5, 21.5, 11, 0, 6.3); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.beginPath(); for (let q = 0; q < 10; q++) { const a = q * Math.PI / 5 - .5, s = q % 2 ? 1.8 : 4.6; ctx.lineTo(x + 47 + Math.cos(a) * s, 16.5 + Math.sin(a) * s); } ctx.fill(); }
    else if (dir === 'kg') { ctx.fillStyle = '#e3202b'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#ffd21f'; ctx.beginPath(); for (let q = 0; q < 40; q++) { const a = q * Math.PI / 20, s = q % 2 ? 9.5 : 15; ctx.lineTo(x + 32 + Math.cos(a) * s, 24 + Math.sin(a) * s); } ctx.fill(); ctx.fillStyle = '#e3202b'; ctx.beginPath(); ctx.arc(x + 32, 24, 8, 0, 6.3); ctx.fill(); ctx.fillStyle = '#ffd21f'; ctx.beginPath(); ctx.arc(x + 32, 24, 6.6, 0, 6.3); ctx.fill(); }
    else if (dir === 'jp') { ctx.fillStyle = '#f7f6f2'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#bc002d'; ctx.beginPath(); ctx.arc(x + 32, 24, 13.5, 0, 6.3); ctx.fill(); }   // ([japan])
    else if (dir === 'ch') { ctx.fillStyle = '#d8232a'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#ffffff'; ctx.fillRect(x + 27, 8, 10, 32); ctx.fillRect(x + 16, 19, 32, 10); }   // ([alps])
    else if (dir === 'ma') {   // ([morocco] red, the green star drawn as one line)
      ctx.fillStyle = '#c1272d'; ctx.fillRect(x, 0, 64, 48); ctx.strokeStyle = '#0f6b3c'; ctx.lineWidth = 2.6; ctx.beginPath(); for (let q = 0; q < 6; q++) { const a = q * 2 * Math.PI * 2 / 5 - Math.PI / 2; ctx.lineTo(x + 32 + Math.cos(a) * 13, 25 + Math.sin(a) * 13); } ctx.stroke();
    }
    else if (dir === 'ae') { ['#00732f', '#f7f6f2', '#1a1a1a'].forEach((c, k) => { ctx.fillStyle = c; ctx.fillRect(x, k * 16, 64, 16); }); ctx.fillStyle = '#d0202a'; ctx.fillRect(x, 0, 16, 48); }   // (the Emirates)
    else if (dir === 'au') {   // ([australia] blue, the canton's crosses, the big seven-pointed star and the Southern Cross)
      const star = (u, v, r, n) => { ctx.beginPath(); for (let q = 0; q < n * 2; q++) { const a = q * Math.PI / n - Math.PI / 2, s = q % 2 ? r * .46 : r; ctx.lineTo(x + u + Math.cos(a) * s, v + Math.sin(a) * s); } ctx.fill(); }, ln = (c, w, ...p) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); p.forEach(([a, b, d, e]) => { ctx.moveTo(x + a, b); ctx.lineTo(x + d, e); }); ctx.stroke(); };
      ctx.save(); ctx.beginPath(); ctx.rect(x, 0, 64, 48); ctx.clip(); ctx.fillStyle = '#12246a'; ctx.fillRect(x, 0, 64, 48); ctx.save(); ctx.beginPath(); ctx.rect(x, 0, 32, 24); ctx.clip(); const D = [[0, 0, 32, 24], [32, 0, 0, 24]], P = [[16, 0, 16, 24], [0, 12, 32, 12]];
      ln('#ffffff', 5, ...D); ln('#c8102e', 2, ...D); ln('#ffffff', 8, ...P); ln('#c8102e', 4.5, ...P); ctx.restore(); ctx.fillStyle = '#ffffff'; star(16, 36, 7, 7); [[48, 9], [41, 20], [55, 17.5], [48, 39]].forEach(([a, b]) => star(a, b, 3.4, 7)); star(51.5, 26, 2, 5); ctx.restore();
    }
    else if (dir === 'za') {   // ([south africa] red over blue, the green Y edged white and gold, black at the hoist)
      const tri = (w, c) => { ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(x, 24 - w); ctx.lineTo(x + w * 1.15, 24); ctx.lineTo(x, 24 + w); ctx.fill(); }, y = (w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x - 6, -6); ctx.lineTo(x + 27, 24); ctx.lineTo(x - 6, 54); ctx.moveTo(x + 27, 24); ctx.lineTo(x + 70, 24); ctx.stroke(); };
      ctx.save(); ctx.beginPath(); ctx.rect(x, 0, 64, 48); ctx.clip(); ctx.fillStyle = '#d23a28'; ctx.fillRect(x, 0, 64, 24); ctx.fillStyle = '#2a3f94'; ctx.fillRect(x, 24, 64, 24); y(17, '#ffffff'); tri(22, '#f2b92e'); y(10, '#1f7a4c'); tri(14, '#f2b92e'); tri(11, '#26241f'); ctx.restore();
    }
    else if (dir === 'vn') {   // ([new regions] red, the yellow star)
      ctx.fillStyle = '#da251d'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#ffff00'; ctx.beginPath(); for (let q = 0; q < 10; q++) { const a = q * Math.PI / 5 - Math.PI / 2, s = q % 2 ? 5.6 : 14.5; ctx.lineTo(x + 32 + Math.cos(a) * s, 25 + Math.sin(a) * s); } ctx.fill();
    }
    else if (dir === 'is') { ctx.fillStyle = '#02529c'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#ffffff'; ctx.fillRect(x + 17, 0, 12, 48); ctx.fillRect(x, 18, 64, 12); ctx.fillStyle = '#dc1e35'; ctx.fillRect(x + 20, 0, 6, 48); ctx.fillRect(x, 21, 64, 6); }
    else if (dir === 'br') { ctx.fillStyle = '#009739'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#fedd00'; ctx.beginPath(); ctx.moveTo(x + 32, 5); ctx.lineTo(x + 58, 24); ctx.lineTo(x + 32, 43); ctx.lineTo(x + 6, 24); ctx.fill(); ctx.fillStyle = '#012169'; ctx.beginPath(); ctx.arc(x + 32, 24, 10.5, 0, 6.3); ctx.fill(); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x + 22, 21.5); ctx.quadraticCurveTo(x + 33, 19.5, x + 42, 26.5); ctx.stroke(); }
    else if (dir === 'ke') { ctx.fillStyle = '#ffffff'; ctx.fillRect(x, 0, 64, 48); [['#1a1a1a', 0], ['#bb0000', 17], ['#006600', 34]].forEach(([c, y]) => { ctx.fillStyle = c; ctx.fillRect(x, y, 64, 14); }); ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(x + 32, 24, 8, 16.5, 0, 0, 6.3); ctx.fill(); ctx.fillStyle = '#bb0000'; ctx.beginPath(); ctx.ellipse(x + 32, 24, 6.2, 14.8, 0, 0, 6.3); ctx.fill(); }
    else if (dir === 'gb') {
      const ln = (c, w, ...p) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); p.forEach(([a, b, d, e]) => { ctx.moveTo(x + a, b); ctx.lineTo(x + d, e); }); ctx.stroke(); }, D = [[0, 0, 64, 48], [64, 0, 0, 48]], P = [[32, 0, 32, 48], [0, 24, 64, 24]];
      ctx.save(); ctx.beginPath(); ctx.rect(x, 0, 64, 48); ctx.clip(); ctx.fillStyle = '#012169'; ctx.fillRect(x, 0, 64, 48); ln('#ffffff', 9, ...D); ln('#c8102e', 3.4, ...D); ln('#ffffff', 15, ...P); ln('#c8102e', 9, ...P); ctx.restore();
    }
    else if (dir === 'no') { ctx.fillStyle = '#ba0c2f'; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = '#ffffff'; ctx.fillRect(x + 17, 0, 12, 48); ctx.fillRect(x, 18, 64, 12); ctx.fillStyle = '#00205b'; ctx.fillRect(x + 20, 0, 6, 48); ctx.fillRect(x, 21, 64, 6); }   // ([norway])
    else if (dir === 'fern') {   // ([new zealand] a silver fern on black)
      ctx.fillStyle = '#17191b'; ctx.fillRect(x, 0, 64, 48); ctx.strokeStyle = '#eef0f0'; ctx.lineCap = 'round';
      for (let k = 0; k < 11; k++) { const t = k / 11, px = x + 10 + t * 44, py = 41 - 34 * t ** .85, l = 15 * (1 - t) ** .7 + 2; ctx.lineWidth = 2.6 - t * 1.2; for (const a of [-1.7, .28]) { ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); ctx.stroke(); } }
    }
    else if (dir === 'nz') {   // (New Zealand: the union flag in the canton, four red stars edged white)
      ctx.fillStyle = '#012169'; ctx.fillRect(x, 0, 64, 48); const U = (c, w, p) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); p.forEach(([a, b, d, e]) => { ctx.moveTo(x + a, b); ctx.lineTo(x + d, e); }); ctx.stroke(); };
      ctx.save(); ctx.beginPath(); ctx.rect(x, 0, 32, 24); ctx.clip(); U('#fff', 5, [[0, 0, 32, 24], [32, 0, 0, 24]]); U('#c8102e', 1.8, [[0, 0, 32, 24], [32, 0, 0, 24]]); U('#fff', 8, [[16, 0, 16, 24], [0, 12, 32, 12]]); U('#c8102e', 4.6, [[16, 0, 16, 24], [0, 12, 32, 12]]); ctx.restore();
      for (const [sx, sy, r] of [[48, 9, 3.6], [41, 20, 3.4], [55, 18, 3.2], [48, 38, 4.2]]) for (const [c, q] of [['#fff', r * 1.45], ['#c8102e', r]]) { ctx.fillStyle = c; ctx.beginPath(); for (let k = 0; k < 10; k++) { const a = k * Math.PI / 5 - Math.PI / 2, z = k % 2 ? q * .42 : q; ctx[k ? 'lineTo' : 'moveTo'](x + sx + Math.cos(a) * z, sy + Math.sin(a) * z); } ctx.fill(); }
    }
    else if (dir === 'gr') { for (let k = 0; k < 9; k++) { ctx.fillStyle = k % 2 ? '#f7f7f4' : '#1a5fb4'; ctx.fillRect(x, k * 48 / 9, 64, 48 / 9 + .5); } ctx.fillStyle = '#1a5fb4'; ctx.fillRect(x, 0, 26.7, 26.7); ctx.fillStyle = '#f7f7f4'; ctx.fillRect(x + 10.7, 0, 5.3, 26.7); ctx.fillRect(x, 10.7, 26.7, 5.3); }   // ([greece])
    else if (dir === 'd') { ctx.fillStyle = cols[0]; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = cols[1]; ctx.fillRect(x + 20, 0, 8, 48); ctx.fillRect(x, 20, 64, 8); }
    else { ctx.fillStyle = cols[2]; ctx.fillRect(x, 0, 64, 48); ctx.fillStyle = cols[0]; ctx.fillRect(x, 0, 64, 16); ctx.fillStyle = cols[1]; ctx.fillRect(x, 32, 64, 16); }
    // ([osnabrueck] 'ns': Lower Saxony, the stripes and a red shield with the white Saxon steed, reduced to a shape;
    //  'os': Osnabrück, white over red with the city's wheel, red on a white disc)
    if (dir === 'ns') {
      ctx.fillStyle = '#dd0000'; ctx.beginPath(); ctx.moveTo(x + 22, 11); ctx.lineTo(x + 42, 11); ctx.lineTo(x + 42, 28); ctx.lineTo(x + 32, 38); ctx.lineTo(x + 22, 28); ctx.fill();
      ctx.fillStyle = '#ffffff'; ctx.fillRect(x + 26, 19, 11, 5); ctx.fillRect(x + 35, 14, 3, 7); ctx.fillRect(x + 26, 23, 2, 7); ctx.fillRect(x + 34, 23, 2, 7);
    } else if (dir === 'os') {
      ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(x + 32, 24, 13, 0, 6.3); ctx.fill();
      ctx.strokeStyle = cols[1]; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x + 32, 24, 9, 0, 6.3); ctx.stroke();
      for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; ctx.beginPath(); ctx.moveTo(x + 32, 24); ctx.lineTo(x + 32 + Math.cos(a) * 9, 24 + Math.sin(a) * 9); ctx.stroke(); }
    }
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// [australia, 17 Dec 2026] a stretch of crowd or barriers may keep to one side (sides: 'left' | 'right'): beside Sydney's own return lane
const SIDES = { both: [1, -1], right: [1], left: [-1] };
function flagMaterial(uTime, map, count = FLAGS.length, card = null) {
  const m = new THREE.MeshStandardMaterial({ map, side: THREE.DoubleSide, roughness: .8 });
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = uTime;
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), '#include <common>\nuniform float uTime; attribute float iFlag; attribute float iPhase;')
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        // the cloth flaps out from the pole (u = 0) and the pole sways as it is waved
        float wave = sin(uTime * 7. + uv.x * 5. + iPhase) * .12 * uv.x;
        transformed.z += wave; transformed.x += sin(uTime * 2.2 + iPhase) * .25 * (position.y - 1.72);`)
      .replace(anchor('#include <uv_vertex>'), `#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv = vec2((iFlag + uv.x) / ${count}., uv.y);\n#endif`);
    if (card) { shader.vertexShader = shader.vertexShader.replace(anchor('#include <beginnormal_vertex>'), '#include <beginnormal_vertex>\nbfFigN = objectNormal;'); easeToCard(shader, card); }   // [crowd light, 18 Dec] (a white flag lit up with its fan)
  };
  m.customProgramCacheKey = () => `bf-raceday-flags-2-${count}${card ? '-card' : ''}`;
  return m;
}

// [osn-v5] the card crowd's colours are the figures' own: the same shirt, trousers and skin palettes (the impostor
// pool and the 3D figures draw from them), as linear colours in uniform arrays, so a person's shirt does not change
// hue when the card gives way to a figure as you near.
const linearArray = (hexes) => hexes.map((h) => new THREE.Color(h));
function cardMaterial(uTime, near) {
  // a crowd card: a strip of people seen from the road, drawn in the shader (heads, shirts, raised arms)
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, side: THREE.DoubleSide, alphaTest: .5, transparent: false });
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = uTime; shader.uniforms.uNear = near; shader.uniforms.uCardFar = { value: m.userData.farM ?? 2600 };
    shader.uniforms.uShirts = { value: linearArray(PALETTES.shirts) }; shader.uniforms.uPants = { value: linearArray(PALETTES.pants) }; shader.uniforms.uSkins = { value: linearArray(PALETTES.skin) }; shader.uniforms.uOrange = { value: linearArray(m.userData.fanShirts || ORANGE) };   // ([ascenso polish] raceDay.fanShirts)
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), '#include <common>\nattribute vec3 aCard; varying vec3 vCard; varying float vCamD;\n' + PERSON_GLSL)
      .replace(anchor('#include <beginnormal_vertex>'), 'vec3 objectNormal = bfPersonNormal(cameraPosition - (modelMatrix * vec4(position, 1.)).xyz);')   // [crowd light, 18 Dec] lit as the cards are, not by which way the strip faces
      .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvCard = aCard; vCamD = distance((modelMatrix * vec4(position, 1.)).xyz, cameraPosition);');
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>
        uniform float uTime; varying vec3 vCard;
        uniform float uNear; uniform float uCardFar; varying float vCamD;
        uniform vec3 uShirts[16]; uniform vec3 uPants[9]; uniform vec3 uSkins[7]; uniform vec3 uOrange[4];
        ${HASH_GLSL}
        float cH(float n) { n = mod(n, 1009.); return hw21(vec2(n, 4.1)); }   // [review 27 Nov] the shared sin-free hash`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        {
          // vCard: x metres along the strip, y metres up, z seed (+ orange share in the integer part)
          if (vCamD < uNear) discard;   // near the camera the crowd is people
          // ([ascenso polish, 12 Dec] owner: "pop-in of crowds" — the strips dissolve in over 40 m past the people's
          //  edge and over the last 400 m of their reach, a screen-door dither, instead of switching on at a line)
          float cFade = smoothstep(uNear, uNear + 40., vCamD) * (1. - smoothstep(uCardFar - 400., uCardFar, vCamD));
          if (hw21(floor(gl_FragCoord.xy)) > cFade) discard;
          float slot = floor(vCard.x / .55), seed = fract(vCard.z) * 97. + mod(slot, 1009.);
          float lx = fract(vCard.x / .55) - .5;
          float h = 1.55 + cH(seed) * .3 + floor(vCard.z) * 0. ;
          float orange = step(cH(seed + 7.), floor(vCard.z) / 100.);
          vec3 shirt = mix(uShirts[int(min(15., floor(cH(seed + 1.) * 16.)))], uOrange[int(min(3., floor(cH(seed + 2.) * 4.)))], orange);
          float body = step(abs(lx), .22) * step(vCard.y, h - .25);
          float head = step(length(vec2(lx * .55, vCard.y - h + .12)), .11);
          float arm = step(cH(seed + 4.), .4) * step(abs(abs(lx) - .27), .05) * step(h - .3, vCard.y) * step(vCard.y, h + .35 + sin(uTime * 6. + seed) * .08);
          float legs = step(vCard.y, .85) * step(abs(lx), .2);
          if (body + head + arm < .5) discard;
          diffuseColor.rgb = head > .5 ? uSkins[int(min(6., floor(cH(seed + 5.) * 7.)))] : legs > .5 ? uPants[int(min(8., floor(cH(seed + 6.) * 9.)))] : shirt;
          diffuseColor.rgb *= ${STRIP};
        }`)
      .replace(anchor('#include <normal_fragment_begin>'), '#include <normal_fragment_begin>\nnormal = normalize(vNormal);');
  };
  m.customProgramCacheKey = () => 'bf-raceday-cards-3';
  return m;
}

/** A crowd barrier panel ("Vauban", 2.4 m × 1.2 m): two rails, nine bars and the feet, in grey, the rest clear. */
function barrierTexture() {
  const c = document.createElement('canvas'); c.width = 256; c.height = 128;
  const x = c.getContext('2d'), y = (m) => 128 - m / 1.2 * 128;   // metres up → pixels
  x.fillStyle = '#a9adb1';
  for (const h of [.15, 1.1]) x.fillRect(0, y(h) - 3, 256, 6);
  for (let k = 0; k <= 8; k++) x.fillRect(4 + k * 31, y(1.1), 3, y(.15) - y(1.1));
  for (const fx of [0, 250]) x.fillRect(fx, y(.2), 6, y(0) - y(.2));
  x.fillRect(0, y(.03), 40, 4); x.fillRect(216, y(.03), 40, 4);   // the feet
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

export { BLUE as BOARD_BLUE } from './race-boards.js';

/** Banner atlas: 512×128 cells — kilometres to go, the red flame, the finish, the summit banners. */
function bannerTexture(texts, labels = {}) {   // ([km18, 12 Dec] labels: { finish, flamme } in the race's language)
  const c = document.createElement('canvas'); c.width = 1024; c.height = 128 * Math.ceil(texts.length / 2);
  const ctx = c.getContext('2d');
  texts.forEach((t, i) => {
    const x = (i % 2) * 512, y = Math.floor(i / 2) * 128;
    if (t.kind === 'kom') {
      ctx.fillStyle = '#ffffff'; ctx.fillRect(x, y, 512, 128);
      ctx.fillStyle = '#d4151c';
      for (let k = 0; k < 40; k++) { ctx.beginPath(); ctx.arc(x + 16 + (k % 20) * 25 + (Math.floor(k / 20) % 2) * 12, y + 22 + Math.floor(k / 20) * 84, 8, 0, 6.3); ctx.fill(); }
      ctx.fillStyle = '#1b1b1b'; ctx.font = 'bold 40px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(t.text.toUpperCase(), x + 256, y + 66, 470);
    } else if (t.kind === 'flamme') {
      ctx.fillStyle = '#c8102e'; ctx.fillRect(x, y, 512, 128);
      ctx.fillStyle = '#ffffff'; ctx.font = 'bold 48px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(labels.flamme || '1 KM', x + 256, y + 66);
    } else if (t.kind === 'start') {
      // ([ascenso polish, 12 Dec] the start: yellow, a chequered band on top, the race's word for it)
      for (let k = 0; k < 32; k++) for (let j = 0; j < 2; j++) { ctx.fillStyle = (k + j) % 2 ? '#111' : '#fff'; ctx.fillRect(x + k * 16, y + j * 16, 16, 16); }
      ctx.fillStyle = '#f2c418'; ctx.fillRect(x, y + 32, 512, 96);
      ctx.fillStyle = '#1e2a6a'; ctx.font = 'bold 56px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(labels.start || 'START', x + 256, y + 82);
    } else if (t.kind === 'finish') {
      for (let k = 0; k < 32; k++) for (let j = 0; j < 2; j++) { ctx.fillStyle = (k + j) % 2 ? '#111' : '#fff'; ctx.fillRect(x + k * 16, y + 96 + j * 16, 16, 16); }
      ctx.fillStyle = '#ffdd00'; ctx.fillRect(x, y, 512, 96);
      ctx.fillStyle = '#111'; ctx.font = 'bold 56px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(labels.finish || 'ARRIVÉE', x + 256, y + 50);
    } else {
      ctx.fillStyle = '#1f4fa3'; ctx.fillRect(x, y, 512, 128);
      ctx.fillStyle = '#ffffff'; ctx.font = 'bold 54px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(t.text, x + 256, y + 66);
    }
  });
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { tex, rows: Math.ceil(texts.length / 2) };
}

export class RaceDay {
  constructor(parent, landscape, route, index, uniforms, config = {}, quality = 'balanced', renderer = null) {
    this.L = landscape; this.route = route; this.index = index; this.u = uniforms; this.cfg = config;
    // [ascenso polish, 12 Dec] fanShirts: the 'orange' share's colours (four; Ascenso: the national team's yellow and kit)
    { const f = config.fanShirts?.length ? config.fanShirts : ORANGE; this.floors = config.floors; this.fanShirts = [0, 1, 2, 3].map((k) => f[k % f.length]); }
    this.group = new THREE.Group(); this.group.name = 'Race day'; parent.add(this.group);
    this.end = route.turnS || route.total;
    this.chunks = []; this.dispose_ = [];
    this.reach = { people: config.peopleReachM ?? 230, cards: config.cardReachM ?? 2600, camps: config.campReachM ?? 3200 };
    const scale = quality === 'low' ? .45 : quality === 'ultra' ? 1.4 : quality === 'high' ? 1.2 : 1;
    const rand = randomSequence(2026);
    const F = (s) => landscape.frameAt(Math.max(0, Math.min(this.end - .5, s)));
    const free = (x, z, y, pad = 0) => !index.nearest(x, z, ROAD_HALF + .6 + pad) && !landscape.isWater?.(x, z, y) && !landscape.bridgeAt(x, z, 8) && !landscape.creekAt?.(x, z) && (landscape.canStand ? landscape.canStand(x, z) : !landscape.canPlant || landscape.canPlant(x, z));
    const barrierAt = (s) => (config.barriers || []).some((b) => s >= b.fromM && s <= b.toM);
    const tunnelAt = (s) => (config.noCrowd || []).some((b) => s >= b.fromM && s <= b.toM);

    const crowdAt = (s) => { let best = null; for (const c of config.crowd || []) if (s >= c.fromM && s < c.toM && (!best || (c.perM ?? 0) > (best.perM ?? 0))) best = c; return best; };
    // ---- people: seeded by the road (race-day crowds plan, 27 Nov). Nothing is built per person at load: the road is
    // cut into BUCKET_M buckets, and a bucket's people (where they stand, their look, pose and phase) come from its own
    // seed when the camera first comes near — the same people every time. Near the camera they're impostor cards in
    // one draw (life/crowd-pool.js); the nearest few are 3D figures; past the pool's reach, the crowd cards.
    this.crowdAt = crowdAt; this.tunnelAt = tunnelAt; this.barrierAt = barrierAt; this.free = free; this.F = F; this.scale = scale;
    this.buckets = [];
    const from = config.fromM ?? 30;   // ([osnabrueck] a lap that starts under its gantry has people from 0)
    for (let s0 = from; s0 < this.end - 5; s0 += BUCKET_M) {
      const c = F(s0 + BUCKET_M / 2);
      this.buckets.push({ s0, x: c.x, y: c.y, z: c.z, people: null, block: null, used: 0 });
    }
    // [km18 open items, 13 Dec] perches: { atM, line: [[lat, along, up], …], n, face: 'riders' | 'road' } — people at fixed
    // spots off the ground (fans along a footbridge's rail, on its stairs). lat: m right of the centre line; along: m up the
    // road; up: m over the ground at the line's foot. atM may lie past a one-way stage's end (along the last heading).
    // They join the bucket they stand in (else the last one), the same seed, look and moods as the crowd.
    this.perches = [];
    for (const pc of config.perches || []) {
      const e = this.end - .5, f = F(Math.min(pc.atM, e)), over = Math.max(0, pc.atM - e);
      const ox = f.x + f.fx * over, oz = f.z + f.fz * over, oy = landscape.heightAt(ox, oz) ?? f.y;
      const L = pc.line, n = pc.n ?? 6, seg = [];
      let tot = 0; for (let k = 1; k < L.length; k++) { const d = Math.hypot(L[k][0] - L[k - 1][0], L[k][1] - L[k - 1][1], L[k][2] - L[k - 1][2]); seg.push(d); tot += d; }
      for (let i = 0; i < n; i++) {
        let t = (i + .5) / n * tot, k = 0; while (k < seg.length - 1 && t > seg[k]) { t -= seg[k]; k++; }
        const u = seg[k] ? t / seg[k] : 0, a = L[k], b = L[k + 1] || L[k];
        const lat = a[0] + (b[0] - a[0]) * u, al = a[1] + (b[1] - a[1]) * u, up = a[2] + (b[2] - a[2]) * u;
        if (pc.anchor) {
          // ([km18 finish] on the placed model: its local (lat, along, up) → three (lat, up, −along), turned by its rot)
          const A = pc.anchor, c = Math.cos(A.rot), sn = Math.sin(A.rot), lx = lat, lz = -al;
          const x = A.x + lx * c + lz * sn, z = A.z - lx * sn + lz * c;
          const fl = pc.face === 'road' ? [-Math.sign(lat || 1), 0] : [0, 1];   // (local: toward the road's centre, or down the road to the riders, −along)
          const vx = fl[0] * c + fl[1] * sn, vz = -fl[0] * sn + fl[1] * c;
          this.perches.push({ s: pc.atM, x, y: A.y + up, z, yaw: Math.atan2(vx, vz) });
          continue;
        }
        // (right of the road: (−fz, fx); a three.js yaw faces (sin, cos))
        const x = ox - f.fz * lat + f.fx * al, z = oz + f.fx * lat + f.fz * al;
        const yaw = pc.face === 'road' ? Math.atan2(f.fz * Math.sign(lat || 1), -f.fx * Math.sign(lat || 1)) : Math.atan2(-f.fx, -f.fz);
        this.perches.push({ s: pc.atM, x, y: oy + up, z, yaw });
      }
    }
    this.cache = 0; this.ownLook = !!config.look; this.look = config.look || dressFor(countryOf(config.place?.region || ''));   // ([vehicles and people plan, step 4] else the country's own dress: regional-dress.js)   // ([tokyo marquee] raceDay.look: randomLook's options — a place's own clothes)
    const Q = { low: [1500, 160, 0, 10], balanced: [4000, 250, 110, 26], high: [6000, 320, 190, 34], ultra: [8000, 380, 240, 40] }[quality] || [4000, 250, 110, 26];   // [people v2] (the light figure costs a quarter of the old one: the change from a card comes at 26 m, not 12)
    [this.poolCap, this.poolR, this.frontCap, this.frontR] = [Q[0], config.peopleReachM ?? Q[1], Q[2], Q[3]];
    this.reach.people = this.poolR;
    this.near = { value: new THREE.Vector4(0, -1e5, 0, 0) };
    this.flags = config.flags?.length ? config.flags : FLAGS;   // ([osnabrueck] the scene's own flags, else the generic ones)
    this.flagTex = this._own(flagAtlas(this.flags));
    this.atlas = bakeCrowdAtlas(renderer, { small: quality === 'low' });
    if (this.atlas) {
      this._own(this.atlas);
      this.pool = new CrowdPool(this.group, { atlas: this.atlas, uTime: uniforms.uTime, near: this.near, capacity: this.poolCap, farM: this.poolR + BUCKET_M, name: 'Crowd (cards)', flags: this.flagTex, flagCount: this.flags.length, wear: !!config.cloth && quality !== 'low' && this.frontCap > 0 });
    } else this.frontCap = 0;   // (no renderer to bake with: the crowd cards only)
    const card = { near: this.near, ease: this.personEase = { value: new THREE.Vector2(...EASE) } };   // (the front row takes its cards' light where they meet: figures/person-light.js)
    this.nearCrowd = this.frontCap ? new Crowd(this.group, { uTime: uniforms.uTime, name: 'Crowd (front row)', capacity: this.frontCap + 30, nearM: Infinity, nearCapacity: quality === 'balanced' ? 24 : 44, shadows: config.shadows !== false, card, close: quality === 'balanced' ? { n: 6, m: 6, midM: 15 } : { n: 14, m: 9, midM: 20 } }) : null;
    // the front row's flags (the cards carry their own in the atlas)
    this.flagMat = this._own(flagMaterial(uniforms.uTime, this.flagTex, this.flags.length, card));
    if (this.frontCap) {
      const fg = this._own(new THREE.PlaneGeometry(.9, .6, 4, 1).translate(.45 - .27, 2.45, .12)), pg = this._own(new THREE.CylinderGeometry(.015, .015, 1.6, 4).translate(-.27, 1.95, .12));
      this.flagIds = new THREE.InstancedBufferAttribute(new Float32Array(this.frontCap + 30), 1); this.flagPh = new THREE.InstancedBufferAttribute(new Float32Array(this.frontCap + 30), 1);
      fg.setAttribute('iFlag', this.flagIds); fg.setAttribute('iPhase', this.flagPh);
      this.frontFlags = new THREE.InstancedMesh(fg, this.flagMat, this.frontCap + 30); this.framePoles = new THREE.InstancedMesh(pg, this._own(new THREE.MeshStandardMaterial({ color: '#8c8c88' })), this.frontCap + 30);
      for (const m of [this.frontFlags, this.framePoles]) { m.count = 0; m.frustumCulled = false; m.userData.dynamic = true; m.castShadow = false; this.group.add(m); }
      this.frontFlags.name = 'Fan flags (front row)'; this.framePoles.name = 'Flag poles (front row)';
    }
    this.peopleCount = 0;

    // [broken places, 28 Dec 2026] how far out the first row stands: behind the kerb where a street is wider than the game's road (scene "avenue"), nobody where a stretch has no pavement at all (a side street's mouth)
    const standLat = this.standLat = (c, s, side) => { const base = c.lat ? c.lat[side < 0 ? 0 : 1] : ROAD_HALF + 1.45, q = this.cfg.kerbs?.find((q) => s >= q.fromM && s < q.toM), kerb = q && (side < 0 ? q.left : q.right); if (!(kerb > ROAD_HALF + .3)) return base; return (side < 0 ? q.walkL : q.walkR) > .8 ? Math.max(base, kerb + .4) : c.lat && base > kerb ? base : null; };
    // ---- crowd cards (the far stand-in) and contact shadows under the crowd, where it's thick enough to read
    const cards = new Map(), strips = new Map(), camps = new Map();
    for (let s = from; s < this.end - 5; s += 6) {
      const c = crowdAt(s);
      if (!c || (c.perM ?? 0) < .25 || tunnelAt(s)) continue;
      const a = F(s), b = F(s + 6), key = Math.floor(s / CARD_MERGE_M), fenced = barrierAt(s);
      for (const side of SIDES[c.sides] || SIDES.both) {
        const own = fenced ? ROAD_HALF + 1.45 : standLat(c, s, side); if (own == null) continue; const out = own - ROAD_HALF - 1.45, lat = ROAD_HALF + (fenced ? 1.3 : 1.0) + .3 + out;   // ([central park] lat: [left, right], m from the centre: behind the kerb of a road wider than the game's)
        const A = { x: a.x - a.fz * side * lat, z: a.z + a.fx * side * lat }, B = { x: b.x - b.fz * side * lat, z: b.z + b.fx * side * lat };
        const ya = landscape.heightAt(A.x, A.z), yb = landscape.heightAt(B.x, B.z);
        if (Math.abs(ya - a.y) > 2.5 || Math.abs(yb - b.y) > 2.5 || !free(A.x, A.z, ya)) continue;
        (cards.get(key) || cards.set(key, []).get(key)).push({ A, B, ya, yb, s, seed: rand(), orange: c.orange ?? 0 });
        // a soft dark band on the ground under the rows: inner edge, middle, outer edge (the middle darkest)
        const l0 = ROAD_HALF + (fenced ? 1.4 : .7) + out, l2 = l0 + (c.rows ?? 1) * .75 + .9, dark = Math.min(.42, .16 + (c.perM ?? .3) * .22);
        const row = [l0, (l0 + l2) / 2, l2].map((l, k) => [a, b].map((f) => { const x = f.x - f.fz * side * l, z = f.z + f.fx * side * l; return { x, y: landscape.heightAt(x, z) + .04, z, k: k === 1 ? dark : 0 }; }));
        (strips.get(key) || strips.set(key, []).get(key)).push(row);
      }
    }
    // camps: camper vans, tents, parked cars and folding chairs on the flatter verges
    for (const camp of config.camps || []) {
      for (let s = camp.fromM; s < Math.min(camp.toM, this.end); s += 1000 / Math.max(1, camp.perKm ?? 20) * (.5 + rand())) {
        const p = F(s), side = rand() < .5 ? 1 : -1, lat = ROAD_HALF + 4 + rand() * 8;
        const x = p.x - p.fz * side * lat, z = p.z + p.fx * side * lat, y = landscape.heightAt(x, z);
        const flat = Math.abs(landscape.heightAt(x + 3, z) - y) + Math.abs(landscape.heightAt(x, z + 3) - y);
        if (flat > 1.4 || !free(x, z, y, 2.5) || Math.abs(y - p.y) > 4) continue;
        const key = Math.floor(s / CARD_CHUNK_M);
        const yaw = Math.atan2(p.fx, p.fz) + (rand() < .5 ? 0 : Math.PI) + (rand() - .5) * .3;
        let kind = rand();   // (the draws in the order they always were)
        if (camp.kinds?.length) kind = CAMP_KIND[camp.kinds[Math.floor(kind * camp.kinds.length)]] ?? kind;   // ([osnabrueck] only these: "tent", "parasol", "camper", "car")
        (camps.get(key) || camps.set(key, []).get(key)).push({ x, y, z, yaw, kind, c: rand() });
      }
    }
    this.cardNear = { value: this.atlas ? this.poolR * .8 : 0 };
    const cardMat = this._own(cardMaterial(uniforms.uTime, this.cardNear)); cardMat.userData.farM = this.reach.cards; cardMat.userData.fanShirts = this.fanShirts;   // [ascenso polish]
    for (const [key, list] of cards) {
      const P = [], N = [], Cc = [], K = [], I = [];
      for (const c of list) {
        const len = Math.hypot(c.B.x - c.A.x, c.B.z - c.A.z), nx = -(c.B.z - c.A.z) / len, nz = (c.B.x - c.A.x) / len, b = P.length / 3;
        const seed = Math.round(c.orange * 100) + c.seed;
        for (const [x, y, z, u, v] of [[c.A.x, c.ya - .1, c.A.z, 0, 0], [c.B.x, c.yb - .1, c.B.z, len, 0], [c.B.x, c.yb + 2.05, c.B.z, len, 2.15], [c.A.x, c.ya + 2.05, c.A.z, 0, 2.15]]) {
          P.push(x, y, z); N.push(nx, 0, nz); Cc.push(1, 1, 1); K.push(u + c.s, v, seed);
        }
        I.push(b, b + 1, b + 2, b, b + 2, b + 3);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(Cc, 3)); g.setAttribute('aCard', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I);
      g.computeBoundingSphere();
      const mesh = new THREE.Mesh(g, cardMat); mesh.name = `Crowd cards ${(key * CARD_MERGE_M / 1000).toFixed(0)} km`; mesh.userData.bake = false; mesh.userData.standIn = true;   // the far stand-in for the people
      this._chunk(mesh, 'cards', releaseAfterUpload(g));   // ([alp memory] static)
    }
    const stripMat = this._own(new THREE.MeshBasicMaterial({ color: '#000000', vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }));
    stripMat.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <color_fragment>'), '#include <color_fragment>\n diffuseColor = vec4(0., 0., 0., vColor.a);'); };
    stripMat.customProgramCacheKey = () => 'bf-crowd-contact-1';
    for (const [key, list] of strips) {
      const P = [], C = [], I = [];
      for (const row of list) {
        const b = P.length / 3;
        for (const [pa, pb] of row) for (const p of [pa, pb]) { P.push(p.x, p.y, p.z); C.push(0, 0, 0, p.k); }
        // vertices: (inner a, inner b), (mid a, mid b), (outer a, outer b)
        for (const k of [0, 2]) I.push(b + k, b + k + 1, b + k + 3, b + k, b + k + 3, b + k + 2);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); g.computeBoundingSphere();
      const mesh = new THREE.Mesh(g, stripMat); mesh.name = `Crowd contact shadow ${(key * CARD_MERGE_M / 1000).toFixed(0)} km`; mesh.userData.bake = false; mesh.renderOrder = 15;
      this._chunk(mesh, 'cards', releaseAfterUpload(g));
    }
    // camps: motorhomes, camper vans, tents, cars, chairs, parasols — merged per 2 km; the people in the chairs are
    // impostor cards (one draw for all of them)
    let rvGeo = null; const vanGeo = [], sitters = [];
    const sit = (x, y, z, yaw) => sitters.push({ x, y, z, yaw, look: randomLook(rand, { kids: .15, caps: .35 }), pose: POSE_OF[CLIP.sit], phase: rand(), rate: clipRate(CLIP.sit) });
    for (const [key, list] of camps) {
      const b = new Builder();
      for (const c of list) {
        const m = (x, y, z, ry = 0) => M(c.x + Math.cos(c.yaw) * x + Math.sin(c.yaw) * z, c.y + y, c.z - Math.sin(c.yaw) * x + Math.cos(c.yaw) * z, 1, 1, 1, c.yaw + ry);
        const at = (x, z, ry = 0) => sit(c.x + Math.cos(c.yaw) * x + Math.sin(c.yaw) * z, c.y, c.z - Math.sin(c.yaw) * x + Math.cos(c.yaw) * z, c.yaw + ry);
        if (c.kind < .45) {
          // a motorhome or a camper van, an awning, and people in folding chairs beside it
          const rv = c.c < .6;
          appendToBuilder(b, rv ? (rvGeo ||= staticVehicle('rv')) : (vanGeo[Math.floor(c.c * 10) % 3] ||= staticVehicle('camper', ['#2e86c1', '#e07a2f', '#3a7ca5'][Math.floor(c.c * 10) % 3])), m(0, 0, 0));
          b.add(box(2.6, .08, 2.2), m(2.45, 2.4, rv ? -.5 : 0), c.c < .5 ? '#2e86c1' : '#27ae60');
          for (const [x, z, ry] of [[2.3, -.6, -.4], [2.6, .7, .3]]) {
            b.add(box(.5, .06, .5), m(x, .44, z), '#3b5ba5'); b.add(box(.5, .5, .06), m(x, .44, z - .24), '#3b5ba5');
            for (const lx of [-.22, .22]) b.add(box(.03, .44, .03), m(x + lx, 0, z), '#666');
            if (rand() < .75) at(x, z + .1, ry);
          }
        } else if (c.kind < .7) {
          // a tent and a table
          b.add(cone(1.7, 1.7, 4), m(0, 0, 0, Math.PI / 4), ['#f39c12', '#2980b9', '#27ae60', '#c0392b'][Math.floor(c.c * 4)]);
          b.add(box(1.2, .75, .8), m(2.2, 0, 0), '#d8d3c6');
        } else if (c.kind < .9) {
          // a parked car
          const kind = ['sedan', 'hatch', 'suv', 'van'][Math.floor(c.c * 4)], paint = PAINTS[Math.floor(c.c * 97) % PAINTS.length];
          appendToBuilder(b, staticCar(kind, paint, 'lo'), m(0, 0, 0));
        } else {
          // a parasol and two chairs
          b.add(cyl(.03, .03, 2.2, 4), m(0, 0, 0), '#777');
          b.add(cone(1.4, .45, 8), m(0, 1.9, 0), ['#e74c3c', '#f1c40f', '#3498db'][Math.floor(c.c * 3)]);
          for (const x of [.7, -.7]) {
            b.add(box(.5, .06, .5), m(x, .44, 0), '#3b5ba5'); b.add(box(.5, .5, .06), m(x, .44, -.24), '#3b5ba5');
            if (rand() < .6) at(x, .1);
          }
        }
      }
      const mesh = new THREE.Mesh(releaseAfterUpload(b.build()), this._own(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .75 })));   // ([alp memory] static)
      mesh.name = `Race camps ${(key * CARD_CHUNK_M / 1000).toFixed(0)} km`; mesh.castShadow = true; mesh.receiveShadow = true;
      mesh.geometry.computeBoundingSphere(); this._chunk(mesh, 'camps', mesh.geometry);
    }
    if (this.atlas && sitters.length) {
      const block = new Float32Array(sitters.length * STRIDE);
      sitters.forEach((p, i) => writePerson(block, i, p));
      this.sitters = new CrowdPool(this.group, { atlas: this.atlas, uTime: uniforms.uTime, near: { value: new THREE.Vector4(0, 0, 0, 0) }, capacity: sitters.length, farM: 700, name: 'Camp sitters (cards)' });
      this.sitters.show([block]);
    }
    this._barriers(F, rand);
    if (config.paint?.length) this._paint(F, rand);
    if (config.banners !== false) this._banners(F);   // ([osnabrueck] banners: false — a host kit has its own gantry: life/event-day.js)
    if (config.helicopter) this._helicopter();
  }

  _own(x) { this.dispose_.push(x); return x; }
  _chunk(mesh, kind, geometry = null) { if (geometry) this._own(geometry); mesh.userData.kind = kind; if (!mesh.userData.dynamic) mesh.userData.bake = false;   // streams with the camera: receives the bake, never triggers one
    this.group.add(mesh); this.chunks.push(mesh); }

  _barriers(F) {
    // metal crowd barriers ("Vauban"): 2.5 m panels on both sides, in grey, merged per 2 km
    const by = new Map(), mode = this.cfg.barrierStyle || 'mixed';
    // ([race-day boards, 21 Dec] owner: boards not everywhere, metal barriers in places too; his choice: alternate by crowd stretch) 'mixed': the start's and
    //  finish's barriers are boards, and the crowd stretches get barriers too, boards and metal by turns; 'boards' or 'vauban': every barrier the one kind, as written
    const stretches = (this.cfg.barriers || []).map((r) => ({ ...r, style: r.style || (mode === 'mixed' ? 'boards' : mode) }));
    // (owner, 21 Dec: in the countryside few or none — the views stay open; barriers where the people are: a crowd stretch in a town, a big crowd, a mountain top)
    const big = (c) => c.barrier === true || (c.perM ?? 0) >= .7 || (c.rows ?? 0) >= 3 || (this.cfg.kom || []).some((k) => k.atM >= c.fromM - 60 && k.atM <= c.toM + 60) || (this.cfg.townAt ? this.cfg.townAt((c.fromM + c.toM) / 2) : false);
    if (mode === 'mixed') { let k = 0; for (const c of this.cfg.crowd || []) { if (c.barrier === false || stretches.some((r) => c.fromM < r.toM && c.toM > r.fromM) || !big(c)) continue; stretches.push({ fromM: c.fromM, toM: c.toM, sides: c.sides, style: k++ % 2 ? 'vauban' : 'boards' }); } }
    for (const r of stretches) {
      const runs = {};
      for (let s = r.fromM; s < Math.min(r.toM, this.end - 1); s += 2.5) {
        const a = F(s), b = F(s + 2.4);
        for (const side of SIDES[r.sides] || SIDES.both) {
          const lat = ROAD_HALF + .55;
          const A = { x: a.x - a.fz * side * lat, z: a.z + a.fx * side * lat }, B = { x: b.x - b.fz * side * lat, z: b.z + b.fx * side * lat };
          if (this.L.bridgeAt(A.x, A.z, 4)) continue;
          if (this.index.nearest(A.x, A.z, lat - .45) || this.index.nearest(B.x, B.z, lat - .45)) continue;   // the inside of a tight bend folds back on itself
          // ([route polish 4] and the panels there cross each other: the owner's note on Tokyo's corner — kept to the panels that run along the road, clear of its bend)
          const dx = B.x - A.x, dz = B.z - A.z, len = Math.hypot(dx, dz); if (len < 1.5 || len > 3.3 || (dx * a.fx + dz * a.fz) / len < .93 || (dx * b.fx + dz * b.fz) / len < .93) continue;
          let cut = false; for (let q = -36; q <= 36 && !cut; q += 3) { const c = F(s + q); cut = Math.min(Math.hypot(c.x - A.x, c.z - A.z), Math.hypot(c.x - B.x, c.z - B.z)) < lat - .3; } if (cut) continue;
          const R = runs[side] ||= [], row = R.length && s - R[R.length - 1].end < 3 ? R[R.length - 1] : (R.push({ list: [] }), R[R.length - 1]); row.end = s; row.list.push({ A, B, ya: Math.max(this.L.heightAt(A.x, A.z), a.y + .05), yb: Math.max(this.L.heightAt(B.x, B.z), b.y + .05), key: Math.floor(s / CARD_CHUNK_M) , side, style: r.style, cell: Math.floor(s / 2.5 / (r.run || this.cfg.boardRun || 3))});
        }
      }
      for (const row of Object.values(runs).flat()) if (row.list.length > 3) for (const p of row.list) (by.get(p.key) || by.set(p.key, []).get(p.key)).push(p);   // ([route polish 4] no lone panel left standing in a corner)
    }
    // [triangle audit, 27 Nov] a panel is one cut-out quad (a barrier drawn in a texture, alpha-tested), not 11 boxes
    const H = 1.2, tex = this._own(barrierTexture());
    const mat = this._own(new THREE.MeshStandardMaterial({ map: tex, alphaTest: .5, side: THREE.DoubleSide, metalness: .5, roughness: .45 }));
    // ([race-day boards] style 'boards': solid branded boards, a colour every `boardRun` panels (scene raceDay.barrierStyle / boardColors / boardRun, or a stretch's own style / run))
    // ([race-day boards, 21 Dec] the place's own boards — race-boards.js: the route, its region, the flag and the country's cheers, the country's colours — one run in two a message)
    const atlas = boardAtlas(this.cfg.cheers ? { ...(this.cfg.place || {}), cheers: this.cfg.cheers } : this.cfg.place || {}, (f) => flagAtlas([f]).image, this.cfg.boardColors || null), NB = atlas.n, btex = this._own(new THREE.CanvasTexture(atlas.canvas)); btex.colorSpace = THREE.SRGBColorSpace; btex.anisotropy = 8;
    const cellOf = (run) => (run % 2 === 0 || !atlas.messages ? (run / 2 | 0) % atlas.logos : atlas.logos + ((run - 1) / 2 | 0) % atlas.messages);
    const bmat = this._own(new THREE.MeshStandardMaterial({ map: btex, side: THREE.DoubleSide, metalness: 0, roughness: .7 }));
    // ([visual review, 21 Dec 2026] a board's back is its plain frame colour: seen from behind (Roubaix's avenue boards from the velodrome) the message read mirrored)
    bmat.onBeforeCompile = (sh) => {
      sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec3 aRoadN; varying vec3 vRoadN; varying vec3 vBW;').replace(anchor('#include <worldpos_vertex>'), '#include <worldpos_vertex>\nvRoadN = aRoadN; vBW = (modelMatrix * vec4(transformed, 1.)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vRoadN; varying vec3 vBW;').replace(anchor('#include <map_fragment>'), '#include <map_fragment>\nif (dot(vRoadN, cameraPosition - vBW) < 0.) diffuseColor.rgb = vec3(.16, .17, .19);');
    };
    bmat.customProgramCacheKey = () => 'board-back';
    const split = new Map(); for (const [key, list] of by) for (const p of list) { const k = `${key}|${p.style === 'boards' ? 'b' : 'v'}`; (split.get(k) || split.set(k, []).get(k)).push(p); }
    for (const [skey, list] of split) {
      const key = +skey.split('|')[0], boards = skey.endsWith('|b');
      const P = [], U = [], I = [], RN = [];
      for (const p of list) {
        const b = P.length / 3;
        P.push(p.A.x, p.ya, p.A.z, p.B.x, p.yb, p.B.z, p.B.x, p.yb + H, p.B.z, p.A.x, p.ya + H, p.A.z);
        { const ex = p.B.x - p.A.x, ez = p.B.z - p.A.z, l = Math.hypot(ex, ez) || 1, nx = ez / l * p.side, nz = -ex / l * p.side; for (let k = 0; k < 4; k++) RN.push(nx, 0, nz); }   // (toward the road)
        // (the right-hand boards face the road with their back: their mark flipped to read)
        if (boards) { const cl = cellOf(p.cell), v0 = 1 - (cl + 1) / NB, v1 = 1 - cl / NB, [u0, u1] = p.side > 0 ? [1, 0] : [0, 1]; U.push(u0, v0, u1, v0, u1, v1, u0, v1); } else U.push(0, 0, 1, 0, 1, 1, 0, 1);
        I.push(b, b + 1, b + 2, b, b + 2, b + 3);
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere();
      if (boards) g.setAttribute('aRoadN', new THREE.Float32BufferAttribute(RN, 3));
      const mesh = new THREE.Mesh(g, boards ? bmat : mat);
      if (boards) {   // ([race-day boards] owner: "need bollards on both sides so they feel connected to the ground"; his choice: round posts at the joints) a slim round post at every joint, a little over the board, on a small round foot
        const post = new THREE.CylinderGeometry(.045, .05, H + .14, 10).translate(0, (H + .14) / 2, 0), foot = new THREE.CylinderGeometry(.13, .15, .05, 12).translate(0, .025, 0), cap = new THREE.SphereGeometry(.055, 10, 6).translate(0, H + .14, 0);
        const seen = new Set(), at = []; for (const p of list) for (const [Q, y] of [[p.A, p.ya], [p.B, p.yb]]) { const k = `${Math.round(Q.x * 4)},${Math.round(Q.z * 4)}`; if (!seen.has(k)) { seen.add(k); at.push([Q.x, y, Q.z]); } }
        const parts = [post, foot, cap], pm = this._own(new THREE.MeshStandardMaterial({ color: '#2b2f33', metalness: .4, roughness: .5 }));
        for (const pg of parts) { const im = new THREE.InstancedMesh(pg, pm, at.length); const M = new THREE.Matrix4(); at.forEach(([x, y, z], i) => im.setMatrixAt(i, M.makeTranslation(x, y - .02, z))); im.computeBoundingSphere(); im.name = `Board posts ${(key * CARD_CHUNK_M / 1000).toFixed(0)} km`; this._chunk(im, 'camps', pg); }
      }
      mesh.name = `Crowd ${boards ? 'boards' : 'barriers'} ${(key * CARD_CHUNK_M / 1000).toFixed(0)} km`; mesh.castShadow = false;   // (owner, 19 Dec 2026: their thin bars fell on the road as blocks)
     
      this._chunk(mesh, 'camps', g);
    }
  }

  _paint(F, rand) {
    if (this.cfg.spray) return this._spray(F, rand);
    // painted words on the tarmac: generic cheers, hearts and invented riders' names, in white, yellow and orange
    const words = this.cfg.paintWords || ['ALLEZ', 'HUP HUP', 'VAS-Y', 'ALLEZ ALLEZ', 'FORZA', '♥', 'BRAVO', 'GO GO', 'COURAGE', 'ALLEZ JULES', 'HUP NOOR', 'ALLEZ LÉA', 'VAMOS', 'ALÉ', 'ON Y VA', 'ALLEZ TOM'];
    const c = document.createElement('canvas'); c.width = 1024; c.height = 64 * Math.ceil(words.length / 2);
    const ctx = c.getContext('2d'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    words.forEach((w, i) => {
      ctx.font = `bold ${w.length > 8 ? 44 : 54}px sans-serif`; ctx.fillStyle = '#ffffff';
      ctx.save(); ctx.translate((i % 2) * 512 + 256, Math.floor(i / 2) * 64 + 34); ctx.scale(1, .9); ctx.fillText(w, 0, 0, 480); ctx.restore();
    });
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const rows = Math.ceil(words.length / 2), P = [], U = [], C = [], I = [];
    const inks = ['#f4f4ee', '#f4f4ee', '#ffd400', '#ff7a00', '#f4f4ee'].map((h) => new THREE.Color(h));
    for (const r of this.cfg.paint) {
      for (let s = r.fromM; s < Math.min(r.toM, this.end - 20); s += 1000 / (r.perKm || 20) * (.5 + rand())) {
        const f = F(s), i = Math.floor(rand() * words.length), lat = (rand() - .5) * 2.4, len = 4.2 + rand() * 1.6, wid = 2.2 + rand() * .8;   // stretched along the road so it reads from the saddle
        const cx = f.x - f.fz * lat, cz = f.z + f.fx * lat;
        // written across the lane so the rider reads it coming up the hill
        const ax = -f.fz, az = f.fx, b = P.length / 3, ink = inks[Math.floor(rand() * inks.length)];
        const pts = [[-len / 2, -wid / 2], [len / 2, -wid / 2], [len / 2, wid / 2], [-len / 2, wid / 2]];
        const u0 = (i % 2) / 2, v1 = 1 - Math.floor(i / 2) / rows, v0 = v1 - 1 / rows;
        pts.forEach(([a, d], k) => {
          const x = cx + ax * a + f.fx * d, z = cz + az * a + f.fz * d;
          P.push(x, f.y + .17, z); C.push(ink.r, ink.g, ink.b);
          U.push(u0 + (k === 1 || k === 2 ? .5 : 0), k < 2 ? v0 : v1);
        });
        I.push(b, b + 2, b + 1, b, b + 3, b + 2);
      }
    }
    if (!I.length) return;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(P.length).fill(0).map((_, k) => (k % 3 === 1 ? 1 : 0)), 3));
    g.setIndex(I); g.computeBoundingSphere();
    const mat = new THREE.MeshStandardMaterial({ map: this._own(tex), vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, alphaTest: .3, roughness: .9, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -8 });   // the road itself is offset -2 (world.js)
    const mesh = new THREE.Mesh(this._own(g), this._own(mat)); mesh.name = 'Road paint'; mesh.userData.bake = false; mesh.renderOrder = 20;   // after the road's own layers (render orders 2–11)
    this.group.add(mesh);
  }

  /**
   * [km18, 12 Dec] The fans' spray paint (effects/road-paint.js: soft strokes, overspray, drips, the hearts and polka dots
   * between the words) at the same spacing as the plain paint: the scene's paintWords take the slogan cells.
   */
  _spray(F, rand) {
    const RP = roadPaint({ seed: (this.cfg.paintSeed ?? 31), ...(this.cfg.paintWords ? { words: this.cfg.paintWords } : {}), ...(this.cfg.paintLogos ? { logos: this.cfg.paintLogos } : {}), inks: this.cfg.paintInks, clean: !!this.cfg.paintClean });   // ([ascenso polish] inks, logos, clean)
    const B = new MeshBuilder();
    for (const r of this.cfg.paint) {
      for (let s = r.fromM; s < Math.min(r.toM, this.end - 20); s += 1000 / (r.perKm || 20) * (.5 + rand())) {
        const f = F(s), lat = (rand() - .5) * 2.6, k = RP.pick(rand, r.words ?? .7);
        RP.place(B, { x: f.x - f.fz * lat, y: f.y + .07, z: f.z + f.fx * lat }, { x: f.fx, z: f.fz }, k, { w: 3 + rand() * .6, h: 5.6 + rand() * 1.4 });
      }
    }
    if (!B.count) return;
    const mesh = new THREE.Mesh(this._own(B.geometry()), this._own(RP.material())); mesh.name = 'Road paint (sprayed)'; mesh.userData.bake = false; mesh.userData.decal = true;   /* ([ascenso polish] flat on the tarmac: qc-clipping skips decals) */ mesh.renderOrder = 20;
    this._own(RP.texture());
    this.group.add(mesh);
  }

  _banners(F) {
    // banners across the road on gantries: polka-dot summit banners, kilometres to go, the red flame, the finish
    const items = [];
    for (const k of this.cfg.kom || []) if (k.arch !== false) items.push({ atM: k.atM, kind: 'kom', text: k.title });
    if (this.cfg.startM != null) items.push({ atM: this.cfg.startM, kind: 'start', text: 'start' });   // [ascenso polish] a start gantry
    const finish = this.cfg.finishM ?? this.end - 40;
    for (const km of this.cfg.kmToGo || []) if (finish - km * 1000 > 0) items.push({ atM: finish - km * 1000, kind: 'km', text: (this.cfg.labels?.km || '{n} km').replace('{n}', km) });
    if (this.cfg.flammeRouge) items.push({ atM: finish - 1000, kind: 'flamme', text: '1 km' });
    if (this.cfg.ownArch !== 'all') items.push({ atM: finish, kind: 'finish', text: 'Arrivée' }); if (!items.length) return;      // ([olympus treatment] "ownArch": "all": the route's own gate stands over the line in the older renderer too)
    const { tex, rows } = bannerTexture(items, this.cfg.labels);
    const P = [], U = [], N = [], I = [], posts = new Builder();
    items.forEach((it, i) => {
      const f = F(it.atM), w = ROAD_HALF * 2 + 3.6, hgt = it.kind === 'finish' ? 1.6 : 1.1, top = it.kind === 'finish' ? 7 : 5.8;
      const rx = -f.fz, rz = f.fx;   // across the road
      const c = [[-w / 2, top - hgt], [w / 2, top - hgt], [w / 2, top], [-w / 2, top]].map(([a, y]) => [f.x + rx * a, f.y + y, f.z + rz * a]);
      const u0 = (i % 2) / 2, u1 = u0 + .5, v1 = 1 - Math.floor(i / 2) / rows, v0 = v1 - 1 / rows;
      // two faces: the front (toward the oncoming rider) and the back
      for (const [order, nrm, mirror] of [[[0, 1, 2, 3], [-f.fx, 0, -f.fz], false], [[1, 0, 3, 2], [f.fx, 0, f.fz], true]]) {
        const b = P.length / 3;
        order.forEach((k, j) => { P.push(c[k][0] + nrm[0] * .02, c[k][1], c[k][2] + nrm[2] * .02); N.push(...nrm); const uu = [u0, u1, u1, u0][mirror ? [1, 0, 3, 2][j] : j]; U.push(mirror ? u0 + u1 - uu : uu, [v0, v0, v1, v1][j]); });
        I.push(b, b + 1, b + 2, b, b + 2, b + 3);
      }
      const wide = Math.max(w / 2 + .9, (this.cfg.acrossM?.(it.atM) ?? 0) + .7);   // ([tokyo, second pass] on an avenue the posts stand on its pavements, a beam between them)
      if (wide > w / 2 + 1) { posts.add(box(wide * 2, .22, .22), M(f.x, f.y + top + .12, f.z, 1, 1, 1, Math.atan2(rx, rz) + Math.PI / 2), '#3d4652'); posts.add(box(wide * 2, .1, .1), M(f.x, f.y + top - .34, f.z, 1, 1, 1, Math.atan2(rx, rz) + Math.PI / 2), '#3d4652'); }
      for (const a of [-wide, wide]) {   // clear of the verge posts at the road edge
        const x = f.x + rx * a, z = f.z + rz * a, y = this.L.heightAt(x, z);
        posts.add(cyl(.12, .14, f.y + top - y + .2, 6), M(x, y, z), it.kind === 'finish' ? '#f2f2f2' : '#3d4652');
      }
      if (it.kind === 'finish') posts.add(box(w + .6, .5, .6), M(f.x, f.y + top + .25, f.z, 1, 1, 1, Math.atan2(rx, rz) + Math.PI / 2), '#222a33');
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    g.computeBoundingSphere();
    const mesh = new THREE.Mesh(this._own(g), this._own(new THREE.MeshStandardMaterial({ map: this._own(tex), roughness: .7 })));
    mesh.name = 'Race banners'; mesh.castShadow = true; mesh.userData.sign = true;
    const pm = new THREE.Mesh(this._own(posts.build()), this._own(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .3 })));
    pm.name = 'Banner gantries'; pm.castShadow = true;
    this.group.add(mesh, pm);
    this.bannerCount = items.length;
  }

  _helicopter() {
    // a TV helicopter holding station ahead of the rider, nose down a little, rotor turning
    const b = new Builder();
    b.add(box(1.8, 1.6, 4.2), M(0, 0, 0), '#e9eef2'); b.add(box(.6, .6, 4.5), M(0, .5, -4), '#e9eef2');
    b.add(box(1.7, .6, 1.6), M(0, .55, 1.8), '#3b4d5c'); b.add(box(.12, 1.4, .9), M(0, .6, -6.1), '#c0392b');
    for (const x of [-.9, .9]) b.add(box(.12, .12, 3.4), M(x, -.4, 0), '#555');
    this.heli = new THREE.Group(); this.heli.name = 'TV helicopter';
    const body = new THREE.Mesh(this._own(b.build()), this._own(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5 })));
    const rotor = new THREE.Mesh(this._own(new THREE.BoxGeometry(11, .06, .35)), this._own(new THREE.MeshStandardMaterial({ color: '#2b2b2b', transparent: true, opacity: .55 })));
    rotor.position.y = 1.4; this.rotor = rotor;
    this.heli.add(body, rotor);
    for (const o of [body, rotor]) { o.userData.dynamic = true; o.castShadow = true; }
    this.group.add(this.heli);
  }

  /** A bucket's people, from its own seed (the old load-time placement, a bucket at a time). */
  _makeBucket(bk, i) {
    const { L, F, free, crowdAt, tunnelAt, barrierAt, scale } = this, rand = randomSequence(2026 + i * 7919), people = [];
    for (let s = bk.s0; s < Math.min(bk.s0 + BUCKET_M, this.end - 5); s += 1) {
      const c = crowdAt(s);
      if (!c || tunnelAt(s)) continue;
      const per = (c.perM ?? .3) * scale, rows = c.rows ?? 1, p = F(s);
      // behind barriers on a sharp corner the panels kink at the road's 10 m joints: leave the corner empty
      if (barrierAt(s)) { const a = F(s - 6), b = F(s + 6); if (a.fx * b.fx + a.fz * b.fz < .94) continue; }
      for (const side of SIDES[c.sides] || SIDES.both) {
        if (rand() > per) continue;   // people per metre per side
        for (let r = 0; r < rows; r++) {
          if (r && rand() > .75) continue;
          const fenced = barrierAt(s), own = fenced ? ROAD_HALF + 1.6 : this.standLat(c, s, side); if (own == null) break; const lat = own + r * .75 + rand() * .35;
          const j = (rand() - .5) * .5, x = p.x - p.fz * side * lat + p.fx * j, z = p.z + p.fx * side * lat + p.fz * j;   // jitter along the road, never toward it
          // ([athens treatment] yAbs: a level floor that is a model's, not the ground's)
          // ([ascenso polish, 12 Dec] on a raised sidewalk, stand on its top, not the ground under it: andenes.js)
          // ([wuling treatment] floors: [[fromM, toM, side −1 | 1, m over the road], …]: slabs that are placed models)
          const slab = this.floors?.find((q) => s >= q[0] && s <= q[1] && side === q[2]), y = slab ? p.y + slab[3] : c.yAbs ?? this.sidewalk?.topAt?.(s, side * lat) ?? L.padTopAt?.(x, z) ?? L.heightAt(x, z);
          if (Math.abs(y - p.y) > 2.5 || !free(x, z, y, fenced ? .9 : .3)) continue;   // behind the barriers, also on the inside of a bend
          const yaw = Math.atan2(p.fz * side, -p.fx * side) + (rand() - .5) * .9;   // facing the road
          const orange = rand() < (c.orange ?? 0), flag = rand() < (c.flags ?? .08), mood = rand() < (c.cheer ?? .55) ? (rand() < .7 ? 1 : 2) : 0;
          const look = randomLook(rand, { kids: .1, caps: .25, packs: .12, skirts: .1, ...this.look, ...(orange ? { shirt: this.fanShirts[people.length % this.fanShirts.length] } : {}) });
          if (orange && rand() < .5 && !this.ownLook) look.pants = new THREE.Color('#ff8c1a');
          const table = MOODS[mood] || MOODS[0], clip = flag ? CLIP.flag : table[Math.floor(rand() * table.length)];
          if (clip === CLIP.photo) look.bits |= FIT.PROP;
          if (flag) { look.h = 1; look.g = 1; look.kid = false; }   // the flag's pole is built for an adult's raised hand
          const FL = this.flags, flagId = orange && FL === FLAGS ? 6 : Math.floor(rand() * FL.length);
          const flagPattern = 10 + flagId;   // ([ascenso polish] the cards' flags: from the atlas, impostors.js)
          people.push({ x, y, z, yaw, look, clip, pose: Math.max(0, POSE_OF[clip]), phase: rand(), rate: clipRate(clip) * (.85 + rand() * .3), flagId, flagPattern: flag ? flagPattern : 0, flag: flag ? new THREE.Color(FL[flagId][1 + Math.floor(rand() * (FL[flagId].length - 1))]) : null });
        }
      }
    }
    const last = this.buckets[this.buckets.length - 1];
    for (const q of this.perches) {
      if (!(q.s >= bk.s0 && q.s < bk.s0 + BUCKET_M) && !(bk === last && q.s >= bk.s0 + BUCKET_M)) continue;
      const mood = rand() < .8 ? 1 : 2, flag = rand() < .2, look = randomLook(rand, { kids: .08, caps: .25, packs: .1, skirts: .1, ...this.look });
      const table = MOODS[mood] || MOODS[0], clip = flag ? CLIP.flag : table[Math.floor(rand() * table.length)];
      if (clip === CLIP.photo) look.bits |= FIT.PROP;
      if (flag) { look.h = 1; look.g = 1; look.kid = false; }
      const FL = this.flags, flagId = Math.floor(rand() * FL.length);
      const flagPattern = 10 + flagId;
      people.push({ x: q.x, y: q.y, z: q.z, yaw: q.yaw + (rand() - .5) * .5, look, clip, pose: Math.max(0, POSE_OF[clip]), phase: rand(), rate: clipRate(clip) * (.85 + rand() * .3), flagId, flagPattern: flag ? flagPattern : 0, flag: flag ? new THREE.Color(FL[flagId][1 + Math.floor(rand() * (FL[flagId].length - 1))]) : null });
    }
    bk.people = people;
    bk.block = new Float32Array(people.length * STRIDE);
    people.forEach((p, k) => writePerson(bk.block, k, p));
    this.cache++;
  }

  /** [ascenso polish, 12 Dec] The town's sidewalks (topAt(s, lat)): the people made so far are made again, standing on them. */
  setSidewalk(sw) {
    this.sidewalk = sw;
    for (const b of this.buckets) if (b.people) { b.people = null; b.block = null; this.cache--; }
  }

  /** Buckets within the pool's reach, nearest first; made as needed (all at once the first time, then a few ms a frame). */
  _refresh(cam, first) {
    const R = this.poolR + BUCKET_M, near = [];
    for (let i = 0; i < this.buckets.length; i++) {
      const b = this.buckets[i], d = Math.hypot(b.x - cam.x, b.y - cam.y, b.z - cam.z) - BUCKET_M / 2;
      if (d < R) near.push([d, i]);
    }
    near.sort((a, b) => a[0] - b[0]);
    const t0 = performance.now(), blocks = [], front = [];
    let n = 0, edge = this.poolR, waiting = false;
    for (const [d, i] of near) {
      const b = this.buckets[i];
      if (!b.people) {
        if (!first && performance.now() - t0 > 2.5) { waiting = true; edge = Math.min(edge, Math.max(0, d)); break; }
        this._makeBucket(b, i);
      }
      b.used = this.frame;
      if (n + b.people.length > this.poolCap) { edge = Math.min(edge, Math.max(0, d)); break; }
      n += b.people.length; blocks.push(b.block);
      if (d < this.frontR + SWAP_M) front.push(b);
    }
    this.pool.show(blocks);
    this.peopleCount = n; this.frontBuckets = front;
    // the crowd cards take over where the pool stops (its reach, or its capacity, or a bucket still to be made)
    this.cardNear.value = edge;
    if (this.cache > BUCKET_CACHE) {   // forget the buckets used longest ago (made again, the same, on the way back)
      const old = this.buckets.filter((b) => b.people && b.used !== this.frame).sort((a, b) => a.used - b.used);
      for (const b of old.slice(0, this.cache - BUCKET_CACHE)) { b.people = null; b.block = null; this.cache--; }
    }
    return waiting;
  }

  /** Every frame: show the stretches near the camera, keep the pool round it, the nearest people in 3D, fly the helicopter. */
  tick(dt, camera, riderS = null) {
    const cam = camera.position || camera, cx = cam.x, cz = cam.z;
    this.frame = (this.frame || 0) + 1;
    for (const m of this.chunks) {
      const b = m.isInstancedMesh ? m.boundingSphere : m.geometry.boundingSphere;
      if (!b) continue;
      m.visible = Math.hypot(b.center.x - cx, b.center.z - cz) - b.radius < this.reach[m.userData.kind];
    }
    if (this.pool) {
      if (this._season !== season()) { if (this._season != null) { for (const b of this.buckets) if (b.people) b.people.forEach((p, k) => writePerson(b.block, k, p)); this.pool.blocks = []; this._at = null; } this._season = season(); }   // (the weather turned: coats and hoods)
      const moved = !this._at || Math.hypot(cam.x - this._at.x, cam.y - this._at.y, cam.z - this._at.z) > 3;
      if (moved || this._waiting) { this._waiting = this._refresh(cam, !this._at); this._at = { x: cam.x, y: cam.y, z: cam.z }; }
    }
    // the front row: the nearest people (up to the cap, within frontR) drawn as 3D figures; the cards drop the same ones
    let R = 0;
    if (this.nearCrowd) {
      const list = [];
      for (const b of this.frontBuckets || []) for (const p of b.people || []) { const d = Math.hypot(p.x - cam.x, p.y - cam.y, p.z - cam.z); if (d < this.frontR + SWAP_M && inView.sees(p.x, p.y + .9, p.z, 2.5)) list.push([d, p]); }
      list.sort((a, b) => a[0] - b[0]);
      // [tokyo marquee, 19 Dec] (owner: "this issue keeps happening. They're illuminated") In a dense crowd the figures run out at 7 m, not 12: the light eases from wherever the switch
      // really is, and the switch moves smoothly — a step in either is people lighting up.
      const want = list.length > this.frontCap ? Math.max(.6, (list[this.frontCap - 1][0] + list[this.frontCap][0]) / 2 - SWAP_M) : this.frontR;
      R = this._R == null || Math.abs(want - this._R) > 9 ? want : this._R + Math.max(-.12, Math.min(.06, want - this._R)); this._R = R;
      this.personEase.value.set(Math.min(R - SWAP_M - 1, Math.max(.5, R * .35)), Math.max(.8, R - SWAP_M - .2));
      this.nearCrowd.begin(cam);
      let f = 0;
      const one = new THREE.Vector3(1, 1, 1), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), mtx = new THREE.Matrix4(), pos = new THREE.Vector3();
      for (const [d, p] of list) {
        if (d >= R + SWAP_M || f >= this.frontCap + 30) break;
        this.nearCrowd.add(p.look, p.x, p.y, p.z, p.yaw, p.clip, p.phase, p.rate);
        if (p.clip === CLIP.flag && this.frontFlags) {
          mtx.compose(pos.set(p.x, p.y, p.z), q.setFromAxisAngle(up, p.yaw), one);
          this.frontFlags.setMatrixAt(f, mtx); this.framePoles.setMatrixAt(f, mtx); this.flagIds.array[f] = p.flagId; this.flagPh.array[f] = p.phase * 6.28; f++;
        }
      }
      this.nearCrowd.end();
      if (this.frontFlags) {
        this.frontFlags.count = this.framePoles.count = f;
        this.frontFlags.instanceMatrix.needsUpdate = this.framePoles.instanceMatrix.needsUpdate = true; this.flagIds.needsUpdate = this.flagPh.needsUpdate = true;
      }
    }
    this.near.value.set(cam.x, cam.y, cam.z, R);
    if (this.heli) {
      this._t = (this._t || 0) + dt;
      const t = this._t;
      // hover ahead and to the side of the camera, drifting slowly
      const ang = t * .05;
      this.heli.position.set(cx + Math.cos(ang) * 180, this.L.heightAt(cx, cz) + 90 + Math.sin(t * .3) * 6, cz + Math.sin(ang) * 180);
      this.heli.rotation.set(-.08, -ang + Math.PI, 0);
      this.rotor.rotation.y += dt * 40;
    }
  }

  dispose() {
    this.nearCrowd?.dispose(); this.pool?.dispose(); this.sitters?.dispose();
    for (const m of this.chunks) m.dispose?.();
    this.frontFlags?.dispose(); this.framePoles?.dispose();
    this.dispose_.forEach((x) => x.dispose?.());
    this.group.removeFromParent();
  }
}
