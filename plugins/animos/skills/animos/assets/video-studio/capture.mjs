// Deterministic MP4 from an HTML page that is not seekable, such as an exported conductMOS presentation.
//   node capture.mjs <page.html> <out.mp4> [--seconds 10] [--fps 30] [--cues 3:next,6.5:next] [--stage ".audience .stage"] [--clock]
// At each cue time it presses the page's Next key (ArrowRight). For every frame it pauses all CSS/Web
// Animations in every frame of the page, iframes included, sets each to the video time since that frame
// was created, screenshots the stage element at 1920x1080 and encodes H.264 in the browser with mediabunny
// (no FFmpeg; VP9 or AV1 when the browser has no H.264 encoder). Script-driven motion runs in real time and lands wrong,
// unless --clock is given: then Date, performance.now and timers stand still and requestAnimationFrame is called by hand,
// about 60 times per second of video, and each animation counts from when it first appeared. Not covered: motion computed in a worker, <video>, and unseeded Math.random.
import { launchBrowser } from './browser.mjs';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { join, extname, sep, dirname } from 'node:path';

const args = process.argv.slice(2).filter(a => a !== '--clock'), useClock = process.argv.includes('--clock');
const opt = (name, d) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : d; };
const [pageName, outFile] = args.filter(a => !a.startsWith('--') && !args[args.indexOf(a) - 1]?.startsWith('--'));
const seconds = Number(opt('--seconds', 10)), fps = Number(opt('--fps', 30)), stageSel = opt('--stage', '.audience .stage');
const cues = (opt('--cues', '') || '').split(',').filter(Boolean).map(c => { const [t, a] = c.split(':'); return { t: Number(t), action: a }; }).sort((a, b) => a.t - b.t);
const W = 1920, H = 1080, root = import.meta.dirname, origin = 'http://localhost:8799';
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json' };

