// Race-day boards that belong to their place: the route's name, its region, its country's flag and the country's own cheers, in the country's colours
// (bikefree blue always among them). [race-day boards, 21 Dec 2026] (owner: "create route / region specific board messages … rotate these in to add
// variety and anchor them in the worlds"; his choices: route names, region name, country flag, country slogans; about half the boards; colours by region)
//
//   const atlas = boardAtlas({ title: 'Stelvio', region: 'South Tyrol, Italy' }, flagCanvas)   → { canvas, cells, logo: [cell…], message: [cell…] }
//   (flagCanvas(spec) → a 64 × 48 canvas of one flag, race-day.js's flag painter; the boards' cells are 256 × 128 px, a 2.4 m × 1.2 m panel)
export const BLUE = '#2563eb';
// country → its boards: its name in its own language, colours (bikefree blue added), the flag (race-day.js flag specs), its cheers (short; as fans write them)
export const COUNTRIES = {
  Egypt: { name: 'EGYPT', colors: ['#c8102e', '#1d2430', '#c09300', '#f2efe6'], flag: ['eg', '#ce1126', '#f4f5f0', '#0c0c0c'], cheers: ['YALLA!', 'YALLA YALLA', 'YA MASR!', 'BRAVO!'] },
  Monaco: { name: 'MONACO', colors: ['#ce1126', '#f2efe6', '#1d2430'], flag: ['h', '#ce1126', '#f7f7f5'], cheers: ['ALLEZ ALLEZ', 'DAGHE MUNEGU', 'COURAGE !'] },
  Italy: { name: 'ITALIA', colors: ['#0f8a4a', '#c8282e', '#f2efe6', '#1d2430'], flag: ['v', '#008c45', '#f4f5f0', '#cd212a'], cheers: ['FORZA RAGAZZI', 'DAI DAI DAI', 'VAI!', 'FORZA!'] },
  France: { name: 'FRANCE', colors: ['#1f3a8a', '#d8323a', '#f2efe6', '#1d2430'], flag: ['v', '#0055a4', '#f4f5f0', '#ef4135'], cheers: ['ALLEZ ALLEZ', 'VIVE LE VÉLO', 'ALLEZ LA FRANCE', 'COURAGE !'] },
  Spain: { name: 'ESPAÑA', colors: ['#c8202e', '#f2b81e', '#1d2430', '#f2efe6'], flag: ['h', '#c60b1e', '#ffc400', '#ffc400', '#c60b1e'], cheers: ['¡VAMOS!', '¡ÁNIMO!', '¡VENGA, VENGA!', '¡A POR ELLOS!'] },
  Switzerland: { name: 'SCHWEIZ · SUISSE', colors: ['#d52b1e', '#f2efe6', '#1d2430', '#0f8a4a'], flag: ['ch'], cheers: ['HOPP SCHWIIZ', 'HOPP HOPP', 'ALLEZ LA SUISSE', 'FORZA SVIZZERA'] },
  Austria: { name: 'ÖSTERREICH', colors: ['#c8102e', '#f2efe6', '#1d2430', '#2f6f4a'], flag: ['h', '#c8102e', '#f4f5f0', '#c8102e'], cheers: ['AUF GEHT’S!', 'HOPP HOPP', 'SERVUS!', 'ZIEH!'] },
  Belgium: { name: 'BELGIË', colors: ['#1d2430', '#f2c818', '#d8262e', '#f2efe6'], flag: ['v', '#1a1a1a', '#fdda24', '#ef3340'], cheers: ['ALLEZ ALLEZ', 'HUP HUP', 'VLAANDEREN!', 'ALLEZ BELGIQUE'] },
  Bolivia: { name: 'BOLIVIA', colors: ['#d52b1e', '#f2c818', '#007a3d', '#1d2430'], flag: ['h', '#d52b1e', '#f9e300', '#007934'], cheers: ['¡VAMOS BOLIVIA!', '¡FUERZA!', '¡ARRIBA!', '¡DALE!'] },
  Canada: { name: 'CANADA', colors: ['#d52b1e', '#f2efe6', '#1d2430', '#2f6f4a'], flag: ['ca'], cheers: ['GO CANADA GO', 'ALLEZ CANADA', 'GIVE’ER!', 'LET’S GO!'] },
  Chile: { name: 'CHILE', colors: ['#d52b1e', '#0039a6', '#f2efe6', '#1d2430'], flag: ['cl'], cheers: ['¡VAMOS CHILE!', '¡CHI CHI CHI, LE LE LE!', '¡FUERZA!', '¡DALE!'] },
  Argentina: { name: 'ARGENTINA', colors: ['#75aadb', '#f2efe6', '#f2b21c', '#1d2430'], flag: ['ar'], cheers: ['¡VAMOS ARGENTINA!', '¡AGUANTE!', '¡DALE, DALE!', '¡FUERZA!'] },
  Colombia: { name: 'COLOMBIA', colors: ['#f2c818', '#003893', '#ce1126', '#1d2430'], flag: ['co'], cheers: ['¡VAMOS COLOMBIA!', '¡QUÉ VIVA COLOMBIA!', '¡DALE, DALE!', '¡ÁNIMO!'] },
  Greece: { name: 'ΕΛΛΑΔΑ', colors: ['#0d5eaf', '#f2efe6', '#1d2430', '#2f6f9a'], flag: ['gr'], cheers: ['ΠΑΜΕ ΕΛΛΑΔΑ', 'ΕΛΑ!', 'ΠΑΜΕ!', 'ΜΠΡΑΒΟ!'] },
  'Isle of Man': { name: 'ELLAN VANNIN', colors: ['#cf142b', '#f2efe6', '#1d2430', '#2f5f44'], flag: null,   // (visual review, 21 Dec: owner — no Manx emblem on the boards; drawn small it read as a swastika)
    cheers: ['ELLAN VANNIN', 'TRAA DY LIOOAR', 'GO ON!', 'DIG IN!'] },
  Japan: { name: '日本', colors: ['#bc002d', '#f2efe6', '#1f2a4a', '#1d2430'], flag: ['jp'], cheers: ['がんばれ！', '頑張れ日本', 'ファイト！', 'いけいけ！'] },
  Vietnam: { name: 'VIỆT NAM', colors: ["#da251d", "#ffcd00", "#1d2430", "#f2efe6"], flag: ['vn'], cheers: ["CỐ LÊN!", "VIỆT NAM CỐ LÊN", "NHANH LÊN!", "TUYỆT VỜI!"] },
  Iceland: { name: 'ÍSLAND', colors: ["#02529c", "#dc1e35", "#f2efe6", "#1d2430"], flag: ['is'], cheers: ["ÁFRAM ÍSLAND", "KOMA SVO!", "ÁFRAM!", "HÚ!"] },
  Kenya: { name: 'KENYA', colors: ["#006600", "#bb0000", "#1a1a1a", "#f2efe6"], flag: ['ke'], cheers: ["TWENDE!", "HARAKA!", "KENYA MOJA", "HONGERA!"] },
  Rwanda: { name: 'RWANDA', colors: ["#00a1de", "#fad201", "#20603d", "#1d2430"], flag: ["h", "#00a1de", "#00a1de", "#fad201", "#20603d"], cheers: ["KOMEZA!", "RWANDA!", "TURI KUMWE", "AMASHYI!"] },
  Mexico: { name: 'MÉXICO', colors: ['#006847', '#ce1126', '#f0901c', '#1d2430'], flag: ['v', '#006847', '#f2f2ee', '#ce1126'], cheers: ['¡VAMOS!', '¡ÁNDALE!', '¡ÓRALE!', '¡VENGA!'] },
  Brazil: { name: 'BRASIL', colors: ["#009739", "#fedd00", "#012169", "#1d2430"], flag: ['br'], cheers: ["VAI BRASIL!", "BORA BORA!", "FORÇA!", "VAMOS!"] },
  Britain: { name: 'GREAT BRITAIN', colors: ["#012169", "#c8102e", "#f2efe6", "#1d2430"], flag: ['gb'], cheers: ["GO ON!", "DIG IN!", "COME ON!", "KEEP GOING!"] },
  'Canary Islands': { name: 'CANARIAS', colors: ['#0768a9', '#fcd116', '#1d2430', '#f2f2ee'], flag: ['v', '#f2f2ee', '#0768a9', '#fcd116'], cheers: ['¡VAMOS!', '¡ÁNIMO!', '¡VENGA, VENGA!', '¡CANARIAS!'] },
  Morocco: { name: 'المغرب', colors: ['#c1272d', '#006233', '#f2efe6', '#1d2430'], flag: ['ma'], cheers: ['DIMA MAGHRIB', 'YALLA!', 'ALLEZ LE MAROC', 'يلا'] },
  'New Zealand': { name: 'AOTEAROA', colors: ['#1d2430', '#f2efe6', '#00247d', '#cc142b'], flag: ['nz'], cheers: ['KIA KAHA', 'KIA KAHA AOTEAROA', 'GO KIWIS', 'CHUR!'] },
  Norway: { name: 'NORGE', colors: ['#ba0c2f', '#00205b', '#f2efe6', '#1d2430'], flag: ['no'], cheers: ['HEIA NORGE!', 'HEIA HEIA', 'STÅ PÅ!', 'KOM IGJEN!'] },
  Peru: { name: 'PERÚ', colors: ['#d91023', '#f2efe6', '#1d2430', '#2f6f4a'], flag: ['v', '#d91023', '#f4f5f0', '#d91023'], cheers: ['¡ARRIBA PERÚ!', '¡VAMOS PERÚ!', '¡FUERZA!', '¡DALE!'] },
  Romania: { name: 'ROMÂNIA', colors: ['#002b7f', '#fcd116', '#ce1126', '#1d2430'], flag: ['v', '#002b7f', '#fcd116', '#ce1126'], cheers: ['HAI ROMÂNIA!', 'HAI, HAI!', 'BRAVO!', 'HAIDE!'] },
  'South Africa': { name: 'SOUTH AFRICA', colors: ['#007a4d', '#ffb612', '#de3831', '#1d2430'], flag: ['za'], cheers: ['MOOI SO!', 'LEKKER!', 'GO SOUTH AFRICA', 'JY KAN!'] },
  Taiwan: { name: '台灣', colors: ['#d81e05', '#000095', '#f2efe6', '#1d2430'], flag: null, cheers: ['台灣加油', '加油！', '加油加油', 'JIA YOU!'] },
  'United States': { name: 'USA', colors: ['#b22234', '#3c3b6e', '#f2efe6', '#1d2430'], flag: ['us'], cheers: ['GO USA', 'U-S-A!', 'LET’S GO!', 'DIG DEEP'] },
  'United Arab Emirates': { name: 'الإمارات', colors: ['#00732f', '#c8202a', '#f2efe6', '#1d2430'], flag: ['ae'], cheers: ['YALLA!', 'YALLA YALLA', 'MABROUK!', 'يلا'] },
  'Sri Lanka': { name: 'SRI LANKA', colors: ['#8d153a', '#ffbe29', '#00534e', '#1d2430'], flag: ['lk'], cheers: ['JAYAWEWA!', 'GO SRI LANKA', 'HILL COUNTRY', 'KEEP GOING!'] },
  Montenegro: { name: 'CRNA GORA', colors: ['#c40308', '#d3ae3b', '#1f4f7a', '#1d2430'], flag: ['me'], cheers: ['IDEMO!', 'AJDE, AJDE!', 'BRAVO!', 'GORE!'] },
  Australia: { name: 'AUSTRALIA', colors: ['#00843d', '#ffcd00', '#012169', '#1d2430'], flag: ['au'], cheers: ['AUSSIE AUSSIE AUSSIE', 'C’MON AUSSIE', 'GO HARD!', 'GOOD ON YA!'] },
  Pakistan: { name: 'PAKISTAN', colors: ['#0f6b3c', '#f2efe6', '#e07a2c', '#1f8f9a'], flag: ['pk'], cheers: ['SHABASH!', 'CHALO CHALO', 'ZABARDAST!', 'SHABASH SHABASH'] },
  Kyrgyzstan: { name: 'КЫРГЫЗСТАН', colors: ['#d8262c', '#f2c818', '#f2efe6', '#2f6f9a'], flag: ['kg'], cheers: ['АЛГА!', 'АЛГА, АЛГА!', 'АЗАМАТ!', 'ALGA!'] },
};
const ALIAS = { 'sierra-nevada': 'United States', 'French Alps': 'France', USA: 'United States', 'U.S.A.': 'United States' };

