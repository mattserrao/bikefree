// What the engine's fans wear where: by the warmth at their own height on the mountain, and the country. [fans and animation, 30 Dec 2026] (from a review of our own: T-shirts in the snow,
// the same three costumes everywhere). Only numbers and names; the clothes themselves: js/engine/fans.js.
import { climateOf } from '../world/toolbox/life/figures/climate.js';
import { dressFor } from '../world/toolbox/life/regional-dress.js';

/** A day's warmth at the sea, °C, where climate.js knows no better; 6 are taken off for every kilometre up. */
const WARM = { Iceland: 11, Britain: 15, 'Isle of Man': 14, Belgium: 17, Kenya: 34, Rwanda: 32, Vietnam: 29, Brazil: 28, Mexico: 33, Canada: 21, 'United States': 23, Romania: 24, Montenegro: 26, Slovenia: 23, Croatia: 26, Egypt: 32, 'United Arab Emirates': 33, 'Sri Lanka': 31, Pakistan: 32, Kyrgyzstan: 28, 'Canary Islands': 25 };
export const WEAR = { cold: 5, cool: 13.5 };
/** → (height m, seed 0–1) → 0 summer clothes, 1 long sleeves and trousers, 2 dressed for snow. A scene's own "winter" or "mild" holds for the whole route.        pure */
export function wearOf(scene, country, C = scene.raceDay || {}) {
  if (C.winter) return () => 2; if (C.mild) return () => 1; const own = scene.people?.tempC, t0 = own ?? (WARM[country] != null ? WARM[country] - (scene.season === 'fall' ? 5 : 0) : climateOf(scene).tempC), snow = scene.snowLineM ?? 1e5;
  return (y, seed) => { const t = Math.min(t0 - .006 * Math.max(0, y), y > snow - 150 ? 3 : y > snow - 500 ? 9 : 99) + (seed * 7.77 % 1 - .5) * 5; return t < WEAR.cold ? 2 : t < WEAR.cool ? 1 : 0; };
}
/** One in seven grown-ups in something of the country's own: what the hat is, whether a long skirt or robe goes with it, its colours. */
const LOCAL = { Vietnam: ['cone'], Peru: ['bowler', 'skirt'], Bolivia: ['bowler', 'skirt'], Mexico: ['wide'], Colombia: ['straw'], 'Canary Islands': ['straw'], Morocco: ['wrap', 'robe'], Egypt: ['wrap', 'robe'], 'United Arab Emirates': ['wrap', 'robe'], Switzerland: ['felt'], Austria: ['felt'], Italy: ['straw'], Slovenia: ['felt'], France: ['beret'], Spain: ['beret'], Belgium: ['flat'], Britain: ['flat'], 'Isle of Man': ['flat'],
  Japan: ['band'], Taiwan: ['cone'], Norway: ['wool'], Iceland: ['wool'], Canada: ['bush'], 'United States': ['bush'], Australia: ['bush'], 'New Zealand': ['bush'], 'South Africa': ['bush'], Kenya: ['band', 'cloth'], Rwanda: ['band', 'cloth'], Argentina: ['beret'], Chile: ['beret'], Kyrgyzstan: ['peak'], Pakistan: ['roll', 'robe'], Romania: ['felt'], Montenegro: ['flat'], Greece: ['flat'], 'Sri Lanka': ['band', 'cloth'], Brazil: ['straw'] };
const alp = ['cow', 'banana'], SUIT = { Switzerland: alp, Austria: alp, Slovenia: alp, France: ['cock', 'cow'], Italy: ['banana', 'dino'], Norway: ['polar', 'dino'], Iceland: ['polar', 'dino'], Canada: ['bear', 'dino'], 'United States': ['bear', 'banana'], Japan: ['dino', 'bear'], Spain: ['cow', 'banana'], Britain: ['cow', 'dino'], 'Isle of Man': ['cow', 'banana'], Belgium: ['cock', 'banana'], Romania: ['bear', 'cow'], Portugal: ['cock', 'banana'], Colombia: ['banana', 'dino'], Brazil: ['banana', 'cock'], 'New Zealand': ['cow', 'dino'] };
export function localOf(country) { const q = LOCAL[country], D = dressFor(country); return { hat: q?.[0] || null, long: q?.[1] || null, suits: SUIT[country] || ['dino', 'banana'], tops: D?.shirts || null }; }
