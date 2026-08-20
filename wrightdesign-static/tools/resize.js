/**
 * Downscale / crop images for the web, using the Chromium that Playwright
 * already provides. No native image library needed.
 *
 *   node tools/resize.js <src> <out> <width> [quality] [crop]
 *
 *   width    target width in px (height follows the aspect, unless cropping)
 *   quality  JPEG/WebP quality 0-1, default 0.82
 *   crop     "WxH@top" | "WxH@center" — crop to that aspect before scaling
 *
 * Output format follows the extension of <out> (.jpg or .webp).
 * Originals stay in git history, so a bad run is always recoverable.
 */
const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');

const [src, out, widthArg, qArg, cropArg] = process.argv.slice(2);
if (!src || !out || !widthArg) {
  console.error('usage: node tools/resize.js <src> <out> <width> [quality] [crop]');
  process.exit(1);
}
const targetW = parseInt(widthArg, 10);
const quality = qArg ? parseFloat(qArg) : 0.82;
const mime = out.endsWith('.webp') ? 'image/webp' : 'image/jpeg';

(async () => {
  const browser = await chromium.launch({
    executablePath: '/opt/pw-browsers/chromium-1194/chrome-linux/chrome',
    args: ['--no-sandbox'],
  });
  const page = await browser.newPage();

  const b64 = fs.readFileSync(src).toString('base64');
  const ext = path.extname(src).slice(1).toLowerCase();
  const srcMime = ext === 'webp' ? 'image/webp' : ext === 'png' ? 'image/png' : 'image/jpeg';

  const dataUrl = await page.evaluate(async ({ b64, srcMime, targetW, quality, mime, cropArg }) => {
    const img = new Image();
    img.src = `data:${srcMime};base64,${b64}`;
    await img.decode();

    // Source rectangle: the whole image, unless a crop aspect was asked for.
    let sx = 0, sy = 0, sw = img.naturalWidth, sh = img.naturalHeight;
    if (cropArg) {
      const [dims, anchor = 'center'] = cropArg.split('@');
      const [aw, ah] = dims.split('x').map(Number);
      const want = aw / ah;
      if (sw / sh > want) {            // too wide -> trim the sides
        const nw = sh * want;
        sx = (sw - nw) / 2; sw = nw;
      } else {                          // too tall -> trim top/bottom
        const nh = sw / want;
        sy = anchor === 'top' ? 0 : (sh - nh) / 2;
        sh = nh;
      }
    }

    const scale = Math.min(1, targetW / sw);
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(sw * scale);
    canvas.height = Math.round(sh * scale);
    const ctx = canvas.getContext('2d');
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(img, sx, sy, sw, sh, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL(mime, quality);
  }, { b64, srcMime, targetW, quality, mime, cropArg });

  const buf = Buffer.from(dataUrl.split(',')[1], 'base64');
  fs.writeFileSync(out, buf);

  const before = fs.statSync(src).size, after = buf.length;
  console.log(`  ${path.basename(out)}: ${(before/1024).toFixed(0)}KB -> ${(after/1024).toFixed(0)}KB`);
  await browser.close();
})();
