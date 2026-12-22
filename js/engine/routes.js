// The routes' own touches in the engine, on top of what each scene says (place.js): look (light), ground, under (what grows),
// rockKind, green, road. Every scenic route rides in it, but the ones named in CLASSIC_ONLY.
export const ENGINE_ROUTES = {
  amalfi: { green: .72, ground: { wall: '#c2b596' }, stubM: 16, noPlace: (q) => q.asset === 'it_vigna' && q.atM > 17600 && q.atM < 17900 }, bigsur: { green: .74, under: { grass: 1, sage: 1, flower: 1.1, flowerC: ['#e8962a', '#6a62b8', '#f0ead8'] } }, jaizkibel: { green: .96, under: { shrub: .7, sage: .3, grass: 1.1 } }, cipressapoggio: { green: .72 }, sacalobra: { green: .5 },
  capepoint: { green: .84, under: { shrub: 1.3, sage: 1.3, grass: .9, flower: 1.2, sageC: ['#5f6b48', '#98a074'], flowerC: ['#e0a02c', '#d0577e', '#efe8dc'] } }, chapmans: { green: .84, ground: { wall: '#b9ae9c' }, under: { shrub: 1.3, sage: 1.1, flower: 1.1, flowerC: ['#e0a02c', '#d0577e', '#efe8dc'] } },
  apostles: { green: .86, under: { grass: 1.1, shrub: 1, sage: .8 } }, sydney: { green: .92 }, atlantic: { green: .97, under: { sage: .3, shrub: .3, grass: 1.1, stones: 1.2 } }, shimanami: { green: .92, under: { sage: .1 } }, cartagena: { green: .8, under: { sage: .2, fern: .4 } }, santorini: { green: .30, ground: { wall: '#eeebe2', town: [.10, .30] } },
  tokyo: { road: { tone: 1.3 }, ground: { town: [0, .8] } }, centralpark: { road: { tone: 1.32 } }, madrid: { road: { tone: 1.12 }, ground: { town: [.06, .8] } }, paris: { ground: { town: [.08, .7] } }, marrakech: { ground: { town: [.04, .3] } },
  snaefell: { green: .98, ground: { turf: '#40591f', dry: '#5d6630' }, under: { shrub: .5, sage: .7, grass: 1.1, sageC: ['#5a4a4e', '#7c6470'] } },
  uyuni: { ground: { turf: '#d8d2c4', dry: '#d2c9b6', soil: '#cfc8ba', rock: '#8d6a52', green: 0, salt: 1, beach: 0 }, under: { grass: 0, sage: 0, shrub: 0, flower: 0, stones: 0 } },
};
/** Not redrawn here: the city ride-throughs with builders of their own (Pittsburgh is being remade on its own branch). */
export const CLASSIC_ONLY = { has: (id) => /^(osnabrueck|pittsburgh|pgh)/.test(id) };
/** Whether this ride is drawn by the engine: on computers, unless the rider chose Classic (Settings, the pause menu, or ?engine=classic). */
export function engineFor(route, settings) {
  const id = route?.id, ask = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('engine'); } catch { return null; } })(), ua = globalThis.navigator?.userAgent || '', phone = /iPhone|iPad|iPod|Android|Mobile/.test(ua) || (/Macintosh/.test(ua) && (globalThis.navigator?.maxTouchPoints || 0) > 1);
  if (!id || CLASSIC_ONLY.has(id) || !(route.sceneUrl || route.scene)) return false; if (ask === 'classic') return false; if (ask === 'new') return true;
  return !phone && settings?.engine !== 'classic';
}
