// Isla Ceniza's race: where its crowds, barriers and gantries stand, its boards and its flag (drawn by js/engine/race.js).
import { roadAt, LINE } from './course.js';

const T = LINE.total, SPRINT = 1290;
export const COURSE = { total: T, place: (s, d) => { const r = roadAt(s, {}); return { x: r.x - r.hz * d, z: r.z + r.hx * d, y: r.y + .05 - .012 * Math.abs(d), a: Math.atan2(r.hx, r.hz), grade: r.grade, curve: r.curve }; } };
/** The island's flag (invented): dark sea, a teal band, the peak and a rising sun. */
function flag(x, X, Y, W, H) { x.save(); x.beginPath(); x.rect(X, Y, W, H); x.clip(); x.fillStyle = '#123a5c'; x.fillRect(X, Y, W, H); x.fillStyle = '#f4a024'; x.beginPath(); x.arc(X + W * .5, Y + H * .50, H * .26, 0, 7); x.fill(); x.fillStyle = '#16191f'; x.beginPath(); x.moveTo(X + W * .16, Y + H * .76); x.lineTo(X + W * .45, Y + H * .36); x.lineTo(X + W * .55, Y + H * .36); x.lineTo(X + W * .84, Y + H * .76); x.fill(); x.fillStyle = '#f4f3ee'; x.fillRect(X, Y + H * .74, W, H * .07); x.fillStyle = '#17a08c'; x.fillRect(X, Y + H * .81, W, H * .19); x.restore(); }


const B = { col: '#2563eb', ink: '#ffffff', free: '#bcd2ff' }, D = { col: '#101c33', ink: '#ffffff', free: '#6ea0ff' }, W = { col: '#f3f2ec', ink: '#101c33', free: '#2563eb' }, E = { col: '#12806f', ink: '#ffffff', free: '#a9efe1' }, O = { col: '#f08a1c', ink: '#ffffff', free: '#101c33' };
export const RACE = { flag, words: ['¡VAMOS!', 'CENIZA', 'ALLEZ ALLEZ', '¡VENGA!'],
  boards: [B, D, W, E, O, { ...D, text: 'ISLA CENIZA' }, { ...B, text: '¡VAMOS!' }, { ...W, text: 'CENIZA', flag: 1 }, { ...O, text: '¡VENGA!' }, { ...E, text: 'COSTA NEGRA' }],
  gantries: [{ s: 0, m: 'SALIDA · META', r: 'ISLA CENIZA', col: '#2563eb', pillar: 'blue' }, { s: SPRINT, m: 'SPRINT', r: 'COSTA NEGRA', col: '#12806f', pillar: 'teal' }], km: { s: T - 1000, text: 'ÚLTIMO KM' },
  zones: [[-330, -60, -1, 1, 1.0, 2], [-330, -60, 1, 1, .9, 2], [-60, 150, -1, 1, 1.5, 4], [-60, 150, 1, 1, 1.4, 3], [150, 235, -1, 1, .8, 2], [150, 235, 1, 1, .6, 1],
    [395, 440, -1, 0, .7, 2], [600, 760, -1, 0, .55, 2], [905, 940, -1, 0, .8, 2], [1185, 1345, -1, 1, 0, 0], [1235, 1335, 1, 0, 1.0, 1, 5.75], [1352, 1400, 1, 0, 1.2, 2, 5.75]],
  feathers: [[-320, 230, -1], [-300, 200, 1], [1190, 1340, 1, 5.9]], tents: [[38, -14, 'white'], [46, -14.5, 'blue'], [54, -14, 'white'], [-30, -13.5, 'white'], [-39, -14, 'teal']],
  poles: [...[0, 1, 2, 3, 4, 5, 6].map((i) => [6 + i * 3.2, -10.5, 6.6]), [612, -8, 4.2], [655, -8.5, 4.2], [702, -7.6, 4.2], [745, -8.2, 4.2], [402, -8, 4.2], [1372, 8, 4.2], [915, -7, 4.2]],
  paint: [[70, .9, 0], [128, -.9, 1], [620, .8, 3], [690, -.6, 0], [1195, .8, 2], [1240, -.8, 0], [T - 120, .6, 1]] };
