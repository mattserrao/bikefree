// Who is in the kit: a rider's size, shape and hair. [rider body, 30 Dec 2026] (owner: "allow a profile to set height", "gender", hair "length, style, color"; "keep this simple"; weight changes nothing)
// Yours from your profile, the other riders' from their names; js/world/rider.js setBody wears it (the hair: js/world/rider-hair.js). Rider and bike are sized together, so the fit is always right.

import { KIT_ITEMS } from './catalog.js';

/** The height the rider's model stands for, cm, and how far a rider may be from it. */
export const MODEL_CM = 178, SCALE = [.84, 1.14];
export const HAIR_STYLES = [['', 'Cropped'], ['short', 'Short'], ['curls', 'Curls'], ['afro', 'Afro'], ['bob', 'Bob'], ['shoulder', 'Long'], ['ponytail', 'Ponytail'], ['bun', 'Bun'], ['braid', 'Braid'], ['plaits', 'Plaits']];
/** [new riders, 2 Jan 2027] The eight people to ride as (js/world/rider-look.js): id, name, sex; and what may be chosen of them. */
export const FACES = [['m1', 'Marco', 'man'], ['m2', 'Anders', 'man'], ['m3', 'Kenji', 'man'], ['m4', 'Samuel', 'man'], ['f1', 'Freya', 'woman'], ['f2', 'Clara', 'woman'], ['f3', 'Linh', 'woman'], ['f4', 'Amara', 'woman']];
export const BUILDS = [['slim', 'Slim', -1], ['', 'Medium', 0], ['strong', 'Strong', 1]], BEARD_STYLES = [['', 'None'], ['stubble', 'Stubble'], ['short', 'Short'], ['full', 'Full']], HEADWEAR = [['', 'Helmet'], ['cap', 'Cap'], ['bare', 'Nothing']], SOCK_HEIGHTS = [['low', 'Ankle'], ['', 'Mid calf'], ['high', 'High']];
const has = (L, k) => L.some(([q]) => q && q === k);
/** Who a profile rides as: his choice, or by the gender he gave.        pure */
export const faceOf = (p) => (has(FACES, p?.face) ? p.face : p?.gender === 'female' ? 'f2' : 'm1');
export const HAIR_COLORS = [['black', 'Black', '#17120f'], ['dark', 'Dark brown', '#3a2417'], ['brown', 'Brown', '#6f4526'], ['red', 'Red', '#9a3f1c'], ['blonde', 'Blonde', '#cfa35c'], ['grey', 'Grey', '#9b9893']];
const cssOf = Object.fromEntries(HAIR_COLORS.map(([k, , c]) => [k, c])), SHAPE = { male: 'man', female: 'woman' };
export const scaleOf = (cm) => (cm > 0 ? Math.max(SCALE[0], Math.min(SCALE[1], cm / MODEL_CM)) : 1);
/** A profile's body: { scale, shape: 'man' | 'woman' | 'neutral', hair: a style or '', color: css }        pure */
export function bodyOf(p) {
  const face = faceOf(p), hair = has(HAIR_STYLES, p?.hair) ? p.hair : '', chosen = hair || (p?.hairColor && p.hairColor !== 'dark') || p?.hairSet;      // (a profile begins as dark brown without having asked for it: until a style or a colour is chosen, his own)
  return { scale: scaleOf(p?.heightCm), shape: p?.face ? FACES.find(([k]) => k === face)[2] : SHAPE[p?.gender] || 'neutral', face, build: BUILDS.find(([k]) => k === (p?.build || ''))?.[2] || 0, beard: has(BEARD_STYLES, p?.beard) ? p.beard : '', hair, color: chosen ? cssOf[p?.hairColor] || cssOf.dark : null,
    headwear: has(HEADWEAR, p?.headwear) ? p.headwear : '', noGlasses: !!p?.noGlasses, socks: has(SOCK_HEIGHTS, p?.socks) ? p.socks : '' };
}

// the women's names among the race's riders (js/race/field.js FIRST)
const WOMEN = new Set(['Anouk', 'Nolwenn', 'Soizic', 'Klervi', 'Rozenn', 'Enora', 'Léa', 'Inès', 'Zoé', 'Élise', 'Bleuenn', 'Tifenn', 'Gwen', 'Katell', 'Armel']), EITHER = /^(Sam|Morgan)\b/;
const hash = (s, k) => { let h = 2166136261 ^ k; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822507); h ^= h >>> 13; return (h >>> 0) / 4294967296; };
/** Another rider's body, always the same for the same name (or id): a real spread of heights; named: is it a name, or only an id (then either).        pure */
export function bodyFor(who, named = true) {
  const r = (k) => hash(who, k), woman = named && !EITHER.test(who) ? WOMEN.has(String(who).split(' ')[0]) : r(1) < .45, z = (r(2) + r(3) + r(4) - 1.5) * 1.7, cm = woman ? 167 + 6.5 * z : 179 + 7 * z, h = r(5);
  const hair = woman ? (h < .30 ? 'ponytail' : h < .46 ? 'braid' : h < .58 ? 'shoulder' : h < .74 ? 'bun' : h < .84 ? 'bob' : h < .91 ? 'plaits' : h < .95 ? 'short' : h < .98 ? 'curls' : '') : h < .40 ? 'short' : h < .52 ? 'curls' : h < .58 ? 'shoulder' : h < .62 ? 'bun' : h < .65 ? 'ponytail' : '', c = r(6), f = (woman ? 'f' : 'm') + (1 + Math.floor(r(8) * 4)), b = r(9), dark = f[1] > 2;
  return { scale: scaleOf(cm), shape: woman ? 'woman' : 'man', face: f, build: Math.round((r(10) + r(11) - 1) * 12) / 10, beard: woman || b < .55 ? '' : b < .78 ? 'stubble' : b < .92 ? 'short' : 'full', hair: f[1] === '4' && (hair === 'short' || hair === 'curls') ? (r(14) < .5 ? 'afro' : 'curls') : hair, headwear: '', noGlasses: r(12) < .22, socks: ['low', '', '', 'high'][Math.floor(r(13) * 4)],
    color: cssOf[dark ? (c < .78 ? 'black' : c < .94 ? 'dark' : 'grey') : c < .16 ? 'black' : c < .46 ? 'dark' : c < .72 ? 'brown' : c < .80 ? 'red' : c < .94 ? 'blonde' : 'grey'] };
}
const SKINS = KIT_ITEMS.filter((i) => i.slot === 'skin').map((i) => i.color);
/** Another rider's skin tone where his kit is somebody else's (a team's): always the same for a name.        pure */
export const skinFor = (who) => SKINS[Math.floor(hash(who, 7) * SKINS.length)];
