// Renders a time-driven three.js page to a storyboard (stills + one sheet) or to MP4, frame by frame.
//   node render.mjs [page.html] --storyboard [0,2.5,7]   stills at window.BEATS (or the given times), 960x540
//   node render.mjs [page.html] --draft                  MP4 960x540
//   node render.mjs [page.html]                          MP4 1920x1080
//   options: --fps 30, --size 1080x1920 (a vertical reel; storyboard and draft are half), --query, --suffix
// The page must set window.DURATION and window.seek(t); window.BEATS = [{ t, label }] and
// window.SOUNDS (see audio.js) are optional. Output goes to out/ next to the page. Encodes H.264 + AAC
// inside the browser with WebCodecs + mediabunny, so no ffmpeg is needed. Part of aniMOS; see
// ../../references/video.md for the workflow.
import { launchBrowser } from './browser.mjs';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { basename, dirname, extname, join, sep } from 'node:path';

const args = process.argv.slice(2);
const opt = name => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
const pageName = (args.find(a => a.endsWith('.html')) ?? 'index.html').replaceAll('\\', '/');
const storyboard = args.includes('--storyboard');
const storyTimes = /^[\d.,]+$/.test(opt('--storyboard') ?? '') ? opt('--storyboard').split(',').map(Number) : null;
const draft = args.includes('--draft') || storyboard;
const fps = Number(opt('--fps') ?? 30);
// --query "pt=16&blur=4" passes extra page parameters; --suffix pt keeps that render from overwriting the default one
const query = opt('--query');
const suffix = opt('--suffix') ? `-${opt('--suffix')}` : '';
// --size sets the final frame; draft and storyboard are half of it, so both sides must divide by 4 to stay even
const [fullW, fullH] = (opt('--size') ?? '1920x1080').split('x').map(Number);
if (!(fullW > 0 && fullH > 0 && fullW % 4 === 0 && fullH % 4 === 0)) {
  console.error(`--size must be WIDTHxHEIGHT with both divisible by 4, such as 1920x1080 or 1080x1920 (got "${opt('--size')}")`);
  process.exit(2);
}
const [width, height] = draft ? [fullW / 2, fullH / 2] : [fullW, fullH];

const root = import.meta.dirname;
const out = join(root, dirname(pageName), 'out');
const name = basename(pageName, '.html') + suffix;
// localhost counts as a secure context, which WebCodecs requires. Nothing listens on this
// port: every request is answered from this folder by the route below.
const origin = 'http://localhost:8799';
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4' };
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

