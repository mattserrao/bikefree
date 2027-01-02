// Where am I? The route compiler's chooser: a place (country, state, height, latitude) → one row of the region table, by a ladder that always ends somewhere:
// the place's own set → its family → the biome's plain set (the floor) → nothing. The table is tools/compiler/regions.json, shipped as js/compiler/regions/table.json.

const fits = (row, eleM) => !row.ele || (eleM >= row.ele[0] && eleM < row.ele[1]);
const nearM = (row, lat, lon) => row.near ? Math.hypot((lat - row.near[0]) * 111320, (lon - row.near[1]) * 111320 * Math.cos(lat * Math.PI / 180)) : Infinity;

/** A rough biome from what a browser knows without any land-cover service: latitude, height, country, and (if given) the map's own cover shares. */
export function biomeOf({ lat, lon = 0, eleM = 0, country = '', state = '', cover = {} }) {
  const a = Math.abs(lat), dry = (cover.desert || 0) + (cover.sand || 0) + (cover.rock || 0) * .5;
  const DESERT = /^(EG|LY|SA|AE|OM|QA|KW|BH|YE|JO|IQ|NE|TD|ML|MR|EH|DZ|US-AZ|US-NV|US-NM|US-UT|AU-NT|CL-AN|CL-AT|NA|BW|PK-BA|IR|TM|UZ)$/, STEPPE = /^(KZ|MN|KG|US-KS|US-NE|US-SD|US-ND|US-OK|US-WY|US-MT|CA-SK|CA-MB|UA|AR-Z|AR-U|AR-LP)$/, MED = /^(ES|PT|IT|GR|HR|ME|AL|MT|CY|TR|LB|IL|PS|SY|MA|TN|MC|US-CA|CL|ZA-WC|AU-WA|AU-SA|FR-PAC|FR-OCC|FR-20R)$/;
  const treeline = Math.max(600, 4100 - a * 47);   // (about 2,000 m at 45°, 3,600 m near the equator, 1,000 m at 66°)
  if (eleM > treeline - 500 && eleM > 900) return 'alpine';
  if (DESERT.test(state) || DESERT.test(country) || dry > .45 || (state === 'US-TX' && lon < -100.5) || state === 'IN-RJ' || state === 'IN-GJ') return 'desert';
  if (a < 23.5) return eleM > 1200 ? 'temperate' : 'tropical';   // (a tropical highland: Oaxaca, Bogotá, the Kenyan highlands are not jungle)
  if (a > 60 || (a > 55 && /^(CA|RU|FI|SE|NO|US)$/.test(country))) return 'boreal';
  if (STEPPE.test(state) || STEPPE.test(country)) return 'steppe';
  if ((MED.test(state) || MED.test(country)) && a < 46) return 'mediterranean';
  return 'temperate';
}
export const treelineAt = (lat) => Math.max(600, 4100 - Math.abs(lat) * 47);

/**
 * chooseRegion(table, { country, state, eleM, lat, lon, biome }) → { row, level: 'own' | 'family' | 'floor' | 'nothing', family, biome }
 * row is null at level 'nothing'. Pure.
 */
export function chooseRegion(table, at) {
  const { country, state, eleM = 0, lat = 0, lon = 0 } = at, biome = at.biome || biomeOf(at), rows = table.rows, byId = new Map(rows.map((r) => [r.id, r]));
  // 1. its own set: a row made for this place. The nearest 'near' wins, then a state's row over a country's, then the narrower height band.
  let best = null, score = -1;
  for (const r of rows) {
    if (r.floor || !fits(r, eleM)) continue;
    const st = state && r.where.includes(state), co = r.where.includes(country); if (!st && !co) continue;
    if (r.near && nearM(r, lat, lon) > r.near[2]) continue;
    const s = (r.near ? 8 : 0) + (st ? 4 : 0) + (r.ele ? 2 : 0) + (co ? 1 : 0);
    if (s > score) { score = s; best = r; }
  }
  const famOf = () => { for (const [k, f] of Object.entries(table.families)) if (state && (f.states || []).includes(state)) return k; for (const r of rows) if (!r.floor && (r.where.includes(state) || r.where.includes(country))) return r.family; for (const [k, f] of Object.entries(table.families)) if (f.countries.includes(country)) return k; return null; };
  const family = best ? best.family : famOf();
  if (best) return { row: best, level: best.builtFor === 'family' ? 'family' : 'own', family, biome };
  // 2. its family: a neighbour's set of the same way of building
  const order = (family && table.families[family]?.order || []).map((id) => byId.get(id)).filter(Boolean);
  // (a row for one kind of country, 'biomes', serves only that; the family's general rows the rest)
  const open_ = order.filter((r) => !r.biomes || r.biomes.includes(biome)), kin = open_.find((r) => fits(r, eleM)) || open_[0] || order[0];
  if (kin) return { row: kin, level: 'family', family, biome };
  // 3. the floor: the biome's plain set
  const floor = byId.get(table.floor?.[biome]) || byId.get(table.floor?.temperate);
  return floor ? { row: floor, level: 'floor', family, biome } : { row: null, level: 'nothing', family, biome };
}
