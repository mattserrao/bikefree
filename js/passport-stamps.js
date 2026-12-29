// [passport, 27 Dec 2026] The passport's stamps (js/app/passport-ui.js): one per country, drawn as ink — a shape and an ink of
// its own, the country's name, the day of the first ride there and a small drawing. Not ridden yet: the same stamp as a
// dashed outline. Pure: SVG as text, a 120 × 120 box.

/** Each country's drawing, on a 48 × 32 box, in lines (S: strokes, F: filled). */
const S = (d) => `<path d="${d}"/>`, F = (d) => `<path class="f" d="${d}"/>`, C = (x, y, r, f = '') => `<circle cx="${x}" cy="${y}" r="${r}"${f && ' class="f"'}/>`;
export const MOTIFS = {
  US: S('M2 24h44M13 29V4M17 29V4M31 29V4M35 29V4M13 9h4M13 16h4M31 9h4M31 16h4M2 14Q9 12 13 5M17 5Q24 34 31 5M35 5Q39 12 46 14M7 13v11M21 16v8M24 19v5M27 16v8M41 13v11'),   // a suspension bridge
  MC: S('M4 22h40l-5 7H10zM22 22V3M22 4L8 19h14M25 7l13 12H25') + S('M2 31q4-2 8 0t8 0t8 0t8 0t8 0'),   // a yacht
  FR: S('M24 2v4M22 6h4M22.500 6Q21 20 13 30M25.500 6Q27 20 35 30M19 17h10M17 22h14M19 30q5-7 10 0M10 30h11M27 30h11'),   // an iron tower
  DE: S('M6 30h36M8 27h32M7 12h34M9 8h30v4M11 12v15M17 12v15M22 12v15M26 12v15M31 12v15M37 12v15M19 8V5h10v3'),   // a gate of columns
  IT: S('M2 29q12-9 24-4t20-3') + F('M10 23Q6 14 10 3q4 11 0 20zM17 21Q13 13 17 5q4 9 0 16z') + S('M29 23v-9h11v8M28 14l6.500-5 6.500 5M33 22v-4h3v4'),   // cypresses, a farmhouse
  IC: S('M3 29L18 9h9l18 20zM18 9q4 4 9 0M21 13l-3 7M26 14l4 8M22 5q-3-2 0-4M26 5q3-2 1-4'),   // a volcano
  VN: S('M3 24q3-15 8-15t7 15M17 20Q20 4 26 4t8 20M33 18q3-9 6-9t6 15') + S('M12 27h16q-2 4-8 4t-8-4zM20 27v-3') + S('M2 24h8M30 28h16'),   // towers of rock, a sampan
  IS: S('M2 6h13M33 6h13M15 6v20M33 6v20M19 6v19M24 6v20M29 6v19M9 6l3 20M39 6l-3 20M8 29q4-3 8 0t8 0t8 0t8 0'),   // a wide waterfall
  KE: S('M5 30h38M24 30V17M24 22L14 13M24 21l10-8') + F('M6 13q3-7 12-7 6-4 13 0 9 0 11 7-18 3-36 0z'),   // an acacia
  RW: S('M2 29Q10 12 18 22 25 6 33 20q5-7 13 9zM9 25q6-3 12 0M25 22q6-3 13 1') + C(38, 8, 4),   // a thousand hills
  BX: S('M2 27q9-2 11-6 2-17 9-17 6 0 9 17 5-6 15-4M2 30q5-2 9 0t9 0t9 0t9 0t8 0') + C(39, 8, 4),   // the sugar loaf
  GB: S('M19 30V10h10v20M17 30h14M18 10l1-3h10l1 3M20 7l4-6 4 6M24 13v3l2 1') + C(24, 15.5, 3.6) + S('M22 21v7M26 21v7'),   // a clock tower
  CO: S('M24 30Q22 18 24 8M10 30Q9 22 10 15M38 30q1-9 0-14') + S('M24 8q-7-5-10 1M24 8q7-5 10 1M24 8q-3-7-8-5M24 8q3-7 8-5M10 15q-5-3-7 1M10 15q5-3 7 1M38 16q-5-3-7 1M38 16q5-3 7 1') + S('M3 30h42'),   // wax palms
  BO: S('M2 22h44M2 30l10-8M17 30l3-8M31 30l-3-8M46 30l-10-8M4 26h40') + C(24, 12, 6) + S('M24 2v2M13 12h2M33 12h2M16 5l2 2M32 5l-2 2'),   // the salt flat's tiles
  PE: S('M3 29L16 12l5 6L30 3l15 26M9 29v-4h7v4M16 25v-4h8v4M24 21h7v8M27 9l3 3 3-3'),   // a peak, terraces
  ES: S('M16 30l3-17h10l3 17zM18 13q6-7 12 0M22 30v-6h4v6') + S('M24 12L10 3M24 12l14-9M24 12L12 23M24 12l12 11M10 3l3 5M38 3l-5 3M12 23l5-1M36 23l-2-5'),   // a windmill
  JP: S('M4 6q20 4 40 0M8 12h32M13 8v22M35 8v22M24 8v4M10 30h6M32 30h6'),   // a torii
  GR: S('M5 30h38M8 27h32M7 11h34L24 2zM10 11v16M16 11v16M21 11v16M27 11v16M32 11v16M38 11v16'),   // a temple
  NZ: S('M8 30Q22 24 38 4M14 27l-3-8M18 24.500L14 14M23 21L19 9M28 16L25 6M32 11.500L30 4M16 26l9 3M21 22.500l12 4M26 18l12 3M31 13l10 2M35 8l7 0'),   // a fern
  NO: S('M2 24L12 5l8 19M28 24L38 3l8 21M9 11l3 2 3-2M35 9l3 3 3-3') + S('M2 27q4-2 8 0t8 0t8 0t8 0t8 0M16 31h16M20 24q4-4 8 0'),   // a fjord
  CH: S('M4 30L23 3l3 5 5 4 13 18M23 3l-2 10 4 5-3 7M17 12l4 1M31 12l-6 6'),   // a horned peak
  AT: S('M4 16L24 4l20 12M9 14v16h30V14M9 21h30M14 21v4M19 21v4M24 21v4M29 21v4M34 21v4M21 16h6M9 25h30M20 10h8'),   // a mountain hut
  ZA: S('M2 28l9-7 3-12h21l3 12 8 7zM14 9l3 11M21 9l1 12M28 9v11M33 9l-2 11M8 5q4-3 8 0 6-4 12 0 5-3 10 0'),   // the table and its cloth
  CL: S('M2 30l9-11 4 3 3-18 4 14 4-16 4 15 4-10 3 14 9 9zM18 12l2 2M26 10l2 2M34 14l2 2'),   // three towers
  BE: S('M18 30V12h12v18M18 12l2-5h8l2 5M22 7l2-6 2 6M22 17h4M22 22h4M4 30V20l4-4 4 4v10M36 30V20l4-4 4 4v10M2 30h44') + C(24, 14.500, 1.200),   // a belfry, gabled houses
  RO: S('M8 30V14h8v16M16 30V18h14v12M30 30V9h9v21M6 14l6-9 6 9zM28 9l6.500-8L41 9zM21 30v-6h4v6M34 14v3M12 18v3M3 30h42'),   // a castle
  CA: S('M12 30V4M12 6l-5 6h10zM12 11l-7 8h14zM12 17L3 26h18z') + S('M22 28l8-16 4 5 4-9 9 20M27 18l3 2 2-3M35 14l3 2 2-3'),   // a spruce, the Rockies
  PK: S('M2 30L15 13l4 5L29 4l17 26M25 10l4 3 4-3M12 17l3 2 2-3') + S('M8 4a5 5 0 1 0 5 6 4 4 0 0 1-5-6z'),   // high peaks, a crescent
  KG: S('M7 29V17h34v12zM7 17Q14 6 21 5h6q7 1 14 12M20 5q4-3 8 0M21 29v-9h6v9M7 21l4-4 4 4 4-4M29 17l4 4 4-4 4 4M3 29h42'),   // a yurt
  LK: S('M24 30V15M24 20Q10 20 8 8q14-1 16 12zM24 18Q26 6 39 5q1 12-15 13zM24 15q-5-8 0-13 5 5 0 13M12 11q7 2 12 9M35 8q-7 3-11 10'),   // two leaves and a bud
  AE: S('M2 30Q14 14 26 20q9-9 20-2v12zM26 20q-3 6 2 10') + C(12, 8, 4.5) + S('M12 1v1M5 8H4M20 8h-1'),   // dunes
  ME: S('M4 25h40M13 25V14h12v11M12 14l7-5 7 5M27 25V10h6v15M26 10l4-7 4 7M18 25v-5h3v5M30 13v3M6 28q4-2 8 0t8 0t8 0t8 0M12 31h24'),   // a church on its island
  AR: S('M2 30l8-10 4 3 6-10 3 4 4-15 4 13 3-4 5 11 7 8M24 14l3 2 2-3') + S('M2 7h10M5 4h12'),   // a needle of granite
  AU: S('M3 27h42M8 27Q9 13 20 8q1 10-3 19M17 27Q19 12 31 5q2 12-4 22M27 27q3-10 13-14 1 8-3 14M5 31h38'),   // shells on a harbour
  TW: S('M16 30V22h16v8M12 22q12-3 24 0M17 20v-5h14v5M14 15q10-3 20 0M19 13V9h10v4M16 9q8-2 16 0M24 7V1M22 30v-4h4v4M8 30h32'),   // a pagoda
  IM: C(24, 16, 13) + C(24, 16, 9.500) + C(24, 16, 1.800) + S('M24 6.500v19M14.500 16h19M17.300 9.300l13.400 13.400M30.700 9.300L17.300 22.700M10 31h28M15 31l9-15 9 15'),   // a water wheel
  MA: S('M7 30V3h34v27M14 30V18q-3-4 0-8 4-6 10-6t10 6q3 4 0 8v12M18 30V18q-2-3 0-6 3-4 6-4t6 4q2 3 0 6v12M4 30h40'),   // a horseshoe arch
  MX: S('M4 30h40M10 30V16h28v14M10 16l14-6 14 6M20 30v-8q4-5 8 0v8M13 16V5h4v9M31 14V5h4v11M13 5l2-3 2 3M31 5l2-3 2 3') + C(24, 16, 2) + S('M2 9q5 3 9 0M37 9q5 3 9 0'),   // a church of two towers, cut paper
  EG: S('M2 29L17 7l15 22zM17 7l4 22M27 21l7-9 12 17H32M2 29h44') + C(39, 6, 3.5),   // pyramids
  BR: S('M20 30l2-18h6l2 18zM21 12V7h8v5M20 7l5-4 5 4M20.500 24h9M21.300 18h7.400M12 30h26M17 9L6 6M17 11L6 14M33 9l11-3M33 11l11 3M3 31q4-2 8 0'),   // a lighthouse
};
/** Inks for a stamp on cream paper. */
export const INKS = ['#1f3f8f', '#9b1c2e', '#1d6b45', '#5b2a7d', '#24292f', '#a2470f'];

