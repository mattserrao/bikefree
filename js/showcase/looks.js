// The showcase's looks: one island, four kinds of light and finish. Each has its own sun, its own clouds and its own baked
// shadow of the land (tools/showcase/looks.sh reads this table), and sets the shared dials the shaders read (lit.js G).
//   sun [east, south, degrees up]; clouds [more cover, more high cloud]
//   clean: how smooth and unworn surfaces are; wet: rain on the road; haze: thickness of the air; storm: how dark the far sky is
export const LOOKS = {
  morning: { label: 'Backlit morning', sun: [.7236, .5557, 24], clouds: [0, 0], exp: .30, veg: [1, 1, 1], clean: 0, wet: 0, haze: 1, storm: 0, sat: 1.10, con: 1, lo: [.965, .995, 1.06], hi: [1.035, 1, .955] },
  bright: { label: 'Bright day', sun: [-.55, .83, 47], clouds: [-.02, -.04], exp: .43, veg: [1.02, 1.02, .82], clean: .8, wet: 0, haze: .55, storm: 0, sat: 1.13, con: 1.03, lo: [.97, 1, 1.05], hi: [1.02, 1.005, .975] },
  evening: { label: 'Golden evening', sun: [.95, .31, 9], clouds: [.015, .06], exp: .55, veg: [1.05, 1, .8], clean: .4, wet: 0, haze: 1.5, storm: 0, sat: 1.12, con: 1.02, lo: [.93, .97, 1.12], hi: [1.06, 1, .93] },
  rain: { label: 'After the rain', sun: [-.92, .38, 21], clouds: [.055, .02], exp: .60, veg: [.92, 1, .80], clean: .45, wet: 1, haze: 1.1, storm: .80, sat: 1.08, con: 1.02, lo: [.95, .99, 1.07], hi: [1.04, 1, .95] },
};
export const DEFAULT_LOOK = 'morning';
