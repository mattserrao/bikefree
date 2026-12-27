// Merinos brought down for the winter and the people who bring them: thick cream fleeces to the knee, folds at the throat, bare pale faces, rams with curled horns; a musterer in the saddle in a felt hat and an oilskin. [crownrange treatment, 26 Dec 2026]
// M: the builder of animals.js; P: its parts. The horse: animals-riders.js. Names with "sheep" in them wear the engine's wool (js/engine/beasts.js).
import { steed } from './animals-riders.js';
const KEEP = 40;      // (cloth and skin keep their colours: the engine calms only a coat)
const lerp = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
function merino(M, P, { wool = '#d9cfb6', dirt = '#b9a988', face = '#e9ddcb', horn = null, k = 1 } = {}) {
  const v = (a) => a.map((q) => q * k), B = (c, r, p = 0, a = 5, b = 9) => M.blob(v(c), v(r), p, a, b), H = [P.HEAD, .80 * k, .40 * k, .70];
  M.shadow(.36 * k, .62 * k); M.paint(wool); B([0, .70, -.02], [.315, .315, .50], 0, 6, 10); B([0, .76, -.30], [.30, .29, .29], 0, 5, 9); B([0, .74, .26], [.285, .30, .27], 0, 5, 9); M.paint(dirt); B([0, .50, -.04], [.27, .15, .46], 0, 4, 9);
  M.paint(wool, ...H); B([0, .86, .48], [.185, .225, .20], -.25, 5, 8); B([0, .66, .52], [.13, .15, .10], .1, 3, 7); B([0, 1.04, .60], [.115, .085, .12], 0, 4, 7); M.paint(face, ...H); B([0, .93, .74], [.080, .095, .165], .55, 5, 8); M.paint('#c9a596', ...H); B([0, .845, .865], [.045, .038, .040], .4, 3, 6);
  M.paint(face, ...H); for (const s of [1, -1]) B([s * .145, .985, .64], [.080, .026, .042], 0, 2, 5); M.paint('#2a231e', ...H); for (const s of [1, -1]) B([s * .068, .985, .775], [.014, .017, .018], 0, 2, 5);
  if (horn) { M.paint(horn, ...H); for (const s of [1, -1]) { const c = [s * .20, 1.0, .58]; let q = null; for (let i = 0; i <= 7; i++) { const a = 1.9 + i * .72, r = .13 - i * .009, p = [c[0] + s * (.02 + i * .013), c[1] + Math.sin(a) * r, c[2] - Math.cos(a) * r]; if (q) M.rod(v(q), v(p), (.040 - i * .0036) * k, 5); q = p; } } }
  M.paint(wool, P.TAIL, .72 * k, -.55 * k, .3); B([0, .60, -.58], [.055, .11, .05], 0, 2, 5); M.legs(.13 * k, .46 * k, .29 * k, -.32 * k, .029 * k, '#9a8468', '#241e1a', .36, 5);
}
/** astride at seat height y: oilskin open over the horse's back, moleskins, boots, a wide felt hat; a stockwhip coiled in one hand */
function rider(M, P, y, z, { coat = '#59603f', legs = '#c2ad86', hat = '#8a6d49', skin = '#c4906e', reins } = {}) {
  const lean = .10, H = [0, y + .90, z + lean * 1.25]; M.paint(coat, KEEP).blob([0, y + .16, z], [.24, .24, .25], 0, 5, 9); M.blob([0, y + .46, z + lean * .4], [.215, .33, .165], lean, 6, 9); M.blob([0, y + .04, z - .26], [.30, .22, .24], .5, 4, 9); for (const s of [1, -1]) M.blob([s * .27, y - .08, z - .02], [.09, .30, .22], 0, 4, 7);
  for (const s of [1, -1]) { M.paint(legs, KEEP).rod([s * .16, y + .10, z + .06], [s * .36, y - .20, z + .24], .100, 6); M.rod([s * .36, y - .20, z + .24], [s * .35, y - .50, z + .10], .075, 6); M.paint('#3a271b', KEEP).rod([s * .35, y - .44, z + .12], [s * .35, y - .66, z + .08], .070, 6); M.blob([s * .35, y - .68, z + .16], [.05, .045, .13], 0, 3, 6);
    const e = [s * .30, y + .34, z + .22], h = [s * .09, y + .30, z + .48]; M.paint(coat, KEEP).rod([s * .20, y + .64, z + lean * .8], e, .066, 6); M.rod(e, lerp(e, h, .85), .050, 5); M.paint(skin, KEEP).blob(h, [.04, .04, .05], 0, 3, 5); if (reins) M.paint('#4a2c1c', KEEP).rod(h, [s * .07, reins[0], reins[1]], .010, 3); }
  M.paint(skin, KEEP).blob([0, H[1] - .02, H[2]], [.088, .115, .10], 0, 5, 8); M.paint(hat, KEEP).blob([0, H[1] + .045, H[2]], [.215, .016, .235], .04, 2, 12); M.blob([0, H[1] + .105, H[2] - .01], [.108, .078, .125], 0, 4, 9); M.paint('#2e241a', KEEP).blob([0, H[1] + .062, H[2] - .01], [.114, .018, .131], 0, 2, 9);
}
export const musterAnimals = (P) => {
  const mount = (coat, mane, look, socks = null) => ({ walk: .7, size: 2.6, build: (M) => { steed(M, P, { coat, mane, sock: socks }); M.paint('#4a2f20', KEEP).blob([0, 1.44, -.05], [.300, .17, .34], 0, 4, 10); rider(M, P, 1.56, -.06, { reins: [1.78, 1.12], ...look }); } });
  return { sheepMerino: { build: (M) => merino(M, P), walk: .4 }, sheepMerinoPale: { build: (M) => merino(M, P, { wool: '#e6dec9', dirt: '#c6b896' }), walk: .4 }, sheepMerinoDust: { build: (M) => merino(M, P, { wool: '#c3b18e', dirt: '#a08d6b', k: .96 }), walk: .4 }, sheepMerinoRam: { build: (M) => merino(M, P, { wool: '#cfc2a4', horn: '#a08f74', k: 1.12 }), walk: .42 },
    musterBay: mount('#6a3e24', '#1d1410', {}, '#e8e0d0'), musterGrey: mount('#b9b4aa', '#8f8a82', { coat: '#2f4a5c', hat: '#5b4632', legs: '#b9a47c' }), musterChestnut: mount('#8f4f2a', '#74401f', { coat: '#8a4a3a', hat: '#b89a66', legs: '#56606c' }) };
};
