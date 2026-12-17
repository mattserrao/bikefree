// Building kit: hanging shop signs (Osnabrück detail pass 2, 4 Dec 2026). Blade signs on iron brackets over the Altstadt's shop
// fronts, with invented German shop names (no real brands): one canvas atlas, one merged mesh per stretch of street, shown within
// 130 m. assemble.js (frontTrim / door) records each sign as { x, y, z, tx, tz, nx, nz, k } on the near-detail writer (d.signs);
// kit.js turns the list into a mesh with makeSignMesh().
import * as THREE from '../../../../../vendor/three.js';

/** Invented names (a trade and a family name, or an inn's sign): none is a real firm's. */
export const SHOP_NAMES = [
  ['Café', 'Lindenhof'], ['Bäckerei', 'Hollmann'], ['Buchhandlung', 'Fennek'], ['Blumen', 'Wiesenrand'], ['Weinstube', 'Sandstein'], ['Metzgerei', 'Brinkmann'],
  ['Teehaus', 'Hasenkamp'], ['Uhren', 'Tiemann'], ['Schuhhaus', 'Dreyer'], ['Apotheke', 'Zum Hirsch'], ['Spielwaren', 'Kruse'], ['Fahrrad', 'Lüning'],
  ['Eiscafé', 'Venezia'], ['Gasthaus', 'Zum Giebel'], ['Papier &', 'Feder'], ['Optik', 'Kuhlmann'], ['Feinkost', 'Meierhof'], ['Wollstübchen', 'Anke'],
  ['Goldschmiede', 'Brandes'], ['Hutmacher', 'Voss'], ['Käse &', 'Kräuter'], ['Antiquariat', 'Linnenkamp'], ['Schneiderei', 'Bergmann'], ['Konditorei', 'Sünkel'],
];
// [ascenso polish, 12 Dec] Spanish (Colombia): the tiendas, panaderías and asaderos of Cali's barrios and the restaurants up
// at KM 18 — invented names, none a real business (style.signLocale "es": a flat painted board over the shop's shutter)
export const SHOP_NAMES_ES = [
  ['Tienda', 'Doña Rosa'], ['Panadería', 'El Trigal'], ['Miscelánea', 'La Esquina'], ['Droguería', 'San Ignacio'], ['Asadero', 'El Fogón'], ['Arepas', 'Doña Fanny'],
  ['Frutería', 'La Cosecha'], ['Ferretería', 'El Tornillo'], ['Cigarrería', 'La 18'], ['Peluquería', 'Estilos'], ['Taller de bicis', 'El Pique'], ['Restaurante', 'Las Brumas'],
  ['Fritanga', 'Don Chucho'], ['Cafetería', 'El Mirador'], ['Granero', 'La Bendición'], ['Billar', 'El Taco'], ['Papelería', 'El Lápiz'], ['Carnicería', 'Los Cerros'],
  ['Pandebono', 'Calientico'], ['Pollo asado', 'Kika'], ['Sancocho', 'Doña Ofelia'], ['Chocolate', 'con queso'], ['Cholados', 'La Subida'], ['Empanadas', 'Mi Tierra'],
];
// [italy, 15 Dec] Italian: bars, forni, gelaterie and botteghe — invented names (style.signLocale "it")
export const SHOP_NAMES_IT = [
  ['Bar', 'Sport'], ['Panificio', 'Bellini'], ['Gelateria', 'La Dolce'], ['Alimentari', 'Da Nilde'], ['Trattoria', 'Il Gabbiano'], ['Pizzeria', 'Al Forno'],
  ['Tabacchi', 'Nº 7'], ['Farmacia', 'San Rocco'], ['Enoteca', 'Le Crete'], ['Macelleria', 'Fratini'], ['Osteria', 'Del Ponte'], ['Pasticceria', 'Giulietta'],
  ['Cicli', 'Baldacci'], ['Ferramenta', 'Orsi'], ['Fiori', 'Mimosa'], ['Edicola', 'Centrale'], ['Salumeria', 'Conti'], ['Caffè', 'Del Corso'],
  ['Frutta e', 'Verdura'], ['Pescheria', 'La Lampara'], ['Libreria', 'Minerva'], ['Barbiere', 'Nello'], ['Ceramiche', 'Terra Rossa'], ['Albergo', 'Bellavista'],
];
// [france, 15 Dec] French: cafés, boulangeries, fleuristes and estaminets — invented names (style.signLocale "fr")
export const SHOP_NAMES_FR = [
  ['Café', 'Des Arcades'], ['Boulangerie', 'Delorme'], ['Brasserie', 'Le Virage'], ['Fromagerie', 'Aux Alpages'], ['Librairie', 'La Plume'], ['Pharmacie', 'Du Marché'],
  ['Fleuriste', 'Pivoine'], ['Tabac', 'Le Carré'], ['Bistrot', 'Chez Odette'], ['Pâtisserie', 'Mirabelle'], ['Cycles', 'Vasseur'], ['Crêperie', 'Du Moulin'],
  ['Boucherie', 'Lambin'], ['Épicerie', 'Fine'], ['Cave', 'Des Coteaux'], ['Chocolatier', 'Noisette'], ['Hôtel', 'Du Passage'], ['Galerie', 'Bleue'],
  ['Estaminet', 'Du Pavé'], ['Coiffeur', 'Marcel'], ['Quincaillerie', 'Blin'], ['Cordonnier', 'Petit Pas'], ['Antiquités', 'Verneuil'], ['Glacier', 'Trois Boules'],
];
// [spain, 16 Dec] Spain: bars, ultramarinos and churrerías — invented names (style.signLocale "esp"; "es" is Colombia's)
export const SHOP_NAMES_ESP = [
  ['Bar', 'La Cuesta'], ['Panadería', 'Trigo y Sal'], ['Churrería', 'San Blas'], ['Ultramarinos', 'Ochoa'], ['Farmacia', 'Arregui'], ['Librería', 'El Faro'],
  ['Taberna', 'Los Vientos'], ['Pastelería', 'Amalia'], ['Quesería', 'La Braña'], ['Frutería', 'Huerta Alta'], ['Bodega', 'El Tonel'], ['Cafetería', 'Nevada'],
  ['Bicicletas', 'Zubiri'], ['Ferretería', 'Moya'], ['Floristería', 'Azahar'], ['Sidrería', 'El Llagar'], ['Pescadería', 'La Mar'], ['Mercería', 'Paquita'],
  ['Zapatería', 'Luque'], ['Hostal', 'Buenavista'], ['Restaurante', 'Casa Tino'], ['Heladería', 'Polar'], ['Relojería', 'Sanz'], ['Sombreros', 'Vega'],
];
// [japan, 16 Dec] Japan: invented shops (style.signLocale "jp"): the kanji over a romanised line
export const SHOP_NAMES_JP = [
  ['うどん', '風見屋'], ['寿司', '潮まる'], ['珈琲', 'みなと'], ['自転車', '風輪'], ['花', '花いちりん'], ['薬', '青葉堂'],
  ['本', '灯台書房'], ['そば', '千鳥庵'], ['パン', 'こむぎ舎'], ['酒', '鶴亀'], ['和菓子', '春の屋'], ['茶', '緑雲堂'],
  ['時計', '銀時堂'], ['眼鏡', 'ひとみ'], ['天ぷら', '波さん'], ['喫茶', 'さくら'], ['みかん', '島のいろ'], ['ラーメン', '一番星'],
  ['呉服', '結城屋'], ['文具', '筆まめ'], ['靴', '歩歩'], ['ホテル', '東雲'], ['カレー', '南風'], ['おでん', '月の輪'],
];
// [greece, 16 Dec] Greece: invented shops (style.signLocale "gr"): the trade over a name
export const SHOP_NAMES_GR = [
  ['Καφενείο', 'Ο Πλάτανος'], ['Φούρνος', 'Το Στάχυ'], ['Ταβέρνα', 'Η Μέλισσα'], ['Ποδήλατα', 'Άνεμος'], ['Βιβλία', 'Ο Φάρος'], ['Φαρμακείο', 'Υγεία'],
  ['Ψαρόσπιτο', 'Το Κύμα'], ['Μέλι', 'Θυμάρι'], ['Κεραμικά', 'Πηλός'], ['Ζαχαροπλαστείο', 'Κανέλα'], ['Λάδι', 'Η Ελιά'], ['Σουβλάκι', 'Ο Ήλιος'],
  ['Άνθη', 'Γαζία'], ['Οινοποιείο', 'Ασύρτικο'], ['Παντοπωλείο', 'Ανατολή'], ['Ξενώνας', 'Αστέρι'], ['Μουσική', 'Η Λύρα'], ['Ρολόγια', 'Χρόνος'],
  ['Τυριά', 'Το Κοπάδι'], ['Υποδήματα', 'Δρόμος'], ['Παγωτό', 'Νιφάδα'], ['Μεζέδες', 'Λιακάδα'], ['Υφάσματα', 'Αράχνη'], ['Φωτογραφείο', 'Φως'],
];
// [new zealand, 16 Dec] New Zealand: invented shops (style.signLocale "nz")
export const SHOP_NAMES_NZ = [
  ['Bakery', 'Nor’wester'], ['Cycles', 'Tailwind'], ['Coffee', 'Long Cloud'], ['Books', 'Page & Peak'], ['Outdoors', 'Tussock'], ['Pies', 'The Golden Crust'],
  ['Wool', 'High Country'], ['Cellar Door', 'Schist'], ['Pharmacy', 'Lakeside'], ['Gallery', 'Greenstone'], ['Ice Cream', 'Hokey & Co'], ['Dairy', 'Corner'],
  ['Tackle', 'The Trout'], ['Hardware', 'McKay'], ['Florist', 'Lupin'], ['Ale House', 'The Miner’s Arms'], ['Ski Hire', 'First Chair'], ['Deli', 'Merino'],
  ['Fish &', 'Chips'], ['Toys', 'Kea Corner'], ['Barber', 'Short Back'], ['Lodge', 'Alpenglow'], ['Cheese', 'Remarkable Rind'], ['Jade', 'The Carver'],
];
// [morocco, 17 Dec] Morocco: invented shops (style.signLocale "ma")
export const SHOP_NAMES_MA = [
  ['Café', 'de l’Atlas'], ['Épicerie', 'du Coin'], ['Tapis', 'Berbères'], ['Boulangerie', 'Amal'], ['Cycles', 'Chergui'], ['Pharmacie', 'de la Porte'],
  ['Poterie', 'El Baraka'], ['Téléboutique', 'Nour'], ['Restaurant', 'Le Palmier'], ['Épices', '& Herbes'], ['Jus', 'd’Orange'], ['Babouches', 'Yasmina'],
  ['Minéraux', '& Fossiles'], ['Hammam', 'Zitoun'], ['Librairie', 'El Hilal'], ['Garage', 'Tizi'], ['Thé', 'à la Menthe'], ['Lanternes', 'Fanous'],
  ['Pâtisserie', 'Corne d’Or'], ['Cuirs', 'Souk 12'], ['Dattes', 'du Tafilalet'], ['Riad', 'Bahja'], ['Argan', '& Savons'], ['Coiffeur', 'Essalam'],
];
const PAL_MA = [['#1f6a5a', '#f6e8c8'], ['#f4eee0', '#a8442e'], ['#2456a8', '#f7f1e2'], ['#8f3626', '#f8e6c4'], ['#eaa62c', '#3a2416'], ['#2a2c2e', '#f0dcae']];
// [australia, 17 Dec] Australia: invented shops (style.signLocale "au")
export const SHOP_NAMES_AU = [
  ['Bakery', 'The Lamington'], ['Milk Bar', 'Corner'], ['Fish &', 'Chips'], ['Cycles', 'Headwind'], ['Coffee', 'Flat White'], ['Pies', 'Golden Wattle'],
  ['General Store', 'Est. 1886'], ['Surf', 'Offshore'], ['Books', 'Lyrebird'], ['Opals', 'Fire & Stone'], ['Hotel', 'The Drover'], ['Pharmacy', 'High St'],
  ['Butcher', 'Snags & Co'], ['Ice Cream', 'Gelato Bay'], ['Ski Hire', 'First Tracks'], ['Gallery', 'Red Earth'], ['Newsagent', 'Morning'], ['Op Shop', 'Second Go'],
  ['Florist', 'Waratah'], ['Hardware', 'Mackie’s'], ['Noodles', 'Lucky Bay'], ['Barber', 'Short & Sharp'], ['Bottle Shop', 'The Cellar'], ['Yum Cha', 'Jade Harbour'],
];
const PAL_AU = [['#1f4a3a', '#f2e2a8'], ['#f4efe0', '#1f3558'], ['#a8442e', '#f8ecd6'], ['#1f3f78', '#f7f4ec'], ['#f2b92e', '#2a2016'], ['#2a2c2e', '#e8d8b0']];
// [south africa, 17 Dec] South Africa: invented shops (style.signLocale "za")
export const SHOP_NAMES_ZA = [
  ['Padstal', 'Die Kraaltjie'], ['Biltong', 'Boet’s'], ['Cycles', 'South-Easter'], ['Coffee', 'Moerkoffie'], ['Bakery', 'Beskuit'], ['Fish &', 'Chips'],
  ['Wines', 'Old Cellar'], ['Surf Shop', 'Green Room'], ['Braai &', 'Grill'], ['Books', 'Protea'], ['Antiques', 'Ouma’s'], ['Pharmacy', 'Harbour'],
  ['Ice Cream', 'Penguin'], ['Deli', 'Fynbos'], ['Gallery', 'Karoo Light'], ['Café', 'Kaapse Dokter'], ['Seafood', 'Snoek'], ['Roosterkoek', 'Tannie Bets'],
  ['Florist', 'Pincushion'], ['Hardware', 'Van Wyk'], ['Chocolate', 'Le Petit'], ['General Dealer', 'Oom Piet'], ['Craft Beer', 'Cape Gull'], ['Sandals', 'Veldskoen'],
];
const PAL_ZA = [['#234a39', '#f0e2b0'], ['#f4efe0', '#234a39'], ['#8f3d2e', '#f6ecd6'], ['#24508c', '#f7f4ec'], ['#f2b92e', '#2a2016'], ['#2a2c2e', '#e8d8b0']];
// [norway, 17 Dec] Norway: invented shops (style.signLocale "no")
export const SHOP_NAMES_NO = [
  ['Bakeri', 'Kanelsnurren'], ['Sykkel', 'Medvind'], ['Kafé', 'Fjordglimt'], ['Bokhandel', 'Nordlys'], ['Sport', 'Tinden'], ['Fisk', 'Skreien'],
  ['Garn og', 'Ull'], ['Landhandel', 'Holmen'], ['Apotek', 'Lyngen'], ['Galleri', 'Midnattsol'], ['Is og', 'Vafler'], ['Kro', 'Trollheim'],
  ['Båt og', 'Motor'], ['Jernvare', 'Haugen'], ['Blomster', 'Geitrams'], ['Pub', 'Sjøbua'], ['Skiutleie', 'Løypa'], ['Ost', 'Setra'],
  ['Bakst', 'Lefse'], ['Leker', 'Nissen'], ['Frisør', 'Saksa'], ['Gjestehus', 'Utsikten'], ['Strikk', 'Marius Lie'], ['Sjokolade', 'Fjellro'],
];
const PAL_NO = [['#8f2a22', '#f6f0e2'], ['#f2efe6', '#1f2f3c'], ['#1f3f5c', '#f2e8cc'], ['#2f5a48', '#f4efdc'], ['#d9a63c', '#2a2018'], ['#2a3034', '#f0e6cc']];
const PAL_NZ = [['#1f3b33', '#f0e6cc'], ['#f2ead8', '#1f2e3a'], ['#7a2a26', '#f4ead0'], ['#24384c', '#f0dca6'], ['#2a2c2e', '#e8d8b0'], ['#3f8a72', '#f8f4e8']];
const PAL_GR = [['#24508c', '#f7f4ec'], ['#f7f4ec', '#24508c'], ['#2f6a5a', '#f4ead0'], ['#f2ead6', '#7a2a2a'], ['#8a3a2c', '#f6ecd6'], ['#2a2c34', '#e8c878']];
const PAL_JP = [['#b3262e', '#fff6e6'], ['#f6efe0', '#2a2522'], ['#1f3558', '#f6e9c4'], ['#f2c22e', '#2a2016'], ['#2a2522', '#f0d9a0'], ['#1f6a5a', '#f6f0e0'], ['#f4f4ef', '#b3262e']];
const PAL_ESP = [['#7c2a26', '#f6ecd6'], ['#f2ead6', '#2a2522'], ['#1f3f5c', '#f2e4b8'], ['#2f5a43', '#f4ead0'], ['#2a2522', '#e2c078'], ['#e0b23a', '#3a2418']];
const PAL_FR = [['#1f3d32', '#f0dfa6'], ['#7a2028', '#f6ecd6'], ['#1f2e4c', '#f2e4b8'], ['#f2ead6', '#23262a'], ['#2a2522', '#e2c078'], ['#3f6f86', '#f6f0e0']];
const PAL_IT = [['#1f4a36', '#f4ead0'], ['#7a2320', '#f6efdc'], ['#f3ecd8', '#5a2a1e'], ['#24405e', '#f4ead0'], ['#e8dcc0', '#1f4a36'], ['#3b2b22', '#ecd9a4']];
const PAL_ES = [['#f2c418', '#1e2a6a'], ['#c8282e', '#ffffff'], ['#1f5fae', '#ffffff'], ['#2e8a46', '#ffffff'], ['#ffffff', '#c8282e'], ['#f07a1e', '#ffffff']];
const COLS = 4, ROWS = 6, CW = 256, CH = 192;
const PAL = [['#1f4a36', '#f0e2b0'], ['#7a2a2a', '#f4ead0'], ['#24344f', '#f0e2b0'], ['#efe6cf', '#2a2a2e'], ['#3b2b22', '#e8c878'], ['#2d5a5a', '#f4ead0']];