const hash = (s) => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h = Math.imul(h ^ (h >>> 13), 0x5bd1e995); return (h ^ (h >>> 15)) >>> 0; };
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
/** How a country's stamp looks, always the same: { shape, ink, tilt }. A long name needs a round one (it runs along the edge). */
export function lookOf(code, name) {
  const h = hash(`${code}·${name}`), round = name.length > 8;
  return { shape: round ? ['circle', 'scallop'][h % 2] : ['circle', 'rect', 'octagon', 'scallop', 'rect', 'hexagon'][h % 6], ink: INKS[(h >>> 5) % INKS.length], tilt: ((h >>> 9) % 15) - 7 };
}
const poly = (n, r, turn = 0) => Array.from({ length: n }, (_, i) => { const a = (i / n) * 2 * Math.PI + turn; return `${(60 + r * Math.cos(a)).toFixed(1)},${(60 + r * Math.sin(a)).toFixed(1)}`; }).join(' ');
const OUT = {
  circle: `<circle cx="60" cy="60" r="55" stroke-width="2.6"/><circle cx="60" cy="60" r="38.500" stroke-width="1"/>`,
  scallop: `<polygon points="${Array.from({ length: 72 }, (_, i) => { const a = (i / 72) * 2 * Math.PI, r = i % 2 ? 56.5 : 52.5; return `${(60 + r * Math.cos(a)).toFixed(1)},${(60 + r * Math.sin(a)).toFixed(1)}`; }).join(' ')}" stroke-width="2"/><circle cx="60" cy="60" r="38.500" stroke-width="1"/>`,
  rect: `<rect x="6" y="17" width="108" height="86" rx="7" stroke-width="2.6"/><rect x="10.500" y="21.500" width="99" height="77" rx="4" stroke-width="1"/>`,
  octagon: `<polygon points="${poly(8, 57, Math.PI / 8)}" stroke-width="2.6"/><polygon points="${poly(8, 52, Math.PI / 8)}" stroke-width="1"/>`,
  hexagon: `<polygon points="${poly(6, 58)}" stroke-width="2.6"/><polygon points="${poly(6, 53)}" stroke-width="1"/>`,
};
/**
 * A country's stamp. `date`: the text of the first ride's day (none: not ridden yet — a dashed outline, no words: menu clean-up, 29 Dec 2026).
 * `uid`: something of its own on the page (the arcs its words run along).
 */
