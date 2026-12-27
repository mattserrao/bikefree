// Wild horses of the American West: lean and long in the leg, a deep chest, a tucked belly, a strong quarter, mane and tail blown out, dust on the legs, in five coats. A short coat of its own, each colour kept (a part's number + 50; animals.js). [buttevalley treatment, 26 Dec 2026]
// mustangs(P) → entries for ANIMALS in animals.js: mustangBay, mustangBuckskin, mustangSorrel, mustangGrey, mustangPinto
const fur = (M) => { const own = M.paint; M.paint = function (c, part = 0, ...r) { return own.call(this, c, part === 8 ? 8 : part + 50, ...r); }; return own; };
function mustang(M, P, { coat, belly, mane, socks, patch = null, blaze = null, muzzle = '#3a2f2a' }) {
  const own = fur(M), N = 8;
  // the body: one long barrel, the chest deep before it, the belly drawn up behind, withers and quarter
  M.paint(coat).blob([0, 1.23, -.02], [.265, .300, .78], .03, 5, N).blob([0, 1.20, .44], [.262, .345, .42], 0, 4, N).blob([0, 1.29, -.52], [.285, .315, .44], -.05, 4, N).blob([0, 1.45, .30], [.12, .13, .38], .10, 3, 6).blob([0, 1.47, -.50], [.17, .13, .32], -.06, 3, 6).blob([0, 1.10, .74], [.17, .24, .18], 0, 3, 6);
  M.paint(belly).blob([0, 1.06, .10], [.21, .20, .52], -.10, 3, 7);
  if (patch) M.paint(patch).blob([.03, 1.30, -.08], [.268, .29, .28], .15, 3, 8).blob([-.02, 1.33, -.70], [.272, .27, .22], 0, 3, 7).blob([.05, 1.22, .56], [.25, .30, .17], .2, 3, 7);
  // neck and head: a deep root, narrowing to the poll; cheek, a straight nose
  const H = [1.52, .72, 1.12]; M.paint(patch && !blaze ? patch : coat, P.HEAD, ...H).blob([0, 1.48, .80], [.135, .33, .25], .72, 3, 7).blob([0, 1.70, 1.02], [.105, .30, .165], .74, 3, 6).blob([0, 1.90, 1.22], [.090, .135, .155], .5, 3, 6).blob([0, 1.80, 1.40], [.066, .088, .235], .78, 3, 6);
  M.paint(muzzle, P.HEAD, ...H).blob([0, 1.665, 1.545], [.060, .064, .080], .6, 3, 5); if (blaze) M.paint(blaze, P.HEAD, ...H).blob([0, 1.865, 1.43], [.030, .040, .19], .80, 3, 5);
  M.paint('#17120f', P.HEAD, ...H); for (const s of [1, -1]) M.blob([s * .078, 1.90, 1.29], [.016, .020, .022], 0, 3, 5);
  M.paint(coat, P.HEAD, ...H); for (const s of [1, -1]) M.blob([s * .055, 2.07, 1.16], [.024, .078, .030], -.25, 3, 5);
  M.paint(mane, P.HEAD, ...H).blob([0, 1.66, .74], [.048, .31, .125], .74, 3, 5).blob([0, 1.87, .96], [.042, .21, .105], .70, 3, 5).blob([.02, 1.55, .60], [.042, .20, .11], .95, 3, 5).blob([0, 2.02, 1.22], [.034, .055, .10], .5, 3, 5);
  M.paint(mane, P.TAIL, 1.46, -.88, .35).blob([0, 1.40, -.95], [.060, .12, .13], -.5, 3, 5).blob([0, 1.18, -1.05], [.078, .28, .100], -.24, 3, 5).blob([0, .86, -1.10], [.066, .30, .085], -.10, 3, 5);
  // legs: forearm and thigh with some muscle, a slim cannon, a hoof
  for (const [x, z, part, hind] of [[.150, .52, P.FL, 0], [-.150, .52, P.FR, 0], [.155, -.62, P.BL, 1], [-.155, -.62, P.BR, 1]]) {
    M.paint(coat, part, 1.10, z, .3); if (hind) M.blob([x, 1.03, z + .02], [.095, .27, .185], .16, 3, 5).rod([x, .84, z - .03], [x, .56, z - .12], .070, 6); else M.blob([x, .98, z], [.078, .23, .115], 0, 3, 5).rod([x, .86, z], [x, .54, z + .02], .058, 6);
    const k = hind ? -.12 : .02, f = hind ? -.05 : .03; M.paint(socks, part, 1.10, z, .3).blob([x, .54, z + k], [.052, .070, .060], 0, 3, 5).rod([x, .54, z + k], [x, .16, z + f], .038, 5).rod([x, .16, z + f], [x, .075, z + f + .04], .046, 5); M.paint('#2b2522', part, 1.10, z, .3).rod([x, .085, z + f + .035], [x, .016, z + f + .05], .062, 5);
  }
  M.paint = own;
}
export const mustangs = (P) => Object.fromEntries(Object.entries({
  mustangBay: { coat: '#6e3f26', belly: '#7d5236', mane: '#1f1814', socks: '#2a201b' }, mustangBuckskin: { coat: '#b98f58', belly: '#cbab78', mane: '#2a211b', socks: '#3a2d24' }, mustangSorrel: { coat: '#8f4d2a', belly: '#a56a44', mane: '#c79a64', socks: '#d8cbb8', blaze: '#e8dfd0' },
  mustangGrey: { coat: '#a9a49b', belly: '#bdb8ae', mane: '#5a5550', socks: '#6d6862' }, mustangPinto: { coat: '#ded6c8', belly: '#e4ddd0', mane: '#3a2a20', patch: '#6a4028', socks: '#ded6c8' },
}).map(([k, o]) => [k, { build: (M) => mustang(M, P, o), walk: .7 }]));
