// The small goats of East Africa's farms, built like the rest (animals.js): deep in the belly, ears that hang out sideways, horns swept back, a beard, a short tail held up; three coats. Fur, so the engine keeps each colour (a part's number + 40). [iten treatment, 26 Dec 2026]
// M: the builder; P: its parts. About life size (0.7 m at the shoulder); the front +Z.
const fur = (M) => { const own = M.paint; M.paint = function (c, part = 0, ...r) { return own.call(this, c, part === 8 ? 8 : part + 40, ...r); }; return own; };
/** coat: the body; mark: what lies over it in patches (or a belt); head, blaze: the face and the stripe down it; sock: below the knee */
function eastGoat(M, P, { coat, mark, head, blaze, sock, belt = false }) {
  const own = fur(M), H = [P.HEAD, .80, .34, .75], both = (f) => { for (const s of [1, -1]) f(s); };
  M.shadow(.25, .52); M.paint(coat); M.blob([0, .67, .20], [.135, .185, .23], 0, 4, 7); M.blob([0, .63, -.06], [.170, .195, .27], .04, 5, 8); M.blob([0, .69, -.32], [.140, .165, .18], 0, 4, 7);
  M.paint(mark); if (belt) { M.blob([0, .645, -.03], [.176, .200, .115], 0, 4, 9); } else { M.blob([.090, .73, -.22], [.085, .110, .16], 0, 4, 7); M.blob([-.095, .69, .08], [.080, .115, .13], 0, 4, 7); M.blob([0, .80, .12], [.06, .055, .15], 0, 3, 6); }
  M.paint(belt ? coat : head, ...H).blob([0, .86, .42], [.072, .175, .100], -.62, 5, 8); M.paint(head, ...H).blob([0, 1.02, .55], [.068, .078, .105], .30, 5, 8); M.paint(head, ...H).blob([0, .965, .665], [.045, .048, .085], .42, 4, 7);
  M.paint(blaze, ...H).blob([0, 1.045, .635], [.024, .030, .095], .50, 3, 6); M.paint('#1c1613', ...H).blob([0, .930, .742], [.026, .020, .016], 0, 3, 5); both((s) => M.blob([s * .060, 1.032, .600], [.012, .015, .015], 0, 2, 5));
  M.paint(head, ...H); both((s) => M.blob([s * .125, .995, .505], [.078, .024, .036], .1, 3, 6)); M.paint(blaze, ...H).blob([0, .865, .665], [.014, .062, .020], -.1, 3, 5);
  own.call(M, '#51463a', ...H); both((s) => { M.rod([s * .030, 1.085, .540], [s * .050, 1.185, .470], .020, 5); M.rod([s * .050, 1.185, .470], [s * .080, 1.235, .365], .013, 4); });
  M.paint(mark, P.TAIL, .78, -.46, .5).blob([0, .835, -.485], [.028, .070, .034], -.5, 3, 5);
  for (const [x, z, part, r] of [[.082, .24, P.FL, .040], [-.082, .24, P.FR, .040], [.090, -.33, P.BL, .048], [-.090, -.33, P.BR, .048]]) { M.paint(coat, part, .56, z, .34).rod([x, .60, z], [x, .31, z + .015], r, 6); M.paint(sock, part, .56, z, .34).rod([x, .31, z + .015], [x, .055, z], r * .55, 6); own.call(M, '#231c17', part, .56, z, .34).rod([x, .055, z], [x, .010, z + .016], r * .68, 4); }
}
export const eastAnimals = (P) => ({
  goatPied: { walk: .4, build: (M) => eastGoat(M, P, { coat: '#ece4d4', mark: '#8a4522', head: '#7c3d1e', blaze: '#f0e8da', sock: '#e4dac8' }) },
  goatTan: { walk: .4, build: (M) => eastGoat(M, P, { coat: '#b8783e', mark: '#5c3218', head: '#a5652f', blaze: '#efe2cc', sock: '#3c271a' }) },
  goatBelted: { walk: .4, build: (M) => eastGoat(M, P, { coat: '#2b2320', mark: '#e9e1d2', head: '#2b2320', blaze: '#e9e1d2', sock: '#d8cdbb', belt: true }) },
});
