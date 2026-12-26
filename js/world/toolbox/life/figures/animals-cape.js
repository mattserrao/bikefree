// The Cape's own animals, built like the rest (animals.js): the chacma baboon on all fours, its tail in a broken arch, with and without a young one on its back; the bontebok, dark plum with a white face, belly and rump. [capepoint treatment, 26 Dec 2026]
// M: the builder; P: its parts; B: animals.js' own { deer }.
const chacma = (P, young) => ({ walk: .9, size: 1.1, build: (M) => {
  const coat = '#7d6d50', mane = '#5f5340', dark = '#38302a', H = [.74, .34, .6]; M.shadow(.24, .48);
  M.paint(coat).blob([0, .60, -.06], [.155, .165, .36], .16, 6, 9); M.paint(mane).blob([0, .70, .20], [.185, .195, .22], 0, 5, 9); M.paint(coat).blob([0, .57, -.32], [.15, .155, .16], 0, 4, 8); M.paint('#94705f').blob([0, .57, -.47], [.075, .06, .03], 0, 3, 6);
  M.paint(mane, P.HEAD, ...H).blob([0, .79, .42], [.115, .12, .13], 0, 5, 8); M.paint(dark, P.HEAD, ...H).blob([0, .725, .575], [.056, .055, .135], .18, 4, 7); M.paint(coat, P.HEAD, ...H).blob([0, .855, .485], [.082, .026, .05], 0, 3, 6); M.paint(dark, P.HEAD, ...H); for (const s of [1, -1]) M.blob([s * .112, .80, .40], [.018, .036, .028], 0, 2, 5);
  M.paint(coat, P.TAIL, .66, -.44, .15).rod([0, .66, -.44], [0, .86, -.62], .026, 5).rod([0, .86, -.62], [0, .40, -.80], .021, 5); M.legs(.105, .58, .22, -.30, .042, coat, dark, .5);
  if (young) { M.paint('#4a4036').blob([0, .86, -.02], [.075, .085, .13], .1, 4, 7); M.paint('#4a4036').blob([0, .94, .12], [.055, .058, .06], 0, 4, 6); M.paint('#a98772').blob([0, .925, .175], [.03, .03, .03], 0, 3, 5); } } });

export const capeAnimals = (P, { deer }) => ({
  chacma: chacma(P, false), chacmaYoung: chacma(P, true),
  bontebok: { walk: .6, size: 1.7, build: (M) => { deer(M, { coat: '#4f2c22', horns: '#1f1a17', belly: '#efe7d8', rump: '#f4eee2', mask: '#f2ece0', s: .94, thick: 1.18 }); M.paint('#efe7d8'); for (const s of [1, -1]) for (const z of [.38, -.44]) M.rod([s * .113, .44, z], [s * .113, .12, z], .040, 5); } },
});
