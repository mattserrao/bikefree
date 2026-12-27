// The Cape's own animals, built like the rest (animals.js): the chacma baboon on all fours, its tail in a broken arch, with and without a young one on its back; the bontebok, dark plum with a white face, belly and rump. [capepoint treatment, 26 Dec 2026]
// M: the builder; P: its parts; B: animals.js' own { deer }.
const chacma = (P, young) => ({ walk: .9, size: 1.1, build: (M) => {
  const coat = '#7d6d50', mane = '#5f5340', dark = '#38302a', H = [.80, .32, .6]; M.shadow(.24, .48);
  M.paint(coat).blob([0, .60, -.06], [.155, .165, .36], .16, 6, 9); M.paint(mane).blob([0, .70, .20], [.185, .195, .22], 0, 5, 9); M.paint(coat).blob([0, .57, -.32], [.15, .155, .16], 0, 4, 8); M.paint('#94705f').blob([0, .57, -.47], [.075, .06, .03], 0, 3, 6);
  M.paint(mane, P.HEAD, ...H).blob([0, .90, .40], [.128, .135, .14], 0, 5, 8); M.paint(dark, P.HEAD, ...H).blob([0, .845, .565], [.060, .058, .145], .12, 4, 7); M.paint(coat, P.HEAD, ...H).blob([0, .975, .475], [.082, .026, .05], 0, 3, 6); M.paint(dark, P.HEAD, ...H); for (const s of [1, -1]) M.blob([s * .126, .92, .38], [.018, .036, .028], 0, 2, 5);
  M.paint(coat, P.TAIL, .66, -.44, .15).rod([0, .66, -.44], [0, .90, -.58], .032, 5).rod([0, .90, -.58], [0, .84, -.74], .029, 5).rod([0, .84, -.74], [0, .36, -.84], .024, 5); M.legs(.105, .58, .22, -.30, .042, coat, dark, .5);
  if (young) { M.paint('#4a4036').blob([0, .86, -.02], [.075, .085, .13], .1, 4, 7); M.paint('#4a4036').blob([0, .94, .12], [.055, .058, .06], 0, 4, 6); M.paint('#a98772').blob([0, .925, .175], [.03, .03, .03], 0, 3, 5); } } });

// an African penguin, built at 1.15 m so that its skin is fine enough for its marks: white front, a black horseshoe over the breast, a white ring round a black face, a pink brow, a banded bill
const jackass = (P) => ({ walk: .22, size: 1, build: (M) => {
  const F = 40, ink = '#17181b', snow = '#f6f3ea', H = [P.HEAD + F, .86, .02, .45], B = P.BODY + F; M.shadow(.24, .24);
  M.paint(ink, B).blob([0, .50, -.045], [.205, .41, .185], .05, 5, 8); M.paint(snow, B).blob([0, .47, .055], [.180, .375, .150], .03, 5, 8); M.paint(ink, B).blob([0, .20, -.20], [.07, .05, .11], .5, 3, 6);
  M.paint(ink, B); for (const s of [1, -1]) { M.rod([s * .160, .36, .120], [s * .140, .62, .150], .017, 4); M.rod([s * .140, .62, .150], [s * .075, .745, .160], .018, 4); } M.rod([-.075, .745, .160], [.075, .745, .160], .018, 4); for (const [x, y] of [[.05, .53], [-.06, .42]]) M.blob([x, y, .198], [.010, .012, .010], 0, 2, 4);
  for (const s of [1, -1]) { M.paint(ink, B).blob([s * .222, .50, -.015], [.030, .235, .082], .10, 3, 5); }
  M.paint(ink, ...H).blob([0, .935, .01], [.108, .118, .118], 0, 4, 7); M.paint(snow, ...H); for (const s of [1, -1]) { M.rod([s * .088, 1.012, .055], [s * .110, .930, -.010], .019, 4); M.rod([s * .110, .930, -.010], [s * .082, .848, .065], .021, 4); } M.paint('#e9a3a0', ...H); for (const s of [1, -1]) M.blob([s * .062, .985, .098], [.018, .014, .020], 0, 3, 5); M.paint('#0b0b0c', ...H); for (const s of [1, -1]) M.blob([s * .084, .955, .078], [.012, .013, .013], 0, 3, 5);
  M.paint(ink, ...H).rod([0, .930, .105], [0, .912, .215], .029, 5); M.paint('#cfc9bd', ...H).rod([0, .922, .166], [0, .918, .182], .031, 5);
  for (const [s, part] of [[1, P.FL], [-1, P.FR]]) { M.paint('#2a2627', part + F, .14, 0, .5).rod([s * .08, .13, .01], [s * .085, .03, .03], .036, 4); M.paint('#2a2627', part + F, .14, 0, .5).blob([s * .088, .022, .085], [.055, .022, .085], 0, 2, 5); } } });

export const capeAnimals = (P, { deer }) => ({
  capepenguin: jackass(P), chacma: chacma(P, false), chacmaYoung: chacma(P, true),
  bontebok: { walk: .6, size: 1.7, build: (M) => { deer(M, { coat: '#4f2c22', horns: '#1f1a17', belly: '#efe7d8', rump: '#f4eee2', mask: '#f2ece0', s: .94, thick: 1.18 }); M.paint('#efe7d8'); for (const s of [1, -1]) for (const z of [.38, -.44]) M.rod([s * .113, .44, z], [s * .113, .12, z], .040, 5); } },
});
