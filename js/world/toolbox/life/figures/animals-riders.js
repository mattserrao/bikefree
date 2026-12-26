// Animals with somebody in the saddle: horsemen in white and indigo robes, a caravan's camels with riders or with loads. [cairo, 25 Dec 2026]
// M: the builder of animals.js; P: its parts; B: animals.js' own { horse, dromedary }. A rider belongs to the animal's body, so he moves with it.
const lerp = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
/** A rider astride at seat height y, a little forward: robe, sash, arms to the reins, a wound headcloth whose end flies behind */
function rider(M, P, y, z, { robe = '#efe8d8', cloak = null, sash = '#b8442e', cloth = '#efe8d8', skin = '#8a5a3c', lean = .12, reins = null, legs = 1 } = {}) {
  const S = [0, y + .60, z + lean * .8], H = [0, y + .86, z + lean * 1.25]; M.paint(robe).blob([0, y + .14, z], [.23, .22, .25], 0, 5, 9); M.blob([0, y + .42, z + lean * .4], [.205, .32, .155], lean, 6, 9); M.paint(sash).blob([0, y + .24, z + lean * .15], [.215, .055, .175], lean, 2, 9);
  if (cloak) { M.paint(cloak).blob([0, y + .34, z - .13], [.25, .42, .13], lean + .32, 5, 9); M.blob([0, y + .10, z - .36], [.21, .24, .16], .9, 4, 8); }
  if (legs) for (const s of [1, -1]) { M.paint(robe).rod([s * .16, y + .12, z + .06], [s * .36, y - .20, z + .24], .105, 6); M.rod([s * .36, y - .20, z + .24], [s * .35, y - .56, z + .10], .075, 6); M.paint('#5a3422').blob([s * .35, y - .62, z + .17], [.05, .05, .12], 0, 3, 6); }
  for (const s of [1, -1]) { const e = [s * .30, y + .34, z + .22], h = [s * .09, y + .30, z + .48]; M.paint(cloak || robe).rod([s * .20, S[1], S[2]], e, .062, 6); M.paint(robe).rod(e, lerp(e, h, .85), .046, 5); M.paint(skin).blob(h, [.04, .04, .05], 0, 3, 5); if (reins) M.paint('#4a2c1c').rod(h, [s * .07, reins[0], reins[1]], .010, 3); }
  M.paint(skin).blob(H, [.088, .115, .10], 0, 5, 8); M.paint(cloth).blob([0, H[1] + .055, H[2] - .012], [.125, .085, .135], 0, 4, 9); M.blob([0, H[1] - .10, H[2] - .02], [.115, .07, .115], 0, 3, 8); M.blob([0, H[1] - .10, H[2] - .22], [.055, .16, .10], 1.0, 3, 6);
}
const tack = (M, c, y, z) => { M.paint(c).blob([0, y, z], [.345, .20, .40], 0, 4, 10); M.paint('#d9a94a').blob([0, y - .15, z], [.350, .035, .41], 0, 2, 10); };
export const riderAnimals = (P, { horse, dromedary }) => {
  const mount = (coat, mane, saddle, look, socks = null) => ({ walk: .7, size: 2.6, build: (M) => { horse(M, { coat, mane, socks, lean: .62 }); tack(M, saddle, 1.44, -.05); rider(M, P, 1.58, -.06, { reins: [1.88, 1.36], lean: .20, ...look }); } });
  const camel = (coat, build) => ({ walk: .6, size: 2.8, build: (M) => { dromedary(M, { coat, cloth: '#a5382c' }); build(M); } });
  return {
    horsemanWhite: mount('#d8d2c6', '#b8b0a4', '#a8322a', { robe: '#f0eadc', cloak: '#e8e0d0' }), horsemanBay: mount('#6a3a20', '#1b1310', '#2f5f7a', { robe: '#efe6d4', cloak: '#2a3f66', cloth: '#2a3f66' }, '#e8e0d0'), horsemanBlack: mount('#2a2220', '#120e0c', '#c8862a', { robe: '#e8dcc4', cloak: '#b8442e', cloth: '#f0eadc', sash: '#2f5f7a' }), horsemanChestnut: mount('#9a5228', '#7a3e1c', '#7a2a3a', { robe: '#f2ecdf', cloak: '#c8963a', cloth: '#f0eadc' }),
    camelRider: camel('#c79a66', (M) => { M.paint('#e0b050').blob([0, 2.12, -.08], [.30, .10, .34], 0, 3, 9); rider(M, P, 2.16, -.06, { robe: '#efe6d2', cloak: '#2a3f66', cloth: '#2a3f66', lean: .04, reins: [2.18, 1.72] }); }), camelRiderRed: camel('#b98a58', (M) => { M.paint('#2f5f7a').blob([0, 2.12, -.08], [.30, .10, .34], 0, 3, 9); rider(M, P, 2.16, -.06, { robe: '#f0eadc', cloak: '#a8402c', cloth: '#f0eadc', lean: .04, reins: [2.18, 1.72] }); }),
    camelLoad: camel('#d0a874', (M) => { for (const s of [1, -1]) { M.paint('#8a5a34').blob([s * .52, 1.62, -.05], [.20, .30, .42], 0, 4, 8); M.paint('#d9c08a').blob([s * .54, 1.66, -.05], [.205, .035, .43], 0, 2, 8); } M.paint('#b8442e').rod([-.42, 2.20, -.08], [.42, 2.20, -.08], .15, 7); M.paint('#d9942c').rod([-.36, 2.42, -.10], [.36, 2.42, -.10], .12, 7); }),
    camelShades: camel('#c79a66', (M) => { M.paint('#2f6f8a').blob([0, 2.10, -.08], [.31, .10, .36], 0, 3, 9); const h = [P.HEAD, 1.5, .75, .45]; for (const s of [1, -1]) { M.paint('#101010', ...h).blob([s * .10, 2.275, 1.72], [.035, .055, .075], 0, 4, 7); M.rod([s * .125, 2.285, 1.66], [s * .10, 2.33, 1.46], .012, 3); } M.rod([-.09, 2.30, 1.76], [.09, 2.30, 1.76], .014, 4); }),
  };
};
