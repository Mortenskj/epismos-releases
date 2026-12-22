// Checks the scene contract "everything visible is a pure function of t": the same t must draw the same frame
// whatever was drawn before it, and as the first seek of a fresh page load. render.mjs renders frames in order from 0
// and the storyboard jumps straight to a time in its own page load, so carried state, state set by the first seek
// or unseeded randomness makes them disagree.
//   node determinism.mjs <page.html[?query]> [t1,t2,...]      times default to BEATS plus 10%, 50% and 90%
// Exit 0: every time drew the same frame in all three passes. Exit 1: a mismatch, or the page threw.
// Idea adapted from pixelfx tools/check.mjs ("the same t twice gives the same frame"), MIT, patch-gg/pixelfx.
import { launchBrowser } from './browser.mjs';
import { readFile } from 'node:fs/promises';
import { join, extname, sep } from 'node:path';

const [arg, timesArg] = process.argv.slice(2);
if (!arg) { console.error('usage: node determinism.mjs <page.html[?query]> [t1,t2,...]'); process.exit(2); }
const [pageName, query = ''] = arg.replaceAll('\\', '/').split('?');
const root = import.meta.dirname, origin = 'http://localhost:8799';
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2',
  '.ttf': 'font/ttf', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4' };
// A frame counts as changed when more than 0.05% of its pixels differ by more than 8 in some channel, so GPU
// rounding noise does not fail a scene. Both values are printed, so a near miss is visible.
const CHANNEL = 8, SHARE = 0.0005;

const browser = await launchBrowser();
let failed = false;
async function open() {
  const p = await browser.newPage({ viewport: { width: 960, height: 540 } });
  p.on('pageerror', e => { failed = true; console.error('page error:', e.message); });
  await p.route(origin + '/**', async r => {
    const f = join(root, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!f.startsWith(root + sep)) return r.fulfill({ status: 403 });
    try { await r.fulfill({ body: await readFile(f), contentType: types[extname(f)] ?? 'application/octet-stream' }); }
    catch { await r.fulfill({ status: 404 }); }
  });
  await p.goto(`${origin}/${pageName}?render${query ? `&${query}` : ''}`);
  await p.waitForFunction(() => typeof window.seek === 'function' && typeof window.DURATION === 'number', null, { timeout: 60000 });
  // grab(t, key) draws frame t and keeps its pixels under key; diff(a, b) compares two kept frames
  await p.evaluate(() => {
    const kept = new Map();
    window.__grab = async (t, key) => {
      await window.seek(t);
      const src = document.querySelector('canvas'), c = new OffscreenCanvas(src.width, src.height), g = c.getContext('2d');
      g.drawImage(src, 0, 0);
      kept.set(key, g.getImageData(0, 0, c.width, c.height).data);
    };
    // frames cross between pages as base64: a JSON array of 2 million numbers took minutes per check
    window.__take = key => { const b = kept.get(key); let s = ''; for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000)); return btoa(s); };
    window.__put = (key, b64) => { const s = atob(b64), b = new Uint8ClampedArray(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i); kept.set(key, b); };
    window.__diff = (a, b, ch) => {
      const x = kept.get(a), y = kept.get(b);
      if (!x || !y || x.length !== y.length) return { size: true };
      let n = 0, max = 0;
      for (let i = 0; i < x.length; i += 4) {
        const d = Math.max(Math.abs(x[i] - y[i]), Math.abs(x[i + 1] - y[i + 1]), Math.abs(x[i + 2] - y[i + 2]), Math.abs(x[i + 3] - y[i + 3]));
        if (d > max) max = d;
        if (d > ch) n++;
      }
      return { share: n / (x.length / 4), max };
    };
  });
  return p;
}

try {
  const a = await open();
  const { duration, beats } = await a.evaluate(() => ({ duration: window.DURATION, beats: (window.BEATS ?? []).map(b => b.t) }));
  const times = timesArg ? timesArg.split(',').map(Number)
    : [...new Set([...beats, ...[0.1, 0.5, 0.9].map(f => f * duration)].map(x => +x.toFixed(3)))].sort((x, y) => x - y);
  const src = await readFile(join(root, pageName), 'utf8');
  if (/Math\.random\s*\(/.test(src)) console.log('note: the page calls Math.random(); use a seeded PRNG so frames repeat');
  // pass 1: in order, as render.mjs draws the video
  for (const t of times) await a.evaluate(t => window.__grab(t, 'in-order:' + t), t);
  // pass 2: reverse order, each preceded by a jump to the far end, as a storyboard or a re-render might
  const far = times.at(-1) === times[0] ? duration : times.at(-1);
  for (const t of [...times].reverse()) {
    await a.evaluate(f => window.seek(f), t === far ? times[0] : far);
    await a.evaluate(t => window.__grab(t, 'jumped:' + t), t);
  }
  // pass 3: each time as the first seek of its own fresh page load, so no earlier seek can have set state
  for (const t of times) {
    const b = await open();
    await b.evaluate(t => window.__grab(t, 'fresh:' + t), t);
    const px = await b.evaluate(t => window.__take('fresh:' + t), t);
    await b.close();
    await a.evaluate(([t, px]) => window.__put('fresh:' + t, px), [t, px]);
  }
  const rows = [];
  for (const t of times) {
    for (const other of ['jumped', 'fresh']) {
      const d = await a.evaluate(([t, o, ch]) => window.__diff('in-order:' + t, o + ':' + t, ch), [t, other, CHANNEL]);
      const bad = d.size || d.share > SHARE;
      rows.push({ t, against: other, changed: d.size ? 'size' : `${(d.share * 100).toFixed(3)}%`, max: d.max ?? '-', bad });
    }
  }
  console.table(rows);
  const bad = rows.filter(r => r.bad);
  if (bad.length) {
    failed = true;
    console.error(`not deterministic at t = ${[...new Set(bad.map(r => r.t))].join(', ')}: the frame depends on what was drawn ` +
      'before or on the page load. Look for state carried between seek calls (+=, tweens, physics steps) or Math.random.');
  } else console.log(`deterministic: ${times.length} times, in order, after a jump and each in a fresh page`);
} finally {
  await browser.close();
}
process.exit(failed ? 1 : 0);
