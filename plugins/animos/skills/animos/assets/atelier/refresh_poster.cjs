// Capture the default Front/Natural WebGL scene against transparency, including its cast shadow.
// Usage: node refresh_poster.cjs http://127.0.0.1:4173 /path/to/poster.webp
// Environment: CHROMIUM_PATH and CHROMIUM_ARGS_JSON are optional (same as check_scene.cjs).
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const { rename, rm, writeFile } = require('node:fs/promises');
const { resolve } = require('node:path');
const { randomUUID } = require('node:crypto');

const height = 860;
const widths = [920, 1290, 1720, 2150, 2580, 3440];
const gutter = 12;
const allowedAlpha = 2; // 2/255: near-transparent antialiasing and quantization are acceptable.

async function refresh() {
  if (!process.argv[2] || !process.argv[3]) throw new Error('Pass the running local exhibit URL and destination poster.webp.');
  const url = new URL(process.argv[2]);
  if (!['http:','https:'].includes(url.protocol) || !['localhost', '127.0.0.1','[::1]'].includes(url.hostname)) {
    throw new Error('Use the local source preview, e.g. http://127.0.0.1:4173.');
  }
  const output = resolve(process.argv[3]);
  const temporary = output + '.' + randomUUID() + '.tmp';
  const browser = await chromium.launch({
    executablePath:process.env.CHROMIUM_PATH || undefined, headless:true,
    args:JSON.parse(process.env.CHROMIUM_ARGS_JSON || '[]')
  });
  try {
    const page = await browser.newPage({viewport:{width:1800,height:910},deviceScaleFactor:1});
    await page.goto(url.href);
    await page.waitForSelector('#scene[data-frames]');
    await page.getByRole('button',{name:'Natural',exact:true}).click();
    await page.getByRole('button',{name:'Front',exact:true}).click();
    // Capture DOM composition because WebGL drawing buffers need not survive a frame.
    // Only remove page/stage decoration. The canvas, shader, lights, geometry and shadow stay intact.
    await page.addStyleTag({content:`
      html, body, .layout, .stage, .frame {margin:0!important;padding:0!important;background:transparent!important;}
      .mast,.intro,.specs,.toolbar,.fallback {display:none!important;}
      .stage,.layout {display:block!important;}
      .frame {position:fixed!important;inset:0 auto auto 0!important;min-height:0!important;max-width:none!important;height:${height}px!important;aspect-ratio:auto!important;}
      canvas {outline:none!important;}
    `});
    const attempts = [];
    for (const width of widths) {
      await page.setViewportSize({width:width + 20,height:height + 20});
      await page.locator('.frame').evaluate((element,w) => element.style.setProperty('width',w + 'px','important'),width);
      await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
      const png = await page.locator('.frame').screenshot({omitBackground:true});
      const result = await page.evaluate(async ({png,gutter,allowedAlpha}) => {
        const image = new Image();
        image.src = 'data:image/png;base64,' + png;
        await image.decode();
        const raster = Object.assign(document.createElement('canvas'),{width:image.width,height:image.height});
        const ctx = raster.getContext('2d',{willReadFrequently:true});
        ctx.drawImage(image,0,0);
        const pixels = ctx.getImageData(0,0,image.width,image.height).data;
        const borders = {left:0,right:0,top:0,bottom:0}; let opaque = 0, translucent = 0;
        for (let y = 0; y < image.height; y++) {
          for (let x = 0; x < image.width; x++) {
            const alpha = pixels[4 * (y * image.width + x) + 3];
            if (alpha >= 250) opaque++;
            if (alpha > allowedAlpha && alpha < 200) translucent++;
            if (x < gutter) borders.left = Math.max(borders.left,alpha);
            if (x >= image.width - gutter) borders.right = Math.max(borders.right,alpha);
            if (y < gutter) borders.top = Math.max(borders.top,alpha);
            if (y >= image.height - gutter) borders.bottom = Math.max(borders.bottom,alpha);
          }
        }
        // A live subject and semitransparent shadow must both be present; blank output never passes.
        const validSubject = opaque > 0.005 * image.width * image.height && translucent > 500;
        const fits = validSubject && Object.values(borders).every(alpha => alpha <= allowedAlpha);
        const webp = fits ? raster.toDataURL('image/webp',0.92) : null;
        return {width:image.width,height:image.height,borders,validSubject,webp};
      },{png:png.toString('base64'),gutter,allowedAlpha});
      const { webp,...metrics } = result;
      attempts.push(metrics);
      if (!webp) {
        if (!metrics.validSubject || metrics.borders.top > allowedAlpha || metrics.borders.bottom > allowedAlpha) break;
        continue;
      }
      assert.ok(webp.startsWith('data:image/webp;base64,'),'This browser did not encode RGBA WebP.');
      const decodedBorders = await page.evaluate(async ({webp,gutter}) => {
        const img = new Image(); img.src = webp; await img.decode();
        const canvas = Object.assign(document.createElement('canvas'),{width:img.width,height:img.height});
        const ctx = canvas.getContext('2d',{willReadFrequently:true}); ctx.drawImage(img,0,0);
        const strips = [[0,0,gutter,img.height],[img.width-gutter,0,gutter,img.height],[0,0,img.width,gutter],[0,img.height-gutter,img.width,gutter]];
        return strips.map(rect => {
          const data = ctx.getImageData(...rect).data;
          let max=0; for(let i=3; i<data.length; i+=4) max=Math.max(max,data[i]);
          return max;
        });
      },{webp,gutter});
      if (decodedBorders.some(alpha => alpha > allowedAlpha)) continue;
      await writeFile(temporary,Buffer.from(webp.split(',')[1],'base64'),{flag:'wx'});
      await rename(temporary,output);
      console.log(JSON.stringify({output,gutter,allowedAlpha,attempts},null,2));
      return;
    }
    throw new Error('Poster rejected. No capture fit with a clear 12px perimeter (alpha ≤2/255). Previous poster preserved. If top/bottom failed, widen the Front camera vertical span or raise/lower its target and review the live framing. If only left/right failed, choose a less grazing key angle or support a wider poster capture. Measured attempts: '+JSON.stringify(attempts));
  } finally {
    await browser.close();
    await rm(temporary,{force:true});
  }
}

refresh().catch(error => {console.error(error.message);process.exitCode=1;});