// Chrome first, then Playwright's own Chromium; see browser.mjs. The codec fallback below covers the latter.
const browser = await launchBrowser();
try {
  const page = await browser.newPage({ viewport: { width, height } });
  let pageFailed = false;
  // A page error before seek exists means the scene will never become ready: stop at once
  // instead of waiting for the 30 s timeout below.
  let failEarly;
  const earlyError = new Promise((_, reject) => { failEarly = reject; });
  earlyError.catch(() => {});
  page.on('pageerror', e => {
    pageFailed = true;
    console.error('page error:', e.message);
    failEarly(new Error(`the scene threw before it was ready: ${e.message}`));
  });
  page.on('console', m => { if (m.type() === 'error') console.error('page console:', m.text()); });
  await page.route(origin + '/**', async route => {
    const file = join(root, decodeURIComponent(new URL(route.request().url()).pathname));
    if (!file.startsWith(root + sep)) return route.fulfill({ status: 403 });
    try { await route.fulfill({ body: await readFile(file), contentType: types[extname(file)] ?? 'application/octet-stream' }); }
    catch { await route.fulfill({ status: 404 }); }
  });

  await page.goto(`${origin}/${pageName}?render${query ? `&${query}` : ''}`);
  // The page assigns seek last, after fonts and textures have loaded, so this is the "ready" signal.
  const ready = page.waitForFunction(() => typeof window.seek === 'function' && typeof window.DURATION === 'number', null, { timeout: 30000 });
  ready.catch(() => {});
  await Promise.race([ready, earlyError]);
  const gpu = await page.evaluate(() => {
    // Ask a fresh canvas, not the scene's: a scene drawn in 2D has no WebGL context, and getContext returned null
    const gl = document.createElement('canvas').getContext('webgl2');
    if (!gl) return 'no WebGL2';
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    return gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
  });
  console.log(`page=${pageName} ${width}x${height} browser=${browser.version()} gpu="${gpu}"`);
  await mkdir(out, { recursive: true });
  const started = Date.now();

  if (storyboard) {
    const { duration, beats } = await page.evaluate(() => ({ duration: window.DURATION, beats: window.BEATS ?? [] }));
    const shots = (storyTimes ?? (beats.length ? beats.map(b => b.t) : [0, 0.25, 0.5, 0.75, 0.99].map(f => +(f * duration).toFixed(2))))
      .map(t => ({ t, label: beats.find(b => b.t === t)?.label ?? '' }));
    for (const s of shots) {
      await page.evaluate(t => window.seek(t), s.t);
      s.png = await page.screenshot();
      await writeFile(join(out, `${name}-${s.t}s.png`), s.png);
    }
    const gap = 24;
    const sheet = await browser.newPage({ viewport: { width: 2 * width + 3 * gap, height: 300 } });
    await sheet.setContent(`<style>body{margin:0;padding:${gap}px;background:#0d0e11;color:#e9e9ea;font:22px "Segoe UI",system-ui,sans-serif;
      display:grid;grid-template-columns:repeat(2,${width}px);gap:${gap}px}img{display:block;width:100%}p{margin:10px 0 0}b{color:#f0a060}</style>` +
      shots.map((s, i) => `<div><img src="data:image/png;base64,${s.png.toString('base64')}"><p><b>${i + 1} · ${s.t} s</b> &nbsp;${esc(s.label)}</p></div>`).join(''));
    const file = join(out, `${name}-storyboard.png`);
    await sheet.screenshot({ path: file, fullPage: true });
    console.log(`storyboard ${file} (${shots.length} stills) in ${((Date.now() - started) / 1000).toFixed(1)} s`);
  } else {
    const { b64, sound, codec } = await page.evaluate(async fps => {
      const { Output, Mp4OutputFormat, BufferTarget, CanvasSource, AudioBufferSource, QUALITY_HIGH, getFirstEncodableVideoCodec, canEncodeAudio } =
        await import('/node_modules/mediabunny/dist/bundles/mediabunny.min.mjs');
      const canvas = document.querySelector('canvas');
      // H.264 plays everywhere; VP9/AV1 in MP4 are a fallback for browsers built without it.
      const codec = await getFirstEncodableVideoCodec(['avc', 'vp9', 'av1'], { width: canvas.width, height: canvas.height });
      if (!codec) throw new Error(`this browser cannot encode video at ${canvas.width}x${canvas.height}`);
      const output = new Output({ format: new Mp4OutputFormat({ fastStart: 'in-memory' }), target: new BufferTarget() });
      const video = new CanvasSource(canvas, { codec, bitrate: QUALITY_HIGH });
      output.addVideoTrack(video, { frameRate: fps });

      // Sound: window.SOUNDS is mixed offline (audio.js) and added as one AAC track.
      const sounds = window.SOUNDS ?? [];
      let audio = null, buffer = null, sound = 'none';
      if (sounds.length) {
        const { mix } = await import('/audio.js');
        buffer = await mix(sounds, window.DURATION);
        const config = { numberOfChannels: 2, sampleRate: buffer.sampleRate, bitrate: 192000 };
        const codec = (await canEncodeAudio('aac', config)) ? 'aac' : 'opus';
        audio = new AudioBufferSource({ codec, bitrate: 192000 });
        output.addAudioTrack(audio);
        let peak = 0;
        for (let c = 0; c < buffer.numberOfChannels; c++) for (const v of buffer.getChannelData(c)) peak = Math.max(peak, Math.abs(v));
        sound = `${sounds.length} sounds, ${codec}, peak ${(20 * Math.log10(peak || 1e-9)).toFixed(1)} dBFS`;
      }

      await output.start();
      if (audio) { await audio.add(buffer); audio.close(); }
      const frames = Math.round(window.DURATION * fps);
      for (let i = 0; i < frames; i++) {
        await window.seek(i / fps);   // a path-traced scene renders asynchronously
        await video.add(i / fps, 1 / fps);
      }
      video.close();
      await output.finalize();
      const bytes = new Uint8Array(output.target.buffer);
      let s = '';
      for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
      return { b64: btoa(s), sound, codec };
    }, fps);
    const file = join(out, `${name}${draft ? '-draft' : ''}.mp4`);
    const buf = Buffer.from(b64, 'base64');
    await writeFile(file, buf);
    console.log(`video ${file} ${(buf.length / 1e6).toFixed(2)} MB ${codec} ${fps} fps in ${((Date.now() - started) / 1000).toFixed(1)} s  sound: ${sound}`);
    if (codec !== 'avc') console.warn(`warning: no H.264 in this browser, wrote ${codec} in MP4; it will not play in QuickTime or some social uploads`);
  }
  if (pageFailed) process.exitCode = 1;   // a page error may mean wrong frames even though files were written
} finally {
  await browser.close();
}
