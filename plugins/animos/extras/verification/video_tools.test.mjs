// Tests for the video studio's tools, run on a fresh copy of the studio as start-scene.py makes it.
// Run: node --test plugins/animos/extras/verification/video_tools.test.mjs
// Needs Google Chrome and the studio's packages (npm ci in skills/animos/assets/video-studio). Without the
// packages every test is skipped with a NOT_RUN reason; that is not a pass.
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, existsSync, mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { basename, join } from 'node:path';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';

const studio = join(import.meta.dirname, '..', '..', 'skills', 'animos', 'assets', 'video-studio');
const ready = existsSync(join(studio, 'node_modules', 'playwright-core')) && existsSync(join(studio, 'node_modules', 'mediabunny'));
const skip = ready ? false : 'NOT_RUN: run npm ci in skills/animos/assets/video-studio first';
let dir;

// A canvas scene whose seek only draws after a wait, like a path tracer compiling its shader. Red before
// 0.5 s, then blue (or green with ?tint=green). Two sounds at 0.3 s and 0.8 s.
const ASYNC = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#000}canvas{display:block;width:100vw;height:100vh}</style>
<canvas></canvas><script type="module">
const c = document.querySelector('canvas'); c.width = innerWidth; c.height = innerHeight;
const gl = c.getContext('webgl2', { preserveDrawingBuffer: true });
const late = new URLSearchParams(location.search).get('tint') === 'green' ? [0, 1, 0] : [0, 0, 1];
window.seek = async t => { await new Promise(r => setTimeout(r, 40)); gl.clearColor(...(t < 0.5 ? [1, 0, 0] : late), 1); gl.clear(gl.COLOR_BUFFER_BIT); };
window.SOUNDS = [{ t: 0.3, sfx: 'thud', gain: 0.8 }, { t: 0.8, sfx: 'thud', gain: 0.8 }];
window.DURATION = 1.2;
</script>`;

// A scene drawn on a 2D canvas, as pixel art or a doodle would be: red before 0.5 s, then blue.
const FLAT = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>
<canvas></canvas><script>
const c = document.querySelector('canvas'); c.width = innerWidth; c.height = innerHeight; const g = c.getContext('2d');
window.seek = t => { g.fillStyle = t < 0.5 ? '#f00' : '#00f'; g.fillRect(0, 0, c.width, c.height); };
window.DURATION = 1.2;
</script>`;

// A short bar that has run to its end in real time before the capture starts: the stage only matches once it has.
const EARLY = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#222}
#stage{position:relative;width:1920px;height:1080px;background:#fff;overflow:hidden}
#bar{position:absolute;bottom:0;left:0;height:30px;width:100%;background:#f00;transform-origin:left;animation:g .6s linear forwards}@keyframes g{from{transform:scaleX(0)}}</style>
<div id="stage"><div id="bar"></div></div><script>addEventListener('animationend', () => stage.classList.add('ready'))</script>`;

// A plain page that cannot be seeked: a CSS bar grows over 2 s, and Next (ArrowRight) adds a blue box.
const PAGE = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#222}
#stage{position:relative;width:1920px;height:1080px;background:#fff;overflow:hidden}
.bar{position:absolute;left:0;bottom:0;width:100%;height:40px;background:#f00;transform-origin:0 50%;animation:grow 2s linear forwards}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.box{position:absolute;left:100px;top:100px;width:200px;height:200px;background:#00f}</style>
<div id="stage"><div class="bar"></div></div>
<script>addEventListener('keydown', e => { if (e.key === 'ArrowRight') { const b = document.createElement('div'); b.className = 'box'; document.getElementById('stage').append(b); } });</script>`;

