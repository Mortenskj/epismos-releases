// Reading-time check: does every piece of on-screen text stay long enough, fully inside the safe area, to be read?
//   node readcheck.mjs <page.html[?query]> [--words-per-s 3.33] [--pad 1.5] [--safe 0.9] [--step 0.0333]
// Page contract (optional, next to seek): window.TEXTS(t) -> [{ id, text, x0, y0, x1, y1 }], every text the viewer
// should read at t and its box in CSS pixels. A text that changes under the same id counts as a new text. Mark a text
// the viewer need not read in full (a sign the camera passes) with pass: true.
// Rule from references/video.md: hold for at least pad + words / words-per-s seconds (1.5 s + 0.3 s per word),
// counted from the first frame the box is fully inside the central safe area (default 90%).
// Exit 0: all pass. 1: some fail. 2: not checked (no window.TEXTS, or it never returned text) - not a pass.
// Mechanism adapted from lemo-opuscar core/render/readcheck.mjs (MIT, lemomo-ai/lemo-opuscar).
import { launchBrowser } from './browser.mjs';
import { readFile } from 'node:fs/promises';
import { join, extname, sep } from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? Number(args[i + 1]) : d; };
const WPS = opt('--words-per-s', 1 / 0.3), PAD = opt('--pad', 1.5), SAFE = opt('--safe', 0.9), STEP = opt('--step', 1 / 30);
const [pageName, query = ''] = (args.find(a => !a.startsWith('--') && /\.html/.test(a)) ?? '').replaceAll('\\', '/').split('?');
if (!pageName) { console.error('usage: node readcheck.mjs <page.html[?query]> [--words-per-s n] [--pad s] [--safe 0.9]'); process.exit(2); }
const root = import.meta.dirname, origin = 'http://localhost:8799';
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2',
  '.ttf': 'font/ttf', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4' };
const browser = await launchBrowser();
let code = 0;
try {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => { code = 1; console.error('page error:', e.message); });
  await page.route(origin + '/**', async r => {
    const f = join(root, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!f.startsWith(root + sep)) return r.fulfill({ status: 403 });
    try { await r.fulfill({ body: await readFile(f), contentType: types[extname(f)] ?? 'application/octet-stream' }); }
    catch { await r.fulfill({ status: 404 }); }
  });
  await page.goto(`${origin}/${pageName}?render${query ? `&${query}` : ''}`);
  await page.waitForFunction(() => typeof window.seek === 'function' && typeof window.DURATION === 'number', null, { timeout: 60000 });
  const res = await page.evaluate(async ({ STEP, SAFE }) => {
    if (typeof window.TEXTS !== 'function') return { none: 'the page has no window.TEXTS(t)' };
    const W = innerWidth, H = innerHeight, mx = W * (1 - SAFE) / 2, my = H * (1 - SAFE) / 2, seen = {}, edge = {}, passed = {};
    for (let i = 0; i * STEP <= window.DURATION + 1e-9; i++) {
      const t = i * STEP;
      await window.seek(t);
      const now = new Set();
      for (const b of window.TEXTS(t) ?? []) {
        const key = b.id + '\u0000' + b.text;
        if (b.pass) { passed[key] ??= { id: b.id, text: b.text }; continue; }
        if (!(b.x0 >= mx && b.y0 >= my && b.x1 <= W - mx && b.y1 <= H - my)) { edge[key] ??= { id: b.id, text: b.text, t }; continue; }
        now.add(key);
        const s = seen[key] ??= { id: b.id, text: b.text, t0: t, held: 0, closed: false };
        if (!s.closed) s.held = Math.min(t + STEP, window.DURATION) - s.t0;
      }
      for (const k in seen) if (!now.has(k)) seen[k].closed = true;   // only the first continuous stretch counts
    }
    for (const k in edge) if (seen[k]) delete edge[k];
    return { seen: Object.values(seen), edge: Object.values(edge), passed: Object.values(passed) };
  }, { STEP, SAFE });
  if (res.none || (!res.seen.length && !res.edge.length && !res.passed.length)) {
    console.error(`readcheck: NOT CHECKED - ${res.none ?? 'window.TEXTS(t) never returned text'}. This is not a pass.`);
    code = 2;
  } else {
    const rows = res.seen.map(s => {
      const words = s.text.trim().split(/\s+/).filter(Boolean).length, need = PAD + words / WPS;
      return { id: s.id, text: s.text.slice(0, 40), from: +s.t0.toFixed(2), held: +s.held.toFixed(2), need: +need.toFixed(2), ok: s.held + 1e-6 >= need };
    });
    for (const e of res.edge) rows.push({ id: e.id, text: e.text.slice(0, 40), from: +e.t.toFixed(2), held: 0, need: '-', ok: false, note: 'never fully inside the safe area' });
    for (const p of res.passed) rows.push({ id: p.id, text: p.text.slice(0, 40), from: '-', held: '-', need: 'pass', ok: true });
    console.table(rows);
    if (rows.some(r => !r.ok)) { code = 1; console.error('readcheck: some text is too short on screen or outside the safe area'); }
    else console.log(`readcheck: ${rows.length} texts readable`);
  }
} finally {
  await browser.close();
}
process.exit(code);
