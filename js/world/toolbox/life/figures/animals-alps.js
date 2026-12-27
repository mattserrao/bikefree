// Alpine cattle dressed for the way down in autumn: a high crown of flowers and fir twigs between the horns, a great bell on a broad strap. [tremola treatment, 26 Dec 2026]
// M: the builder; P: its parts. A little over life size; the front +Z.
import { steed } from './animals-riders.js';
const F = 40;

/** a coach horse: Song-Kul's strong horse with collar, girth, traces and bridle */
function harnessed(M, P, o) {
  steed(M, P, { ...o, nod: .10 }); const H = [P.HEAD, 1.45, .72, .10], L = '#2a1c14', brass = '#c99a3c';
  M.paint(L).blob([0, 1.40, .66], [.262, .335, .075], -.42, 5, 10); M.paint('#a5392c').blob([0, 1.41, .70], [.232, .30, .062], -.42, 4, 10); M.paint(brass).blob([0, 1.80, .60], [.035, .07, .035], 0, 2, 5);
  M.paint(L).blob([0, 1.30, .02], [.292, .325, .055], 0, 4, 10); for (const s of [1, -1]) { M.rod([s * .29, 1.26, .58], [s * .30, 1.12, -.95], .022, 4); M.rod([s * .19, 1.55, .02], [s * .17, 1.60, -.72], .016, 4); M.blob([s * .295, 1.26, .02], [.02, .05, .05], 0, 2, 5); }
  M.paint(L, ...H); M.blob([0, 1.83, 1.20], [.084, .098, .030], .85, 2, 7); M.blob([0, 1.95, 1.02], [.108, .125, .026], .3, 2, 7); for (const s of [1, -1]) { M.blob([s * .108, 1.90, 1.15], [.012, .050, .055], 0, 2, 4); M.rod([s * .08, 1.86, 1.02], [s * .078, 1.76, 1.26], .010, 3); M.rod([s * .085, 1.76, 1.26], [s * .15, 1.62, .55], .010, 3); }
}

function crowned(M, P, { coat = '#8a705a', dark = '#66503f', pale = '#c9b8a2', tall = 1, bloom = ['#d8283c', '#f4d23a', '#f6f2ea', '#e2569a'], k = 1 } = {}) {
  const v = (a) => a.map((q) => q * k), B = (c, r, p = 0, a = 5, b = 9) => M.blob(v(c), v(r), p, a, b), H = [P.HEAD + F, 1.22 * k, .74 * k, .30];
  M.shadow(.52 * k, 1.15 * k); M.paint(coat, P.BODY + F); B([0, 1.06, -.05], [.37, .38, .92], 0, 6, 10); M.paint(dark, P.BODY + F); B([0, .88, .02], [.33, .29, .66], 0, 4, 9); M.paint(coat, P.BODY + F); B([0, 1.14, -.70], [.35, .32, .34], 0, 5, 9); B([0, 1.14, .55], [.31, .35, .34], 0, 5, 9); M.paint('#dcae9e', P.BODY + F); B([0, .68, -.52], [.17, .13, .18], 0, 3, 7);
  M.paint(coat, ...H); B([0, 1.26, .98], [.19, .27, .32], -.10, 5, 9); M.paint(dark, ...H); B([0, 1.36, 1.30], [.155, .165, .25], .50, 5, 9); M.paint(pale, ...H); B([0, 1.21, 1.50], [.118, .098, .085], .3, 4, 8); M.paint('#241c18', ...H); B([0, 1.225, 1.565], [.080, .052, .035], .3, 3, 6);
  M.paint(dark, ...H); for (const s of [1, -1]) B([s * .235, 1.42, 1.13], [.125, .058, .050], 0, 3, 6); M.paint('#e6dcc4', ...H); for (const s of [1, -1]) M.rod(v([s * .10, 1.50, 1.16]), v([s * .27, 1.62, 1.20]), .034 * k, 5);
  // the crown: twigs in a fan, flowers in three rows over them
  M.paint('#2f5a34', ...H); B([0, 1.60, 1.15], [.22, .13, .085], 0, 4, 8); B([0, 1.60 + .20 * tall, 1.13], [.15, .20 * tall, .070], 0, 4, 8);
  for (let j = 0; j < 3; j++) { const n = 5 - j; for (let i = 0; i < n; i++) { M.paint(bloom[(i + j * 2) % bloom.length], ...H); B([(i - (n - 1) / 2) * .092, 1.565 + j * .13 * tall + .02 * (i % 2), 1.215 - .012 * j], [.056, .056, .040], 0, 3, 6); } } M.paint(bloom[1], ...H); B([0, 1.66 + .36 * tall, 1.15], [.060, .075, .050], 0, 3, 6);
  // the bell and its strap
  M.paint('#a02a24', P.BODY + F); B([0, 1.13, .80], [.235, .30, .055], -.18, 5, 9); M.paint('#c89a3a', P.BODY + F); B([0, .72, .93], [.135, .165, .120], 0, 5, 8); B([0, .60, .93], [.160, .040, .145], 0, 3, 8);
  for (const [x, z, part] of [[.20, .60, P.FL], [-.20, .60, P.FR], [.20, -.68, P.BL], [-.20, -.68, P.BR]]) { const y = .88 * k; M.paint(coat, part + F, y, z * k, .36).rod(v([x, .90, z]), v([x, .44, z]), .092 * k, 6); M.paint(pale, part + F, y, z * k, .36).rod(v([x, .48, z]), v([x, .10, z]), .062 * k, 6); M.paint('#241d18', part, y, z * k, .36).rod(v([x, .11, z]), v([x, .015, z + .02]), .072 * k, 6); }
  M.paint(coat, P.TAIL + F, 1.32 * k, -1.0 * k, .3).rod(v([0, 1.32, -1.0]), v([0, .66, -1.08]), .034 * k, 4); M.paint('#3a2c22', P.TAIL + F, 1.32 * k, -1.0 * k, .3); B([0, .56, -1.08], [.060, .13, .055], 0, 3, 6);
}

export const alpineAnimals = (P) => ({
  coachBay: { walk: .7, size: 1.9, build: (M) => harnessed(M, P, { coat: '#6e3d22', mane: '#1b1310', sock: '#1f1511' }) }, coachChestnut: { walk: .7, size: 1.9, build: (M) => harnessed(M, P, { coat: '#96502a', mane: '#c9a06a', sock: '#e4dccb' }) }, coachGrey: { walk: .7, size: 1.9, build: (M) => harnessed(M, P, { coat: '#a9a49c', mane: '#5f5b57', sock: '#6b6661', muzzle: '#57504c' }) },
  crownedCow: { walk: .4, size: 1.8, build: (M) => crowned(M, P) }, crownedCowGrey: { walk: .4, size: 1.8, build: (M) => crowned(M, P, { coat: '#a39a8d', dark: '#7a7167', pale: '#d9d2c6', bloom: ['#f4d23a', '#e2569a', '#f6f2ea', '#7a4fb0'], tall: .8 }) }, crownedCowDark: { walk: .4, size: 1.8, build: (M) => crowned(M, P, { coat: '#5e4736', dark: '#443226', pale: '#b7a48e', bloom: ['#f6f2ea', '#d8283c', '#f08a2c', '#f4d23a'], tall: 1.15, k: 1.03 }) },
});
