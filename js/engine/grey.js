/** A grey picture's bytes (RGBA), at w × h. */
export async function grey(url, w, h) {
  const res = await fetch(url); if (!res.ok) throw new Error(`${url}: ${res.status}`);
  const bmp = await createImageBitmap(await res.blob(), { colorSpaceConversion: 'none' }), c = new OffscreenCanvas(w, h), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(bmp, 0, 0); bmp.close(); return x.getImageData(0, 0, w, h).data;
}