await mkdir(dirname(outFile), { recursive: true });   // before minutes of capture, not after
const browser = await launchBrowser();
const serve = async route => {
  const path = decodeURIComponent(new URL(route.request().url()).pathname);
  if (path === '/') return route.fulfill({ body: '<!doctype html><title>encoder</title>', contentType: 'text/html' });
  const file = join(root, path);
  if (!file.startsWith(root + sep)) return route.fulfill({ status: 403 });
  try { await route.fulfill({ body: await readFile(file), contentType: types[extname(file)] ?? 'application/octet-stream' }); } catch { await route.fulfill({ status: 404 }); }
};
try {
  const page = await browser.newPage({ viewport: { width: 1936, height: 1300 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  if (useClock) {
    await page.clock.install({ time: new Date('2026-01-01T00:00:00Z') });
    await page.clock.pauseAt(new Date('2026-01-01T00:00:01Z'));
    // Playwright's own fake requestAnimationFrame fires every 16 ms, up to half a video frame away from the frame taken
    await page.addInitScript(() => {
      let queue = new Map(), due = queue, id = 0;
      window.requestAnimationFrame = f => { queue.set(++id, f); return id; };
      window.cancelAnimationFrame = i => { queue.delete(i); due.delete(i); };
      window.__animosFrame = () => { due = queue; queue = new Map(); for (const f of due.values()) try { f(performance.now()); } catch (e) { reportError(e); } window.__animosMotion(); };
      // Pause every animation as soon as it exists, so none runs in real time, and set it from the page's own clock.
      const first = new Map();
      window.__animosMotion = () => {
        const now = performance.now();
        for (const a of document.getAnimations()) {
          // One that ended while the page loaded ran in real time, so it is rewound; one ended here is done.
          if (!first.has(a)) first.set(a, now);
          else if (a.playState === 'finished') continue;
          const ms = now - first.get(a), end = a.effect?.getComputedTiming().endTime ?? Infinity;
          if (Number.isFinite(end) && ms >= end) { a.finish(); continue; }   // so transitionend and .finished still arrive
          a.pause(); a.currentTime = ms;
        }
      };
    });
  }
  await page.route(origin + '/**', serve);
  await page.goto(`${origin}/${pageName.replaceAll('\\', '/')}`);
  await page.waitForSelector(stageSel);
  const callFrames = async () => { for (const f of page.frames()) await f.evaluate(() => window.__animosFrame?.()).catch(() => {}); };
  // Size the window until the stage is exactly 1920x1080 CSS px (the player scales the stage to fit)
  let box;
  for (let k = 0; k < 4; k++) {
    box = await page.locator(stageSel).boundingBox();
    if (Math.abs(box.width - W) < 0.5 && Math.abs(box.height - H) < 0.5) break;
    const vp = page.viewportSize();
    await page.setViewportSize({ width: Math.round(vp.width + (W - box.width)), height: Math.max(vp.height, Math.round(vp.height + (H - box.height)) + 200) });
    await page.waitForTimeout(100);
    if (useClock) await callFrames();   // a player may fit its stage in requestAnimationFrame
  }
  if (Math.abs(box.width - W) >= 0.5 || Math.abs(box.height - H) >= 0.5) throw new Error(`stage is ${box.width}x${box.height}, not ${W}x${H}`);

  const enc = await browser.newPage();
  await enc.route(origin + '/**', serve);
  await enc.goto(origin + '/');
  const codec = await enc.evaluate(async ([W, H, fps]) => {
    const { Output, Mp4OutputFormat, BufferTarget, CanvasSource, QUALITY_HIGH, getFirstEncodableVideoCodec } = await import('/node_modules/mediabunny/dist/bundles/mediabunny.min.mjs');
    const canvas = new OffscreenCanvas(W, H), ctx = canvas.getContext('2d');
    // Playwright's Chromium may have no H.264 encoder; take the first codec it has, as render.mjs does
    const codec = await getFirstEncodableVideoCodec(['avc', 'vp9', 'av1'], { width: W, height: H });
    if (!codec) throw new Error(`this browser cannot encode video at ${W}x${H}`);
    const output = new Output({ format: new Mp4OutputFormat({ fastStart: 'in-memory' }), target: new BufferTarget() });
    const source = new CanvasSource(canvas, { codec, bitrate: QUALITY_HIGH });
    output.addVideoTrack(source, { frameRate: fps });
    await output.start();
    Object.assign(window, { output, source, ctx });
    return codec;
  }, [W, H, fps]);

  const births = new Map();          // Playwright frame -> video time it first appeared
  const log = [];
  let next = 0;
  const frames = Math.round(seconds * fps), ticks = Math.max(1, Math.round(60 / fps));
  const clockStart = useClock && await page.evaluate(() => Date.now());
  const runClockTo = async ms => {   // a timer that throws ends runFor early: note the error and run the rest
    for (let left = clockStart + ms - await page.evaluate(() => Date.now()), tries = 0; left > 0 && tries < 100; tries++) {
      await page.clock.runFor(left).catch(e => errors.push(e.message));
      left = clockStart + ms - await page.evaluate(() => Date.now());
    }
  };
  for (let i = 0; i < frames; i++) {
    const t = i / fps;
    if (useClock) for (let k = 1; k <= ticks && i; k++) {   // up to t, before a cue at t is pressed
      const ms = Math.round((t - (ticks - k) / ticks / fps) * 1000);
      await runClockTo(ms);
      if (k < ticks) await callFrames();
    }
    while (next < cues.length && cues[next].t <= t + 1e-9) {
      if (cues[next].action !== 'next') throw new Error(`unknown cue action ${cues[next].action}`);
      await page.keyboard.press('ArrowRight');
      await page.waitForTimeout(50);
      log.push({ cue: cues[next].t, atFrame: i });
      next++;
    }
    if (useClock) await callFrames();
    for (const f of page.frames()) {
      if (!births.has(f)) {
        births.set(f, t);
        if (f !== page.mainFrame()) log.push({ iframeBornAt: +t.toFixed(3), atFrame: i });
        // A new iframe creates its animations while it loads; pausing before that let ~0.06 s run (measured)
        await f.waitForLoadState('load').catch(() => {});
      }
      if (useClock) continue;   // __animosFrame has set the animations
      const ms = (t - births.get(f)) * 1000;
      await f.evaluate(ms => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; } }, ms).catch(() => {});
    }
    const png = await page.screenshot({ clip: { x: box.x, y: box.y, width: W, height: H }, animations: 'allow' });
    await enc.evaluate(async ([b64, t, dt]) => {
      const bmp = await createImageBitmap(new Blob([Uint8Array.from(atob(b64), c => c.charCodeAt(0))], { type: 'image/png' }));
      window.ctx.drawImage(bmp, 0, 0); bmp.close();
      await window.source.add(t, dt);
    }, [png.toString('base64'), t, 1 / fps]);
  }
  const b64 = await enc.evaluate(async () => {
    window.source.close(); await window.output.finalize();
    const bytes = new Uint8Array(window.output.target.buffer); let s = '';
    for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
    return btoa(s);
  });
  const buf = Buffer.from(b64, 'base64');
  await writeFile(outFile, buf);
  console.log(JSON.stringify({ out: outFile, bytes: buf.length, frames, fps, codec, stage: `${box.width}x${box.height}`, log, pageErrors: errors }));
  if (codec !== 'avc') console.warn(`warning: no H.264 in this browser, wrote ${codec} in MP4; it will not play in QuickTime or some social uploads`);
  if (errors.length) process.exitCode = 1;
} finally {
  await browser.close();
}