let atlas = null;
const atlasEs = { tex: null }, atlasIt = { tex: null }, atlasFr = { tex: null }, atlasEsp = { tex: null }, atlasJp = { tex: null }, atlasGr = { tex: null }, atlasBlade = { tex: null }, atlasNz = { tex: null }, atlasZa = { tex: null }, atlasAu = { tex: null }, atlasMa = { tex: null }, atlasNo = { tex: null };
/** [ascenso polish] The Spanish boards: wide painted signs, a trade over a name, bold sans-serif (sRGB), built once. */
export function signAtlasEs() { return flatAtlas(atlasEs, SHOP_NAMES_ES, PAL_ES, 'Arial, Helvetica, sans-serif'); }
/** [italy] The Italian boards: the same atlas, a serif hand on muted grounds. */
export function signAtlasIt() { return flatAtlas(atlasIt, SHOP_NAMES_IT, PAL_IT, "Georgia, 'Times New Roman', serif"); }
export function signAtlasFr() { return flatAtlas(atlasFr, SHOP_NAMES_FR, PAL_FR, "Georgia, 'Times New Roman', serif"); }
export function signAtlasEsp() { return flatAtlas(atlasEsp, SHOP_NAMES_ESP, PAL_ESP, "Georgia, 'Times New Roman', serif"); }
const JP_FONT = "'Hiragino Sans', 'Yu Gothic', 'Noto Sans JP', 'Noto Sans CJK JP', sans-serif";
export function signAtlasGr() { return flatAtlas(atlasGr, SHOP_NAMES_GR, PAL_GR, "Georgia, 'Times New Roman', serif"); }
export function signAtlasNo() { return flatAtlas(atlasNo, SHOP_NAMES_NO, PAL_NO, "Georgia, 'Times New Roman', serif"); }
export function signAtlasMa() { return flatAtlas(atlasMa, SHOP_NAMES_MA, PAL_MA, "Georgia, 'Times New Roman', serif"); }
export function signAtlasAu() { return flatAtlas(atlasAu, SHOP_NAMES_AU, PAL_AU, "Georgia, 'Times New Roman', serif"); }
export function signAtlasZa() { return flatAtlas(atlasZa, SHOP_NAMES_ZA, PAL_ZA, "Georgia, 'Times New Roman', serif"); }
export function signAtlasNz() { return flatAtlas(atlasNz, SHOP_NAMES_NZ, PAL_NZ, "Georgia, 'Times New Roman', serif"); }
export function signAtlasJp() { return flatAtlas(atlasJp, SHOP_NAMES_JP, PAL_JP, JP_FONT); }
/** [japan] The blade signs: the same shops written downwards, lit from inside (12 × 2 cells of 1 : 4). */
export function bladeAtlas() {
  if (atlasBlade.tex) return atlasBlade.tex;
  const c = document.createElement('canvas'), W = 96, H = 384; c.width = W * 12; c.height = H * 2; const x = c.getContext('2d');
  SHOP_NAMES_JP.forEach(([a, b], k) => {
    const X = (k % 12) * W, Y = Math.floor(k / 12) * H, [bg, fg] = PAL_JP[(k * 5 + (k >> 2)) % PAL_JP.length], t = [...(a + b)].slice(0, 7), s = Math.min(70, (H - 30) / t.length * .92);
    x.fillStyle = bg; x.fillRect(X, Y, W, H); x.strokeStyle = fg; x.lineWidth = 3; x.strokeRect(X + 6, Y + 6, W - 12, H - 12);
    x.fillStyle = fg; x.font = `900 ${s}px ${JP_FONT}`; x.textAlign = 'center'; x.textBaseline = 'middle'; t.forEach((ch, i) => x.fillText(ch, X + W / 2, Y + 15 + (H - 30) * (i + .5) / t.length));
  });
  atlasBlade.tex = new THREE.CanvasTexture(c); atlasBlade.tex.colorSpace = THREE.SRGBColorSpace; atlasBlade.tex.anisotropy = 4;
  return atlasBlade.tex;
}
/** [japan] One mesh of every blade sign on the street fronts (recipes with style.blades): a thin lit box at right angles to the wall, its foot 4 m up. */
export function makeBladeMesh(list, land, dusk = 0) {
  if (typeof document === 'undefined') return null;
  const pos = [], nor = [], uv = [], idx = [], h = (R, k) => { const v = Math.sin(R.x * 12.98 + R.z * 78.23 + k * 37.7) * 43758.5; return v - Math.floor(v); };
  const quad = (a, b, c, d, n, u0, v0, u1, v1) => { const o = pos.length / 3; pos.push(...a, ...b, ...c, ...d); for (let i = 0; i < 4; i++) nor.push(...n); uv.push(u0, v0, u1, v0, u1, v1, u0, v1); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (const R of list) {
    const st = R.style; if (!st?.blades || R.d > 34 || !R.rects?.length || h(R, 1) > st.blades) continue;
    const r = R.rects[0], T = R.toRoad, H = R.floors * R.floorH; if (H < 8) continue;
    // the wall that faces the street best, and a point near one end of it
    let best = null;
    for (const [nx, nz, off, al] of [[r.vx, r.vz, r.hv, r.hu], [-r.vx, -r.vz, r.hv, r.hu], [r.ux, r.uz, r.hu, r.hv], [-r.ux, -r.uz, r.hu, r.hv]]) { const k = nx * T.x + nz * T.z; if (!best || k > best.k) best = { k, nx, nz, off, al }; }
    if (best.k < .8) continue;
    const { nx, nz, off, al } = best, tx = -nz, tz = nx, sd = h(R, 2) < .5 ? -1 : 1, len = Math.min(H - 5, 4 + h(R, 3) * 5), w = len / 4 * .9, x0 = r.cx + nx * (off + .25) + tx * sd * (al - .9), z0 = r.cz + nz * (off + .25) + tz * sd * (al - .9), y0 = land.heightAt(x0, z0) + 4.2;
    const k = Math.floor(h(R, 4) * 24), u0 = (k % 12) / 12, v1 = 1 - Math.floor(k / 12) / 2, v0 = v1 - .5, e = .17;
    const P = (a, s, y) => [x0 + nx * a + tx * s, y0 + y, z0 + nz * a + tz * s];
    quad(P(0, e, 0), P(w, e, 0), P(w, e, len), P(0, e, len), [tx, 0, tz], u0, v0, u0 + 1 / 12, v1); quad(P(w, -e, 0), P(0, -e, 0), P(0, -e, len), P(w, -e, len), [-tx, 0, -tz], u0, v0, u0 + 1 / 12, v1);
    quad(P(w, -e, 0), P(w, e, 0), P(w, e, len), P(w, -e, len), [nx, 0, nz], u0 + .002, v0 + .01, u0 + .004, v0 + .02);
  }
  if (!pos.length) return null;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const tex = bladeAtlas(), m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: new THREE.Color(dusk, dusk, dusk), roughness: .6, side: THREE.DoubleSide }));
  m.name = 'Blade signs'; m.userData.bake = false; m.castShadow = false; return m;
}
function flatAtlas(slot, names, pal, font) {
  if (slot.tex) return slot.tex;
  const c = document.createElement('canvas'); c.width = COLS * CW; c.height = ROWS * CH;
  const x = c.getContext('2d');
  names.forEach(([a, b], k) => {
    const X = (k % COLS) * CW, Y = Math.floor(k / COLS) * CH, [bg, fg] = pal[(k * 7 + (k >> 1)) % pal.length];
    x.fillStyle = bg; x.fillRect(X, Y, CW, CH);
    x.fillStyle = fg; x.fillRect(X, Y + CH - 16, CW, 6);
    x.textAlign = 'center'; x.textBaseline = 'middle';
    const fit = (t, size, y0) => { let sz = size; do { x.font = `900 ${sz}px ${font}`; sz -= 2; } while (x.measureText(t).width > CW - 24 && sz > 12); x.fillText(t, X + CW / 2, Y + y0); };
    fit(a.toUpperCase(), 40, 58); fit(b, 50, 124);
  });
  slot.tex = new THREE.CanvasTexture(c); slot.tex.colorSpace = THREE.SRGBColorSpace; slot.tex.anisotropy = 4;
  return slot.tex;
}
let matEs = null, matIt = null, matFr = null, matEsp = null, matJp = null;
let matGr = null, matNz = null, matNo = null;
export function signMaterialNo() { return matNo ||= new THREE.MeshStandardMaterial({ map: signAtlasNo(), emissiveMap: signAtlasNo(), emissive: new THREE.Color('#4a4a4a'), roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
let matMa = null;
export function signMaterialMa() { return matMa ||= new THREE.MeshStandardMaterial({ map: signAtlasMa(), emissiveMap: signAtlasMa(), emissive: new THREE.Color('#3a3a3a'), roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
let matAu = null;
export function signMaterialAu() { return matAu ||= new THREE.MeshStandardMaterial({ map: signAtlasAu(), emissiveMap: signAtlasAu(), emissive: new THREE.Color('#3a3a3a'), roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
let matZa = null;
export function signMaterialZa() { return matZa ||= new THREE.MeshStandardMaterial({ map: signAtlasZa(), emissiveMap: signAtlasZa(), emissive: new THREE.Color('#3a3a3a'), roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
export function signMaterialNz() { return matNz ||= new THREE.MeshStandardMaterial({ map: signAtlasNz(), emissiveMap: signAtlasNz(), emissive: new THREE.Color('#3a3a3a'), roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
export function signMaterialGr() { return matGr ||= new THREE.MeshStandardMaterial({ map: signAtlasGr(), emissiveMap: signAtlasGr(), emissive: new THREE.Color('#4a4a4a'), roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
export function signMaterialJp() { return matJp ||= new THREE.MeshStandardMaterial({ map: signAtlasJp(), emissiveMap: signAtlasJp(), emissive: new THREE.Color('#4a4a4a'), roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
export function signMaterialEsp() { return matEsp ||= new THREE.MeshStandardMaterial({ map: signAtlasEsp(), roughness: .8, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
export function signMaterialFr() { return matFr ||= new THREE.MeshStandardMaterial({ map: signAtlasFr(), roughness: .8, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
export function signMaterialIt() { return matIt ||= new THREE.MeshStandardMaterial({ map: signAtlasIt(), roughness: .8, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }
export function signMaterialEs() { return matEs ||= new THREE.MeshStandardMaterial({ map: signAtlasEs(), roughness: .8, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); }

/** The sign atlas: a canvas texture of the 24 boards (sRGB), built once. */
export function signAtlas() {
  if (atlas) return atlas;
  const c = document.createElement('canvas'); c.width = COLS * CW; c.height = ROWS * CH;
  const x = c.getContext('2d');
  SHOP_NAMES.forEach(([a, b], k) => {
    const X = (k % COLS) * CW, Y = Math.floor(k / COLS) * CH, [bg, fg] = PAL[(k * 5 + (k >> 2)) % PAL.length];
    x.fillStyle = bg; x.fillRect(X, Y, CW, CH);
    x.strokeStyle = fg; x.lineWidth = 5; x.strokeRect(X + 9, Y + 9, CW - 18, CH - 18);
    x.lineWidth = 2; x.strokeRect(X + 17, Y + 17, CW - 34, CH - 34);
    x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle';
    const fit = (t, size, y0) => { let s = size; do { x.font = `bold ${s}px Georgia, 'Times New Roman', serif`; s -= 2; } while (x.measureText(t).width > CW - 54 && s > 14); x.fillText(t, X + CW / 2, Y + y0); };
    fit(a, 38, 66); fit(b, 46, 120);
    // a small flourish under the name
    x.fillRect(X + CW / 2 - 36, Y + 152, 72, 3); x.beginPath(); x.arc(X + CW / 2, Y + 153, 6, 0, 7); x.fill();
  });
  atlas = new THREE.CanvasTexture(c); atlas.colorSpace = THREE.SRGBColorSpace; atlas.anisotropy = 4; atlas.generateMipmaps = true; atlas.minFilter = THREE.LinearMipmapLinearFilter;
  return atlas;
}

// [pass 3] The fascia boards' lettering: the same invented names as one line each, as a one-channel texture (512 × 64 a name, 24 names: ~0.8 MB with its mips) the
// shop-front shader reads once, on the fascia only (facade-osnabrueck.js bkShopfront). Loaded only once the trim sheet is on (not on Light).
export const NAME_W = 512, NAME_H = 64;
export const SHOP_NAME_TEX = { value: (() => { const t = new THREE.DataTexture(new Uint8Array([0]), 1, 1, THREE.RedFormat); t.needsUpdate = true; return t; })() };
let namesBuilt = false;
export function loadShopNames() {
  if (namesBuilt || typeof document === 'undefined') return SHOP_NAME_TEX;
  namesBuilt = true;
  const c = document.createElement('canvas'); c.width = NAME_W; c.height = NAME_H * SHOP_NAMES.length;
  const x = c.getContext('2d', { willReadFrequently: true });
  x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height);
  x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle';
  SHOP_NAMES.forEach(([a, b], k) => {
    const text = `${a} ${b}`.toUpperCase();
    let size = 50;
    do { x.font = `bold ${size}px Georgia, 'Times New Roman', serif`; size -= 2; } while (x.measureText(text).width > NAME_W - 24 && size > 16);
    x.fillText(text, NAME_W / 2, k * NAME_H + NAME_H / 2 + 2);
  });
  const rgba = x.getImageData(0, 0, c.width, c.height).data, r = new Uint8Array(c.width * c.height);
  for (let i = 0; i < r.length; i++) r[i] = rgba[i * 4];
  const t = new THREE.DataTexture(r, c.width, c.height, THREE.RedFormat);   // (rows run top-down in the canvas: the shader flips)
  t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.flipY = false; t.needsUpdate = true;
  SHOP_NAME_TEX.value = t;
  return SHOP_NAME_TEX;
}

let mat = null;
export function signMaterial() { return mat ||= new THREE.MeshStandardMaterial({ map: signAtlas(), roughness: .7, metalness: 0 }); }

/**
 * One mesh for a list of signs: each a board .62 × .46 m hanging by two chains from the bracket's end, facing along the street
 * (±t), both sides printed. s = { x, y, z (the board's centre), tx, tz (along the street), nx, nz, k (the name) }.
 */
export function makeSignMesh(list, name) {
  // ([ascenso polish] the flat Spanish boards in their own mesh: { flat: true, w, h } over a shop's front, facing n)
  const flat = list.filter((s) => s.flat), hanging = list.filter((s) => !s.flat);
  if (flat.length && !hanging.length) return flatSignMesh(flat, name);
  if (flat.length) { const g = new THREE.Group(); g.name = name; g.add(flatSignMesh(flat, `${name} (painted)`), makeSignMesh(hanging, name)); g.userData.box = new THREE.Box3().setFromObject(g); return g; }
  const P = [], N = [], U = [], I = [];
  const hw = .31, hh = .23, th = .02;
  for (const s of list) {
    const u0 = (s.k % COLS) / COLS, v1 = 1 - Math.floor(s.k / COLS) / ROWS, u1 = u0 + 1 / COLS, v0 = v1 - 1 / ROWS;
    for (const side of [1, -1]) {
      const tx = s.tx * side, tz = s.tz * side;                     // the face looks along ±t; the board's width runs along n
      const o = th * side;
      const q = [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]];
      const base = P.length / 3;
      for (const [a, b] of q) { P.push(s.x + s.nx * a * side + tx * o, s.y + b, s.z + s.nz * a * side + tz * o); N.push(tx, 0, tz); }
      // side = 1: a from -hw to hw along n (the face seen from +t looks with its left on -n ... mirrored for the back)
      const uu = side > 0 ? [u0, u1, u1, u0] : [u0, u1, u1, u0];
      U.push(uu[0], v0, uu[1], v0, uu[2], v1, uu[3], v1);
      I.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setIndex(I); g.computeBoundingBox(); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, signMaterial()); m.name = name; m.castShadow = false; m.receiveShadow = true; m.userData.bake = false; m.userData.box = g.boundingBox; m.userData.reach = 130;
  return m;
}

/** [ascenso polish, 12 Dec] Painted boards flat on the wall over a shop: s = { x, y, z (centre), tx, tz, nx, nz (out), w, h, k }. */
function flatSignMesh(list, name) {
  const P = [], N = [], U = [], I = [];
  for (const s of list) {
    const u0 = (s.k % COLS) / COLS, v1 = 1 - Math.floor(s.k / COLS) / ROWS, u1 = u0 + 1 / COLS, v0 = v1 - 1 / ROWS;
    const hw = s.w / 2, hh = s.h / 2, base = P.length / 3;
    // (the board's left end is −t seen from in front: t runs left to right for someone facing the wall … from outside, −n)
    for (const [a, b] of [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]]) { P.push(s.x - s.tx * a, s.y + b, s.z - s.tz * a); N.push(s.nx, 0, s.nz); }
    U.push(u0, v0, u1, v0, u1, v1, u0, v1);
    I.push(base, base + 1, base + 2, base, base + 2, base + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setIndex(I); g.computeBoundingBox(); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, list[0]?.no ? signMaterialNo() : list[0]?.ma ? signMaterialMa() : list[0]?.au ? signMaterialAu() : list[0]?.za ? signMaterialZa() : list[0]?.nz ? signMaterialNz() : list[0]?.gr ? signMaterialGr() : list[0]?.jp ? signMaterialJp() : list[0]?.esp ? signMaterialEsp() : list[0]?.fr ? signMaterialFr() : list[0]?.it ? signMaterialIt() : signMaterialEs()); m.name = name; m.castShadow = false; m.receiveShadow = true; m.userData.bake = false; m.userData.box = g.boundingBox; m.userData.reach = 160;
  return m;
}
