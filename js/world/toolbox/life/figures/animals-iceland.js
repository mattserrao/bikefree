// The Icelandic horse: low, deep-chested, a thick neck under a mane that falls to both sides, a tail nearly to the ground, in six of its many coats. Fur, so the engine keeps each colour (a part's number + 40). [jokulsarlon treatment, 25 Dec 2026]
// islandicHorses(P) → entries for ANIMALS in animals.js: tolterDun, tolterFlaxen, tolterBlack, tolterGrey, tolterPinto, tolterSilver
const fur = (M) => { const own = M.paint; M.paint = function (c, part = 0, ...r) { return own.call(this, c, part === 8 ? 8 : part + 40, ...r); }; return own; };
function tolter(M, P, { coat, mane, socks = coat, patch = null, muzzle = '#4a3f3a' }) {
  M.shadow(.5, 1.0); const own = fur(M);
  M.paint(coat).blob([0, 1.10, -.04], [.31, .35, .74], 0, 5, 9).blob([0, 1.16, -.56], [.31, .32, .34], 0, 4, 8).blob([0, 1.12, .50], [.28, .34, .30], 0, 4, 8);
  if (patch) M.paint(patch).blob([.05, 1.17, .02], [.29, .315, .26], .2, 4, 8).blob([-.04, 1.20, -.66], [.30, .27, .24], 0, 4, 8);
  const H = [1.35, .70, 1.1]; M.paint(coat, P.HEAD, ...H).blob([0, 1.42, .74], [.15, .40, .24], .62, 4, 7).blob([0, 1.62, .98], [.115, .25, .17], .70, 3, 7).blob([0, 1.70, 1.17], [.095, .115, .25], .80, 4, 8);
  M.paint(muzzle, P.HEAD, ...H).blob([0, 1.55, 1.34], [.075, .075, .09], .6, 3, 6); M.paint(mane, P.HEAD, ...H).blob([0, 1.62, .74], [.165, .30, .13], .66, 4, 8).blob([0, 1.42, .58], [.17, .28, .12], .55, 4, 8).blob([0, 1.84, 1.08], [.075, .09, .13], .7, 3, 6);
  M.paint(coat, P.HEAD, ...H); for (const s of [1, -1]) M.blob([s * .065, 1.90, 1.00], [.028, .075, .028], 0, 2, 4);
  M.paint(mane, P.TAIL, 1.30, -.84, .4).blob([0, 1.02, -.92], [.10, .30, .10], -.25, 3, 6).blob([0, .62, -.98], [.105, .36, .10], -.05, 3, 6);
  for (const [x, z, part] of [[.16, .50, P.FL], [-.16, .50, P.FR], [.16, -.56, P.BL], [-.16, -.56, P.BR]]) { M.paint(coat, part, .92, z, .3).rod([x, .95, z], [x, .42, z + .02], .085, 5); M.paint(socks, part, .92, z, .3).rod([x, .42, z + .02], [x, .08, z + .02], .062, 5); M.paint('#2f2925', part, .92, z, .3).rod([x, .09, z + .02], [x, .004, z + .02], .072, 5); }
  M.paint = own;
}
export const islandicHorses = (P) => Object.fromEntries(Object.entries({
  tolterDun: { coat: '#a98a5c', mane: '#2b231d', socks: '#4a3b2c' }, tolterFlaxen: { coat: '#573a2a', mane: '#c9b487', socks: '#573a2a' }, tolterBlack: { coat: '#2c2724', mane: '#191614' }, tolterGrey: { coat: '#c4c0b8', mane: '#e2dfd8', socks: '#8d8a85' }, tolterPinto: { coat: '#e6e1d6', mane: '#4a2f20', patch: '#5a3c2b', socks: '#e6e1d6' }, tolterSilver: { coat: '#4b3a30', mane: '#cfc8ba', socks: '#3a2d26' },
}).map(([k, o]) => [k, { build: (M) => tolter(M, P, o), walk: .75 }]));