// A page moved by its own script: requestAnimationFrame slides a red bar to t / 2 s of the width, as performance.now()
// tells it, and setTimeout adds a blue box 1 s after Next.
const SCRIPTED = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#222}
#stage{position:relative;width:1920px;height:1080px;background:#fff;overflow:hidden}
.bar{position:absolute;left:0;bottom:0;width:0;height:40px;background:#f00}
.box{position:absolute;left:100px;top:100px;width:200px;height:200px;background:#00f}</style>
<div id="stage"><div class="bar"></div></div>
<script>const t0 = performance.now(), bar = document.querySelector('.bar');
const step = () => { bar.style.width = Math.min(1, (performance.now() - t0) / 2000) * 100 + '%'; requestAnimationFrame(step); }; requestAnimationFrame(step);
addEventListener('keydown', e => { if (e.key === 'ArrowRight') setTimeout(() => { const b = document.createElement('div'); b.className = 'box'; document.getElementById('stage').append(b); }, 1000); });</script>`;

// Fits its stage in requestAnimationFrame, has a timer that throws, and starts motion of its own at 0.5 s: a 1 s CSS
// transition below and a 1 s element.animate() above. The box appears when the transition reports that it ended.
const STARTED = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#222}
#stage{position:relative;height:1080px;background:#fff;overflow:hidden}
.bar{position:absolute;left:0;width:0;height:40px;background:#f00}#low{bottom:0;transition:width 1s linear}#high{top:0}
.box{position:absolute;left:100px;top:100px;width:200px;height:200px;background:#00f}</style>
<div id="stage" style="width:1000px"><div class="bar" id="low"></div><div class="bar" id="high"></div></div>
<script>const stage = document.getElementById('stage'), low = document.getElementById('low');
const fit = () => { stage.style.width = Math.min(1920, innerWidth) + 'px'; }; requestAnimationFrame(fit); addEventListener('resize', () => requestAnimationFrame(fit));
setTimeout(() => { throw new Error('boom'); }, 300);
setTimeout(() => { low.style.width = '100%'; document.getElementById('high').animate([{ width: '0' }, { width: '100%' }], { duration: 1000, fill: 'forwards' }); }, 500);
low.addEventListener('transitionend', () => { const b = document.createElement('div'); b.className = 'box'; stage.append(b); });</script>`;

// A 2D scene that carries state between seek calls: the box moves on every call, not with t.
const CARRIED = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>
<canvas></canvas><script>
const c = document.querySelector('canvas'); c.width = innerWidth; c.height = innerHeight; const g = c.getContext('2d'); let x = 0;
window.seek = t => { x += 40; g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.fillStyle = '#fff'; g.fillRect(x % c.width, 100, 80, 80); };
window.DURATION = 1.2;
</script>`;

// A title ("Two words": 1.5 s + 2 x 0.3 s = 2.1 s to read) that TEXTS reports from 0.2 s, or from 2.5 s with ?late.
const TITLE = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>
<canvas></canvas><script>
const c = document.querySelector('canvas'); c.width = innerWidth; c.height = innerHeight; const g = c.getContext('2d');
const start = new URLSearchParams(location.search).has('late') ? 2.5 : 0.2;
window.seek = t => { g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); if (t >= start) { g.fillStyle = '#fff'; g.font = '80px sans-serif'; g.fillText('Two words', c.width * 0.4, c.height * 0.5); } };
window.TEXTS = t => t >= start ? [{ id: 'title', text: 'Two words', x0: innerWidth * 0.4, y0: innerHeight * 0.45, x1: innerWidth * 0.6, y1: innerHeight * 0.55 }] : [];
window.DURATION = 3.5;
</script>`;

// A scene that keeps the first t it is asked for and draws from t minus that: red for 0.3 s after the first seek,
// then blue. The video seeks from 0, so it is blue at 0.6 s; a direct seek to 0.6 s draws red.
const FIRST = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>
<canvas></canvas><script>
const c = document.querySelector('canvas'); c.width = innerWidth; c.height = innerHeight; const g = c.getContext('2d'); let t0;
window.seek = t => { t0 ??= t; g.fillStyle = t - t0 < 0.3 ? '#f00' : '#00f'; g.fillRect(0, 0, c.width, c.height); };
window.DURATION = 1.2;
</script>`;

// A 2 s pan over coloured bars at 30 fps, with one planted motion fault per ?mode. Frame i = round(t * 30).
// Clean: clean (8 px a frame), still, pulldown (a 24 fps picture shown at 30 fps: one repeat in five, which is normal).
// Faults: hold (a 24 fps clip at half speed: pictures held 2 and 3 frames), zoom (a slow zoom that steps in whole
// even widths, so it holds 3-4 frames), hitch (one duplicated frame at 1 s), flash (one bright frame at 1 s),
// flicker (brightness alternating for 12 frames), pop (one frame of another picture at 1 s), creep (a still that
// moves 1 px every 8 frames, like a slow zoom of an end card done in whole pixels).
// Cuts: cut (a hard cut to other bars at 1 s, which is not a fault), cuthold (the shot's last picture held 4 frames
// before that cut, as when a clip shorter than its slot is padded with its last frame).
const MOTION = `<!doctype html><meta charset="utf-8"><style>html,body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>
<canvas></canvas><script>
const c = document.querySelector('canvas'); c.width = innerWidth; c.height = innerHeight; const g = c.getContext('2d'), W = c.width, H = c.height;
const mode = new URLSearchParams(location.search).get('mode') ?? 'clean';
// bars of uneven width and lightness that travel with x (bar k sits at k * 24 - x), so no shift repeats the picture
const hash = k => { const s = Math.sin(k * 12.9898) * 43758.5453; return s - Math.floor(s); };
function bars(x, hue = 0, bg = '#203040') {
  g.fillStyle = bg; g.fillRect(0, 0, W, H);
  const k0 = Math.floor(x / 24) - 2;
  for (let k = k0; k < k0 + W / 24 + 4; k++) {
    g.fillStyle = 'hsl(' + ((k * 47 + hue) % 360 + 360) % 360 + ',60%,' + (25 + hash(k) * 50) + '%)';
    g.fillRect(k * 24 - x, H * (0.1 + hash(k + 99) * 0.2), 6 + hash(k + 7) * 14, H * 0.6);
  }
}
const base = document.createElement('canvas'); base.width = W; base.height = H;
window.seek = t => {
  const i = Math.round(t * 30);
  if (mode === 'zoom') {
    if (!base.done) { bars(0); base.getContext('2d').drawImage(c, 0, 0); base.done = true; }
    const w = 2 * Math.floor(W * (1 + i * 0.0006) / 2), h = Math.round(w * H / W);
    g.drawImage(base, Math.round((W - w) / 2), Math.round((H - h) / 2), w, h);
    return;
  }
  const x = mode === 'still' ? 0 : mode === 'creep' ? Math.floor(i / 8) : mode === 'pulldown' ? Math.floor(i * 24 / 30) * 10 : mode === 'hold' ? Math.floor(i * 12 / 30) * 20
    : mode === 'hitch' ? (i < 30 ? i : i - 1) * 8 : mode === 'cut' ? (i < 30 ? i : i + 60) * 8
    : mode === 'cuthold' ? (i < 30 ? Math.min(i, 26) : i + 60) * 8 : i * 8;
  const second = (mode === 'cut' || mode === 'cuthold') && i >= 30;   // the shot after the cut: other bars on a light ground
  bars(x, (mode === 'pop' && i === 30) || second ? 180 : 0, second ? '#d8c8a0' : undefined);
  if (mode === 'flash' && i === 30) { g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(0, 0, W, H); }
  if (mode === 'flicker' && i >= 20 && i < 32) { g.fillStyle = i % 2 ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)'; g.fillRect(0, 0, W, H); }
};
window.DURATION = 2;
</script>`;

// FLAT, 6 s long with beats at 0.5 s and 2.5 s: the check must still sample 10%, 50% and 90% (0.6, 3 and 5.4 s).
const BEATS = FLAT.replace('window.DURATION = 1.2;', 'window.DURATION = 6; window.BEATS = [{ t: 0.5 }, { t: 2.5 }];');

// Playwright's own Chromium, which render.mjs falls back to when no Chrome is installed
const bundled = ready ? (await import(pathToFileURL(join(studio, 'node_modules', 'playwright-core', 'index.mjs')).href)).chromium.executablePath() : '';
const noBundled = skip || (existsSync(bundled) ? false : "NOT_RUN: Playwright's Chromium is not installed (npx playwright-core install chromium)");

before(() => {
  if (!ready) return;
  dir = mkdtempSync(join(tmpdir(), 'animos-video-test-'));
  // the same rule as start-scene.py's ignore_patterns: these names are left out at any depth
  cpSync(studio, dir, { recursive: true, filter: s => !['node_modules', 'out', '__pycache__', '.git'].includes(basename(s)) });
  symlinkSync(join(studio, 'node_modules'), join(dir, 'node_modules'), 'junction');
  mkdirSync(join(dir, 'projects', 't'), { recursive: true });
  writeFileSync(join(dir, 'projects', 't', 'async.html'), ASYNC);
  writeFileSync(join(dir, 'projects', 't', 'page.html'), PAGE);
  writeFileSync(join(dir, 'projects', 't', 'scripted.html'), SCRIPTED);
  writeFileSync(join(dir, 'projects', 't', 'started.html'), STARTED);
  writeFileSync(join(dir, 'projects', 't', 'early.html'), EARLY);
  writeFileSync(join(dir, 'projects', 't', 'flat.html'), FLAT);
  writeFileSync(join(dir, 'projects', 't', 'carried.html'), CARRIED);
  writeFileSync(join(dir, 'projects', 't', 'title.html'), TITLE);
  writeFileSync(join(dir, 'projects', 't', 'first.html'), FIRST);
  writeFileSync(join(dir, 'projects', 't', 'beats.html'), BEATS);
  writeFileSync(join(dir, 'projects', 't', 'motion.html'), MOTION);
});
after(() => {
  if (!dir) return;
  rmSync(join(dir, 'node_modules'));   // the link only, never the studio's packages
  rmSync(dir, { recursive: true, force: true });
});

const run = (script, ...args) => {
  const r = spawnSync(process.execPath, [join(dir, script), ...args], { cwd: dir, encoding: 'utf8', timeout: 300000 });
  assert.equal(r.status, 0, `${script} failed:\n${r.stdout}\n${r.stderr}`);
  return r.stdout;
};

// Decode a file and read pixel colours at given times, from the file itself (not from the page).
async function probe(video, times, points) {
  const { chromium } = await import(pathToFileURL(join(studio, 'node_modules', 'playwright-core', 'index.mjs')).href);
  const browser = await chromium.launch({ channel: 'chrome' });
  try {
    const p = await browser.newPage();
    await p.route('http://localhost:8799/**', async r => {
      const path = decodeURIComponent(new URL(r.request().url()).pathname);
      if (path === '/') return r.fulfill({ body: '<!doctype html><input type="file" id="f">', contentType: 'text/html' });
      r.fulfill({ body: await import('node:fs/promises').then(f => f.readFile(join(dir, path))), contentType: 'text/javascript' });
    });
    await p.goto('http://localhost:8799/');
    await p.setInputFiles('#f', join(dir, video));
    return await p.evaluate(async ([times, points]) => {
      const { Input, ALL_FORMATS, BlobSource, CanvasSink } = await import('/node_modules/mediabunny/dist/bundles/mediabunny.min.mjs');
      const input = new Input({ source: new BlobSource(document.getElementById('f').files[0]), formats: ALL_FORMATS });
      const track = await input.getPrimaryVideoTrack(), w = track.displayWidth, h = track.displayHeight;
      const sink = new CanvasSink(track, { width: w, height: h, fit: 'fill' });
      const out = [];
      for (const t of times) {
        const g = (await sink.getCanvas(t)).canvas.getContext('2d');
        out.push(points.map(([x, y]) => [...g.getImageData(Math.round(x * (w - 1)), Math.round(y * (h - 1)), 1, 1).data.slice(0, 3)]));
      }
      return out;
    }, [times, points]);
  } finally { await browser.close(); }
}
const is = ([r, g, b], [R, G, B]) => Math.abs(r - R) < 60 && Math.abs(g - G) < 60 && Math.abs(b - B) < 60;
const RED = [255, 0, 0], BLUE = [0, 0, 255], GREEN = [0, 255, 0], WHITE = [255, 255, 255];

test('render.mjs waits for a seek that answers later', { skip }, async () => {
  run('render.mjs', 'projects/t/async.html', '--draft', '--fps', '10');
  const [[early], [late]] = await probe('projects/t/out/async-draft.mp4', [0, 0.6], [[0.5, 0.5]]);
  assert.ok(is(early, RED), `frame at 0 s should be red, was ${early}: the frame was taken before seek had drawn`);
  assert.ok(is(late, BLUE), `frame at 0.6 s should be blue, was ${late}`);
});

test('render.mjs passes page parameters and keeps that render apart', { skip }, async () => {
  run('render.mjs', 'projects/t/async.html', '--draft', '--fps', '10', '--query', 'tint=green', '--suffix', 'green');
  assert.ok(existsSync(join(dir, 'projects/t/out/async-green-draft.mp4')), 'the suffix names the file');
  const [[late]] = await probe('projects/t/out/async-green-draft.mp4', [0.6], [[0.5, 0.5]]);
  assert.ok(is(late, GREEN), `the query reached the page: frame at 0.6 s should be green, was ${late}`);
});

test('render.mjs renders a scene drawn on a 2D canvas', { skip }, async () => {
  run('render.mjs', 'projects/t/flat.html', '--draft', '--fps', '10');
  const [[early], [late]] = await probe('projects/t/out/flat-draft.mp4', [0, 0.6], [[0.5, 0.5]]);
  assert.deepEqual([is(early, RED), is(late, BLUE)], [true, true], `2D frames should be red then blue: ${early} / ${late}`);
});

test('render.mjs --size makes a vertical video, and refuses a size it cannot halve', { skip }, () => {
  run('render.mjs', 'projects/t/async.html', '--draft', '--fps', '10', '--size', '1080x1920', '--suffix', 'tall');
  const info = JSON.parse(run('frames.mjs', 'projects/t/out/async-tall-draft.mp4', 'projects/t/out/tall.png', '0.6').trim().split('\n').at(-1));
  assert.equal(info.video, 'avc 540x960', 'the draft is half of 1080x1920');
  const bad = spawnSync(process.execPath, [join(dir, 'render.mjs'), 'projects/t/async.html', '--size', '1081x1920'], { cwd: dir, encoding: 'utf8', timeout: 60000 });
  assert.notEqual(bad.status, 0, 'an odd size is refused');
  assert.match(bad.stderr + bad.stdout, /--size/);
});

test('frames.mjs reads tracks and sound onsets from the file', { skip }, () => {
  run('render.mjs', 'projects/t/async.html', '--draft', '--fps', '10');
  const info = JSON.parse(run('frames.mjs', 'projects/t/out/async-draft.mp4', 'projects/t/out/sheet.png', '0.2,0.9').trim().split('\n').at(-1));
  assert.equal(info.frames, 12);
  assert.equal(info.duration, 1.2);
  assert.deepEqual(info.shots.map(s => s.decodedAt), [0.2, 0.9]);
  assert.equal(info.onsets.length, 2, `two sounds, found ${info.onsets}`);
  info.onsets.forEach((o, i) => assert.ok(Math.abs(o - [0.3, 0.8][i]) <= 0.03, `onset ${o} should be near ${[0.3, 0.8][i]}`));
  assert.ok(existsSync(join(dir, 'projects/t/out/sheet.png')));
});

test('capture.mjs sets CSS animation time per frame and presses Next on cue', { skip }, async () => {
  run('capture.mjs', 'projects/t/page.html', 'projects/t/out/page.mp4', '--seconds', '2', '--fps', '10', '--cues', '1:next', '--stage', '#stage');
  // the bar's right end is at t / 2 s of the width; the box appears at the cue
  const [a, b, c] = await probe('projects/t/out/page.mp4', [0.5, 0.9, 1.5], [[0.2, 0.985], [0.3, 0.985], [0.7, 0.985], [0.8, 0.985], [0.1, 0.18]]);
  assert.deepEqual([is(a[0], RED), is(a[1], WHITE)], [true, true], `at 0.5 s the bar should end at 25 %: ${a}`);
  assert.ok(is(b[4], WHITE), `no box before the cue at 1 s: ${b[4]}`);
  assert.deepEqual([is(c[2], RED), is(c[3], WHITE), is(c[4], BLUE)], [true, true, true], `at 1.5 s the bar ends at 75 % and the box is there: ${c}`);
});

test('capture.mjs --clock steps script-driven motion with the video time', { skip }, async () => {
  run('capture.mjs', 'projects/t/scripted.html', 'projects/t/out/scripted.mp4', '--seconds', '2', '--fps', '10', '--cues', '0.5:next', '--stage', '#stage', '--clock');
  const [a, b, c] = await probe('projects/t/out/scripted.mp4', [0.5, 1.3, 1.7], [[0.2, 0.985], [0.3, 0.985], [0.6, 0.985], [0.7, 0.985], [0.8, 0.985], [0.9, 0.985], [0.1, 0.18]]);
  assert.deepEqual([is(a[0], RED), is(a[1], WHITE)], [true, true], `at 0.5 s the bar should end at 25 %: ${a}`);
  assert.deepEqual([is(b[2], RED), is(b[3], WHITE), is(b[6], WHITE)], [true, true, true], `at 1.3 s the bar ends at 65 % and the timer has not fired: ${b}`);
  assert.deepEqual([is(c[4], RED), is(c[5], WHITE), is(c[6], BLUE)], [true, true, true], `at 1.7 s the bar ends at 85 % and the box is there: ${c}`);
  // control: the page's CSS animation is still set from the video time, not run twice
  run('capture.mjs', 'projects/t/page.html', 'projects/t/out/page-clock.mp4', '--seconds', '1', '--fps', '10', '--stage', '#stage', '--clock');
  const [d] = await probe('projects/t/out/page-clock.mp4', [0.5], [[0.2, 0.985], [0.3, 0.985]]);
  assert.deepEqual([is(d[0], RED), is(d[1], WHITE)], [true, true], `with --clock a CSS bar at 0.5 s still ends at 25 %: ${d}`);
});

test('capture.mjs --clock times motion a script starts later, and keeps a page error out of the way', { skip }, async () => {
  const got = spawnSync(process.execPath, [join(dir, 'capture.mjs'), 'projects/t/started.html', 'projects/t/out/started.mp4', '--seconds', '2', '--fps', '10', '--stage', '#stage', '--clock'], { cwd: dir, encoding: 'utf8', timeout: 300000 });
  assert.match(got.stdout, /"pageErrors":\["[^"]*boom/, got.stderr);
  const [a, b] = await probe('projects/t/out/started.mp4', [1, 1.8], [[0.4, 0.985], [0.6, 0.985], [0.4, 0.015], [0.6, 0.015], [0.1, 0.18]]);
  assert.deepEqual([is(a[0], RED), is(a[1], WHITE), is(a[2], RED), is(a[3], WHITE), is(a[4], WHITE)], [true, true, true, true, true], `at 1 s both bars are half way: ${a}`);
  assert.deepEqual([is(b[1], RED), is(b[3], RED), is(b[4], BLUE)], [true, true, true], `at 1.8 s both are done and transitionend has fired: ${b}`);
});

test('capture.mjs --clock rewinds an animation that ended while the page loaded', { skip }, async () => {
  run('capture.mjs', 'projects/t/early.html', 'projects/t/out/early.mp4', '--seconds', '1', '--fps', '10', '--stage', '#stage.ready', '--clock');
  const [a, b] = await probe('projects/t/out/early.mp4', [0.3, 0.8], [[0.4, 0.985], [0.6, 0.985]]);
  assert.deepEqual([is(a[0], RED), is(a[1], WHITE), is(b[1], RED)], [true, true, true], `half way at 0.3 s, done at 0.8 s: ${a} / ${b}`);
});

test('shot.mjs and ab.mjs write their images', { skip }, () => {
  assert.match(run('shot.mjs', 'projects/t/async.html', '0.6', 'projects/t/out/shot.png'), /seek\(0\.6\) took/);
  assert.ok(existsSync(join(dir, 'projects/t/out/shot.png')));
  run('ab.mjs', 'projects/t/async.html', 'projects/t/async.html?tint=green', 'projects/t/out/ab.png', '0.6');
  assert.ok(existsSync(join(dir, 'projects/t/out/ab.png')));
});

const status = (script, ...args) => spawnSync(process.execPath, [join(dir, script), ...args], { cwd: dir, encoding: 'utf8', timeout: 300000 });

test('determinism.mjs passes a scene drawn from t and fails one that carries state', { skip }, () => {
  assert.match(run('determinism.mjs', 'projects/t/flat.html'), /deterministic:/);
  const bad = status('determinism.mjs', 'projects/t/carried.html');
  assert.equal(bad.status, 1, `carried state must fail:\n${bad.stdout}\n${bad.stderr}`);
  assert.match(bad.stderr, /not deterministic/);
  const first = status('determinism.mjs', 'projects/t/first.html');
  assert.equal(first.status, 1, `state set by the first seek must fail:\n${first.stdout}\n${first.stderr}`);
  assert.match(run('determinism.mjs', 'projects/t/beats.html'), /deterministic: 5 times/, 'beats at 0.5 s and 2.5 s plus 0.6, 3 and 5.4 s');
});

test('readcheck.mjs times TEXTS and never passes a page without them', { skip }, () => {
  assert.match(run('readcheck.mjs', 'projects/t/title.html'), /texts readable/);
  assert.equal(status('readcheck.mjs', 'projects/t/title.html?late').status, 1, 'a title held 1 s fails');
  assert.equal(status('readcheck.mjs', 'projects/t/flat.html').status, 2, 'no TEXTS is not checked, not a pass');
});

test('motion.mjs passes clean motion and flags each planted motion fault', { skip }, () => {
  const want = { clean: null, still: null, pulldown: null, hold: 'hold', zoom: 'hold', hitch: 'hitch', flash: 'flash', flicker: 'flicker', pop: 'pop', creep: 'stepped' };
  const seen = {};
  for (const [mode, kind] of Object.entries(want)) {
    run('render.mjs', 'projects/t/motion.html', '--draft', '--fps', '30', '--query', `mode=${mode}`, '--suffix', mode);
    const r = status('motion.mjs', `projects/t/out/motion-${mode}-draft.mp4`);
    const out = r.stdout.trim().split('\n').at(-1);
    let info;
    try { info = JSON.parse(out); } catch { assert.fail(`${mode}: no JSON result (exit ${r.status}):\n${r.stdout}\n${r.stderr}`); }
    seen[mode] = info.findings.map(f => `${f.kind}@${f.t0}`);
    assert.equal(info.frames, 60, `${mode}: 2 s at 30 fps`);
    if (kind) {
      assert.equal(r.status, 1, `${mode} must fail: ${seen[mode]}`);
      assert.ok(info.findings.some(f => f.kind === kind), `${mode} must be found as ${kind}, found ${seen[mode]}`);
    } else assert.equal(r.status, 0, `${mode} is clean and must pass, found ${seen[mode]}`);
  }
  // the faults at 1 s are placed at 1 s
  for (const mode of ['hitch', 'flash', 'pop']) assert.ok(seen[mode].some(s => Math.abs(Number(s.split('@')[1]) - 1) <= 0.07), `${mode} near 1 s: ${seen[mode]}`);
  run('motion.mjs', 'projects/t/out/motion-clean-draft.mp4', '--strips', 'projects/t/out/strips');
  assert.equal(status('motion.mjs', 'projects/t/out/motion-flash-draft.mp4', '--strips', 'projects/t/out/strips').status, 1);
  assert.ok(existsSync(join(dir, 'projects/t/out/strips/motion-flash-draft-01-flash.png')), 'a strip for the flash');
});

test('motion.mjs names findings next to a cut and honours a list of accepted findings', { skip }, () => {
  for (const mode of ['cut', 'cuthold', 'hold']) run('render.mjs', 'projects/t/motion.html', '--draft', '--fps', '30', '--query', `mode=${mode}`, '--suffix', mode);
  const check = (mode, ...more) => {
    const r = status('motion.mjs', `projects/t/out/motion-${mode}-draft.mp4`, ...more);
    try { return { ...r, info: JSON.parse(r.stdout.trim().split('\n').at(-1)) }; } catch { return { ...r, info: null }; }
  };
  const cut = check('cut');
  assert.equal(cut.status, 0, `a plain cut is not a fault:\n${cut.stdout}\n${cut.stderr}`);
  assert.deepEqual(cut.info.cuts, [1], 'the cut at 1 s is found');
  const held = check('cuthold');
  assert.equal(held.status, 1, `the held end of a shot must fail:\n${held.stdout}`);
  const hold = held.info.findings.find(f => f.kind === 'hold');
  assert.ok(hold, `a hold before the cut, found ${held.info.findings.map(f => f.kind)}`);
  assert.equal(hold.atCut, 1, 'the hold is named as next to the cut at 1 s');
  assert.match(held.stdout, /next to a cut/, 'the summary points at the edit');
  const inside = check('hold');
  assert.ok(inside.info.findings.length && inside.info.findings.every(f => f.atCut === null), 'a hold inside a shot is not at a cut');

  const accept = (name, list) => { writeFileSync(join(dir, 'projects/t/out', name), JSON.stringify(list)); return `projects/t/out/${name}`; };
  const others = held.info.findings.filter(f => f !== hold).map(f => ({ kind: f.kind, t: f.t0, reason: 'other planted finding' }));
  const ok = check('cuthold', '--accept', accept('ok.json', [{ kind: 'hold', t: hold.t0, reason: 'clip end padded, accepted in the test' }, ...others, { kind: 'flash', t: 1.5, reason: 'no longer there' }]));
  assert.equal(ok.status, 0, `every finding accepted passes:\n${ok.stdout}\n${ok.stderr}`);
  assert.equal(ok.info.findings.find(f => f.kind === 'hold').accepted, 'clip end padded, accepted in the test');
  assert.deepEqual(ok.info.unusedAccepts.map(a => a.kind), ['flash'], 'an accepted finding that is gone is reported');
  assert.match(ok.stdout, /no longer found/);
  assert.equal(check('cuthold', '--accept', accept('kind.json', [{ kind: 'flash', t: hold.t0, reason: 'wrong kind' }])).status, 1, 'an entry of another kind hides nothing');
  assert.equal(check('cuthold', '--accept', accept('bare.json', [{ kind: 'hold', t: hold.t0 }])).status, 2, 'an accepted finding needs a reason');
});

test('every studio script falls back to Playwright Chromium without a usable Chrome channel', { skip: noBundled }, () => {
  const env = { ...process.env, ANIMOS_BROWSER_CHANNEL: 'no-such-channel' };
  delete env.ANIMOS_BROWSER_EXECUTABLE;
  for (const [script, args, want] of [
    ['render.mjs', ['projects/t/async.html', '--draft', '--fps', '10', '--suffix', 'fb'], /video /],
    ['frames.mjs', ['projects/t/out/async-fb-draft.mp4', 'projects/t/out/fb-sheet.png', '0.2'], /"frames":12/],
    ['shot.mjs', ['projects/t/async.html', '0.6', 'projects/t/out/fb-shot.png'], /seek\(0\.6\) took/],
    ['ab.mjs', ['projects/t/async.html', 'projects/t/async.html?tint=green', 'projects/t/out/fb-ab.png', '0.6'], /wrote/],
    ['capture.mjs', ['projects/t/page.html', 'projects/t/out/fb-page.mp4', '--seconds', '1', '--fps', '10', '--stage', '#stage'], /"codec":"(avc|vp9|av1)"/],
    ['render.mjs', ['projects/t/motion.html', '--draft', '--fps', '30', '--query', 'mode=clean', '--suffix', 'fb'], /video /],
    ['motion.mjs', ['projects/t/out/motion-fb-draft.mp4'], /motion ok: 60 frames/],
    ['determinism.mjs', ['projects/t/flat.html'], /deterministic:/],
    ['readcheck.mjs', ['projects/t/title.html'], /texts readable/]]) {
    const r = spawnSync(process.execPath, [join(dir, script), ...args], { cwd: dir, encoding: 'utf8', timeout: 300000, env });
    assert.equal(r.status, 0, `${script} without a usable Chrome channel:\n${r.stdout}\n${r.stderr}`);
    assert.match(r.stdout, want);
  }
});
