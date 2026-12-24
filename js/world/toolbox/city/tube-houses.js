// A Vietnamese city for the city blocks: narrow painted fronts wall to wall, open shops below, yellow villas under tiles, their boards in Vietnamese. [hanoi treatment, 23 Dec 2026]
//
//   "cityBlocks": { "boards": "vn", "zones": [{ fromM, toM, "kind": "vn-row" | "vn-low-row" | "vn-mid-row" | "vn-villa-home" | "vn-office" }], "split": [{ fromM, toM, widthM: 5 }], "infill": [{ …, "widths": [4.4, 5.6, …] }] }
//   vn-row: the old quarter, two to four floors · vn-low-row: what stands behind it · vn-mid-row: the newer streets, four to seven · vn-villa-home: the yellow villas · vn-office: banks and hotels
//
// Used by city-blocks.js only when a scene names one of these kinds or boards. No words here are a real shop's.
const OCHRE = ['#e2b84e', '#d9a63c', '#e8c878', '#dcb05a'], PAINT = ['#8fb5a6', '#a9c4c9', '#d98f6a', '#e6d9bd', '#efe6d2', '#c9d2b0', '#d8a48c', '#b9c7d6', '#e9d7a8', '#9fb58a'];
const VN = { shop: .95, lit: .5, warm: .92, blades: .34, cornice: .7, run: [], flat: 1, awn: 1, bay: 2.1, foot: '#cfc2a4' };
export const TUBE_KINDS = {
  'vn-row': { ...VN, mix: [[9.1, .78], [6, .12], [2, .10]], walls: [...OCHRE, ...OCHRE, ...PAINT], minM: 8, maxM: 14.5, fh: 3.2, tiles: ['#a8573c', '#94503a', '#b4664a'], back: ['vn-low-row', 30, 500] },
  'vn-low-row': { ...VN, shop: .12, lit: .42, blades: 0, mix: [[9.1, .6], [2, .4]], walls: [...PAINT, ...OCHRE], minM: 6.5, maxM: 11, fh: 3.1, awn: 0, cornice: .4 },
  'vn-mid-row': { ...VN, mix: [[9.1, .52], [6, .26], [3, .12], [2, .10]], walls: [...PAINT, ...OCHRE, '#f0ebe0', '#dfe3e2'], minM: 11, maxM: 22, fh: 3.3, blades: .4, back: ['vn-low-row', 34, 500] },
  'vn-villa-home': { ...VN, shop: .22, blades: 0, mix: [[9.1, 1]], walls: [...OCHRE, ...OCHRE, '#e9d7a8', '#efe6d2'], minM: 8, maxM: 13, fh: 3.7, bay: 2.6, awn: 0, cornice: 1, tiles: ['#a8573c', '#94503a', '#b4664a'], flat: 0 },
  'vn-office': { ...VN, shop: 1, blades: 0, mix: [[9.1, .6], [2, .28], [6, .12]], walls: ['#e6dfcc', '#d9d2c0', '#c9d0d2', '#efe9da'], minM: 18, maxM: 34, fh: 3.7, bay: 3, awn: 0 },
};
/** what each kind sells: rooms of the city's one sheet (tools/blender/nippon/tokyo_rooms.py) */
export const TUBE_SHOPS = { 'vn-row': [0, 5, 7, 8, 11, 2, 0, 4, 3, 1, 9], 'vn-low-row': [2, 5], 'vn-mid-row': [2, 5, 6, 3, 9, 8, 11, 7], 'vn-villa-home': [5, 4, 11], 'vn-office': [10, 12] };
const NAME = ['HOA SEN', 'BÌNH MINH', 'GIÓ MÙA', 'THU VÀNG', 'TRE XANH', 'MÂY TRẮNG', 'SÔNG XANH', 'CÂY ĐA', 'SAO MAI', 'BỐN MÙA', 'TRĂNG RẰM', 'LÁ ME', 'HOA SỮA', 'MƯA HẠ', 'CÁNH DIỀU', 'BẾN TRÚC', 'NẮNG MỚI', 'ĐÈN LỒNG', 'CHIM SẺ', 'GÁNH HOA', 'PHỐ NHỎ', 'BÚT TRE', 'HỒ GƯƠM', 'LỤA ĐÀO'];
const TRADE = [['LỤA', 'ÁO DÀI'], ['ĐỒNG HỒ', 'BẠC'], ['TẠP HÓA', 'HÀNG KHÔ'], ['BIA HƠI', 'QUÁN'], ['SÁCH', 'GIẤY'], ['CÀ PHÊ', 'TRÀ'], ['TÓC', 'HƯƠNG'], ['BÁNH', 'CHÈ'], ['GIÀY', 'DÉP'], ['THUỐC', 'CAO'], ['NHÀ', 'HỘI QUÁN'], ['HOA', 'CÂY'], ['NHÀ', 'GỐM']];
const TALL = ['PHỞ', 'BÚN', 'CÀ PHÊ', 'BIA', 'TRÀ', 'LỤA', 'BÁNH', 'XÔI', 'CHÈ', 'KEM', 'NEM', 'GỐM', 'HOA', 'SÁCH', 'TRANH', 'MỨT'];
/** a wide board: its trade first, then its name; board i is for room i % 13, eight of each        pure */
export const wideVn = (i) => `${TRADE[i % 13][Math.floor(i / 13) % 2]} ${NAME[(i * 11 + Math.floor(i / 13) * 5) % 24]}`;
/** an upright one, a letter to a line        pure */
export const uprightVn = (i) => TALL[(i * 7) % 16].normalize('NFC').replace(' ', '');