export function stampSvg({ code, name, date = null, uid = code }) {
  const L = lookOf(code, name), NAME = esc(name.toLocaleUpperCase()), round = L.shape === 'circle' || L.shape === 'scallop', id = `ps-${uid}`;
  const words = date ? esc(date.toLocaleUpperCase()) : '', size = round ? Math.min(10.8, 112 / (name.length * 0.76)) : Math.min(15, { rect: 86, octagon: 62, hexagon: 60 }[L.shape] / (name.length * 0.76));
  const art = `<g transform="translate(${round ? '36 41' : L.shape === 'rect' ? `31.2 ${date ? 42.5 : 49}` : `33.6 ${date ? 42 : 48}`}) scale(${round ? 1 : L.shape === 'rect' ? 1.2 : 1.1})" stroke-width="1.350" class="pm">${MOTIFS[code] || MOTIFS.IM}</g>`;
  const text = round
    ? `<path id="${id}a" d="M18 60a42 42 0 0 1 84 0" stroke="none"/><path id="${id}b" d="M11.500 60a48.500 48.500 0 0 0 97 0" stroke="none"/><text style="font-size:${size.toFixed(1)}px"><textPath href="#${id}a" startOffset="50%">${NAME}</textPath></text>${words && `<text style="font-size:9.500px"><textPath href="#${id}b" startOffset="50%">${words}</textPath></text>`}`
    : `<text x="60" y="${L.shape === 'rect' ? 36 : 34}" style="font-size:${size.toFixed(1)}px">${NAME}</text>${words && `<text x="60" y="${L.shape === 'rect' ? 93 : 92}" style="font-size:9.500px">${words}</text>`}`;
  return `<svg class="p-stamp ${date ? 'inked' : 'blank'}" viewBox="0 0 120 120" aria-hidden="true" style="--ink-c:${L.ink};--tilt:${date ? L.tilt : 0}deg">${OUT[L.shape]}${text}${art}</svg>`;
}
