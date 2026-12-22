// The routes' own touches in the engine, on top of what each scene says (place.js): look (light), ground, under (what grows),
// rockKind, green, road. Every scenic route rides in it, but the ones named in CLASSIC_ONLY.
export const ENGINE_ROUTES = {
  amalfi: { green: .72, ground: { wall: '#c2b596' }, stubM: 16, noPlace: (q) => q.asset === 'it_vigna' && q.atM > 17600 && q.atM < 17900 }, bigsur: { green: .74, under: { grass: 1, sage: 1, flower: 1.1, flowerC: ['#e8962a', '#6a62b8', '#f0ead8'] } }, jaizkibel: { green: .96, under: { shrub: .7, sage: .3, grass: 1.1 } }, cipressapoggio: { green: .72 }, sacalobra: { green: .5 },
  capepoint: { green: .84, under: { shrub: 1.3, sage: 1.3, grass: .9, flower: 1.2, sageC: ['#5f6b48', '#98a074'], flowerC: ['#e0a02c', '#d0577e', '#efe8dc'] } }, chapmans: { green: .84, ground: { wall: '#b9ae9c' }, under: { shrub: 1.3, sage: 1.1, flower: 1.1, flowerC: ['#e0a02c', '#d0577e', '#efe8dc'] } },
  apostles: { green: .86, under: { grass: 1.1, shrub: 1, sage: .8 } }, sydney: { green: .92 }, atlantic: { green: .97, under: { sage: .3, shrub: .3, grass: 1.1, stones: 1.2 } }, shimanami: { green: .92, under: { sage: .1 } }, cartagena: { green: .8, under: { sage: .2, fern: .4 } }, santorini: { green: .30, ground: { wall: '#eeebe2', town: [.10, .30] } },
  tokyo: { road: { tone: 1.3 }, ground: { town: [0, .8] } }, centralpark: { road: { tone: 1.32 } }, madrid: { road: { tone: 1.12 }, ground: { town: [.06, .8] } }, paris: { ground: { town: [.08, .7] } }, marrakech: { ground: { town: [0, 0], soil: '#9a6e50', rock: '#8c6650' } },
  siena: { ground: { gravel: '#e2dac8' } },
  haleakala: { green: .5, look: { veg: [1, .90, .95] }, ground: { wall: '#8f7f72' }, under: { grass: .6, shrub: .35, sage: 1.3, fern: 0, flower: .25, stones: 1.7, shrubC: ['#4a5236', '#7b7f58'], sageC: ['#6e735c', '#9fa28a'], flowerC: ['#d9b23a', '#a8622e', '#e6dfc6'] } },
  goingtothesun: { look: { veg: [.92, .79, 1], fill: 1.55 }, ground: { wall: '#9d968a' } },
  hetchhetchy: { green: .74, look: { veg: [1, .88, .98] }, ground: { turf: '#454e2a', dry: '#706a3f', rock: '#77746c', rock2: '#696762' }, under: { sage: .6, shrubC: ['#33472a', '#66734a'] } },
  icefields: { green: .97, rockKind: 'bedded', look: { veg: [.88, .78, .98], fill: 1.6 }, ground: { turf: '#43572a', dry: '#5d6a38', rock: '#6b6d6d', rock2: '#5e6163' }, under: { flowerC: ['#e8c62e', '#a8506a', '#f2efe6'] } },
  aoraki: { green: .8, look: { veg: [1, .88, .96] }, ground: { turf: '#756b4b', dry: '#897e5e' }, under: { shrub: .25, sage: 1.4, flower: .5, fern: .1, shrubC: ['#454f30', '#76794f'], sageC: ['#7d7548', '#b3a673'] } },
  crownrange: { green: .8, noPlace: (q) => q.asset === 'nz_briar',look: { veg: [.97, .82, 1] }, ground: { turf: '#736440', dry: '#87754d' }, under: { shrub: .25, sage: 1.4, flower: .4, fern: .1, shrubC: ['#454f30', '#76794f'], sageC: ['#7c7042', '#b09d68'] } },
  milford: { green: .97, noPlace: (q) => /^nz_cragb?$/.test(q.asset),look: { veg: [.98, .92, 1], fill: 1.75 }, ground: { turf: '#36491f', dry: '#4b5a2b' }, under: { fern: 1.8, shrub: .9, flower: .3, sage: .05 } },
  queenstown: { noPlace: (q) => q.asset === 'nz_ute' && q.atM === 5985, look: { veg: [.94, .80, 1], fill: 1.5 }, ground: { turf: '#47592a', dry: '#6b6c3c', town: [.72, .10] }, under: { flower: .8, sage: .5, sageC: ['#7d7548', '#aba06e'] } },
  paine: { green: .8, noPlace: (q) => q.asset === 'pt_tronco',look: { veg: [1, .86, .96] }, ground: { turf: '#6f6a40', dry: '#857b52' }, under: { shrub: .3, sage: 1.3, flower: .6, fern: 0, shrubC: ['#414d2c', '#6f774a'], sageC: ['#777348', '#aba273'] } },
  chalten: { green: .74, noPlace: (q) => q.asset === 'pt_tronco',look: { veg: [1, .86, .96] }, ground: { turf: '#726b42', dry: '#877b53' }, under: { shrub: .25, sage: 1.5, flower: .4, fern: 0, shrubC: ['#414d2c', '#6f774a'], sageC: ['#777348', '#aba273'] } },
  castillo: { green: .92, noPlace: (q) => q.asset === 'pt_tronco',look: { veg: [.97, .86, 1], fill: 1.55 }, ground: { turf: '#525a2f', dry: '#6d6b3e' }, under: { flower: .7 } },
  ushuaia: { green: .94, noPlace: (q) => q.asset === 'pt_tronco',look: { veg: [.95, .84, 1], fill: 1.6 }, ground: { turf: '#475628', dry: '#5f6738', town: [.74, .08] }, under: { flower: .6, shrubC: ['#35472a', '#66703f'] } },
  trollstigen: { green: .95, look: { veg: [.84, .72, 1], fill: 1.7 }, ground: { turf: '#435a26', dry: '#586a32', wall: '#8d908c' } },
  dalsnibba: { green: .93, look: { veg: [.84, .72, 1], fill: 1.65 }, ground: { turf: '#41562a', dry: '#56663a', wall: '#8f918e' } },
  wuling: { green: .96, look: { veg: [.96, .80, 1], fill: 1.7 }, ground: { turf: '#4d5c2a', dry: '#626b36' }, under: { grass: 1.3, tall: 1.1, flower: .5 } },
  fuji: { look: { veg: [.84, .72, 1.02], fill: 1.6 }, ground: { turf: '#465629', dry: '#5d6737' } },
  snaefell: { green: .98, ground: { turf: '#40591f', dry: '#5d6630' }, under: { shrub: .5, sage: .7, grass: 1.1, sageC: ['#5a4a4e', '#7c6470'] } },
  stelvio: { rockKind: 'granite', look: { veg: [.74, .64, .95], fill: 1.75 } },
  alpedhuez: { green: .94, rockKind: 'granite', look: { veg: [.82, .74, .95], fill: 1.65 }, ground: { turf: '#3d5426', dry: '#5d6834', soil: '#5e5341' } },
  ghisallo: { green: .93, look: { veg: [.92, .80, 1], fill: 1.6 }, ground: { turf: '#47562a', dry: '#646332', soil: '#594a35', rock: '#7b776d', rock2: '#8a8375', wall: '#a39a88', town: [.74, .06] }, under: { fern: .7 } },
  trecime: { green: .94, look: { veg: [.82, .76, .95], fill: 1.65 }, ground: { turf: '#43592b', dry: '#65693a', soil: '#686052', rock: '#8b8984', rock2: '#969086' } },
  angliru: { green: .98, look: { veg: [.76, .68, .95], fill: 1.7 }, ground: { turf: '#3b5a20', dry: '#506a2a', soil: '#574f3b', rock: '#85847c', rock2: '#8f8c80', town: [.8, .04] }, under: { fern: .9, shrub: .6, shrubC: ['#2c4c1e', '#6a7a2e'], flowerC: ['#e2c22c', '#8a62a8', '#f2efe6'] } },
  tourmalet: { green: .97, rockKind: 'granite', look: { veg: [.76, .68, .95], fill: 1.7 }, ground: { turf: '#3c5a24', dry: '#5a6c32', soil: '#5a5140', town: [.8, .04] } },
  transfagarasan: { green: .97, rockKind: 'granite', look: { sun: [38, 112], veg: [.74, .66, .95], fill: 2.1 }, ground: { turf: '#3c5926', dry: '#576b32', soil: '#57503f', town: [.8, .04] } },
  tremola: { green: .96, look: { veg: [.76, .68, .95], fill: 1.7 }, ground: { turf: '#455b2a', dry: '#646c38', soil: '#5c5444', town: [.75, .05] } },
  furka: { green: .95, look: { veg: [.80, .70, .95], fill: 1.7 }, ground: { turf: '#4b5a2a', dry: '#6f6a37', soil: '#5e5442', town: [.75, .05] } },
  glockner: { green: .97, rockKind: 'granite', look: { veg: [.74, .66, .95], fill: 1.95 }, ground: { turf: '#3c5926', dry: '#576b32', soil: '#57503f', town: [.8, .04] } },
  lavaux: { green: .95, look: { sun: [24, 236], veg: [.78, .70, .95], fill: 1.7 }, ground: { turf: '#455a24', dry: '#5f6a30', soil: '#66583f', wall: '#a99f8a', town: [.78, .07] } },
  meteora: { green: .82, look: { veg: [.80, .70, .95], fill: 1.6 }, ground: { turf: '#545a2c', dry: '#776a39', soil: '#66583f', rock: '#76716a', rock2: '#837b70', stain: .8, town: [.6, .1] }, under: { shrub: .8, sage: .5, fern: .2 } },
  olympus: { green: .92, look: { veg: [.76, .68, .95], fill: 1.65 }, ground: { turf: '#46592a', dry: '#666538', soil: '#61543d', town: [.7, .06] }, under: { shrub: .6, sage: .4 } },
  athens: { green: .80, look: { veg: [.84, .76, .95], fill: 1.6 }, ground: { turf: '#545c2e', dry: '#7c7042', soil: '#6f6049', wall: '#b3a78f', town: [.5, .16] }, under: { sage: .8, shrub: .7, fern: 0, flower: .8, flowerC: ['#e2b52a', '#c23a34', '#f2efe6'], sageC: ['#5f6b48', '#959b70'] } },
  ventoux: { green: .84, look: { veg: [.76, .67, .95], fill: 1.7 }, ground: { turf: '#4b5a2b', dry: '#6b6a3d', soil: '#7f796e', rock: '#a5a29a', rock2: '#b0aca3', scree: '#b9b5ac', screeM: [1430, 1600] }, under: { sage: .9, shrub: .5, grass: 1.1, fern: .1, sageC: ['#5a6644', '#8b9168'], flowerC: ['#8a6ab8', '#e2c23a', '#f0ece0'] } },
  merzouga: { ground: { turf: '#ba8e68', dry: '#c39a74', soil: '#ab7f5b', rock: '#8a644b', rock2: '#7d5a45', town: [0, 0] } },
  dades: { ground: { soil: '#936f53', town: [0, 0] }, look: { veg: [1.06, .86, .78] }, under: { sage: 1.3, stones: 1.7 } },
  tichka: { green: .72, ground: { turf: '#65643c', dry: '#85734a', soil: '#80664f', rock: '#74604f', rock2: '#67503f', town: [.1, 0] }, look: { veg: [1, .84, .74] }, under: { grass: 1, shrub: .9, sage: 1.2, fern: 0, flower: .6, stones: 1.4, shrubC: ['#33421f', '#5d6836'], sageC: ['#5c6240', '#8c8b5c'] } },
  chicamocha: { green: .37, ground: { turf: '#746e42', dry: '#8c7a4c', town: [0, 0] }, look: { veg: [1.18, 1.02, .86] }, under: { grass: .9, shrub: 1.1, sage: 1.3, agave: 1, flower: .3, stones: 1.6, shrubC: ['#3c4c22', '#6b7638'], sageC: ['#646b44', '#979464'] } },
  silverton: { ground: { town: [0, 0] }, look: { veg: [1.02, .92, .84] }, under: { sage: 1.35, sageC: ['#646e58', '#98a084'] } },
  km18: { ground: { turf: '#4e6735', dry: '#65703f' }, look: { fill: 1.65, exp: .375, veg: [.98, 1, .9] } },
  picodeaguila: { ground: { turf: '#4e6735', dry: '#65703f' }, look: { fill: 1.65, exp: .375, veg: [.98, 1, .9] } },
  uyuni: { ground: { turf: '#d8d2c4', dry: '#d2c9b6', soil: '#cfc8ba', rock: '#8d6a52', green: 0, salt: 1, beach: 0 }, under: { grass: 0, sage: 0, shrub: 0, flower: 0, stones: 0 }, road: { tone: 1.12, hard: () => false } },
};
/** Not redrawn here: the city ride-throughs with builders of their own (Pittsburgh is being remade on its own branch). */
export const CLASSIC_ONLY = { has: (id) => /^(osnabrueck|pittsburgh|pgh)/.test(id) };
/** Whether this ride is drawn by the engine: on computers, unless the rider chose Classic (Settings, the pause menu, or ?engine=classic). */
export function engineFor(route, settings) {
  const id = route?.id, ask = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('engine'); } catch { return null; } })(), ua = globalThis.navigator?.userAgent || '', phone = /iPhone|iPad|iPod|Android|Mobile/.test(ua) || (/Macintosh/.test(ua) && (globalThis.navigator?.maxTouchPoints || 0) > 1);
  if (!id || CLASSIC_ONLY.has(id) || !(route.sceneUrl || route.scene)) return false; if (ask === 'classic') return false; if (ask === 'new') return true;
  return !phone && settings?.engine !== 'classic';
}