/** A scene's country from its region line ("Lago di Como, Lombardy, Italy" → Italy). */
export function countryOf(region = '') { const last = region.split(',').pop().trim(); return ALIAS[last] || last; }

const lum = (hex) => { const n = parseInt(hex.slice(1), 16), r = (n >> 16) / 255, g = (n >> 8 & 255) / 255, b = (n & 255) / 255; return .2126 * r + .7152 * g + .0722 * b; };
const tint = (hex, k) => { const n = parseInt(hex.slice(1), 16), c = [(n >> 16), (n >> 8 & 255), (n & 255)].map((v) => Math.round(v + (255 - v) * k)); return `rgb(${c})`; };
const shade = (hex, k) => { const n = parseInt(hex.slice(1), 16), c = [(n >> 16), (n >> 8 & 255), (n & 255)].map((v) => Math.round(v * k)); return `rgb(${c})`; };
const FONT = '-apple-system, "Segoe UI", Inter, Roboto, "Noto Sans CJK JP", "Noto Sans", system-ui, sans-serif';

/** The board atlas for a place: every colour's logo board, then the message boards (the route, the region, the flag with the country's name, each cheer). */
export function boardAtlas(place = {}, flagCanvas = null, colors = null) {
  const country = countryOf(place.region), C = COUNTRIES[country] || null;
  const pal = colors || [BLUE, ...((C?.colors) || ['#e8622c', '#18a36a', '#1d2430'])].slice(0, 5);
  const region = (place.region || '').split(',')[0].trim(), title = (place.title || '').trim();
  const msgs = [];
  if (title) msgs.push({ text: title.toUpperCase() });
  if (region && region.toLowerCase() !== title.toLowerCase()) msgs.push({ text: region.toUpperCase() });
  if (C?.flag && flagCanvas) msgs.push({ text: C.name || country.toUpperCase(), flag: C.flag });   // (the country in its own words)
  for (const t of place.cheers || C?.cheers || ['ALLEZ ALLEZ', 'GO GO GO']) msgs.push({ text: t, flag: C?.flag && flagCanvas && msgs.length % 2 ? C.flag : null });
  const cells = [...pal.map((col) => ({ col, logo: true })), ...msgs.map((m, i) => ({ col: pal[(i + 1) % pal.length], ...m }))];
  const c = document.createElement('canvas'); c.width = 256; c.height = 128 * cells.length; const x = c.getContext('2d');
  cells.forEach((cell, i) => {
    const y0 = i * 128, light = lum(cell.col) > .62, ink = light ? '#1d2430' : '#ffffff';
    x.fillStyle = cell.col; x.fillRect(0, y0, 256, 128);
    x.fillStyle = light ? shade(cell.col, .82) : shade(cell.col, .62); x.fillRect(0, y0 + 112, 256, 16); x.fillRect(0, y0, 256, 6);   // the kick-band, the top edge
    x.fillStyle = 'rgba(0,0,0,.18)'; x.fillRect(0, y0, 3, 128); x.fillRect(253, y0, 3, 128);                                         // the joints
    x.textBaseline = 'middle';
    if (cell.logo) {
      x.font = `700 50px ${FONT}`; const w1 = x.measureText('bike').width, w2 = x.measureText('free').width, x0 = 128 - (w1 + w2) / 2;
      x.fillStyle = ink; x.fillText('bike', x0, y0 + 58); x.fillStyle = light ? BLUE : tint(cell.col, .62); x.fillText('free', x0 + w1, y0 + 58);
      return;
    }
    let left = 14; if (cell.flag && flagCanvas) { const f = flagCanvas(cell.flag); x.fillStyle = 'rgba(0,0,0,.25)'; x.fillRect(15, y0 + 35, 66, 50); x.drawImage(f, 14, y0 + 34, 64, 48); left = 90; }
    const room = 256 - left - 12; let size = 46; x.font = `800 ${size}px ${FONT}`;
    while (x.measureText(cell.text).width > room && size > 18) { size -= 2; x.font = `800 ${size}px ${FONT}`; }
    x.fillStyle = ink; x.textAlign = 'center'; x.fillText(cell.text, left + room / 2, y0 + 60); x.textAlign = 'start';
    x.font = `700 13px ${FONT}`; x.globalAlpha = .75; x.fillText('bikefree', 244 - x.measureText('bikefree').width, y0 + 100); x.globalAlpha = 1;   // the mark, small, in the corner
  });
  return { canvas: c, n: cells.length, logos: pal.length, messages: msgs.length };
}
