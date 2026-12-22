// One frame at 1920×1080, timed. Usage: node shot.mjs <page.html[?query]> <t> <out.png>
// Prints how long seek(t) took and every console warning/error, so a slow or broken mode shows up.
import { launchBrowser } from './browser.mjs';
import { readFile } from 'node:fs/promises';
import { join, extname } from 'node:path';
const [name, t = '4.2', out = 'shot.png'] = process.argv.slice(2);
const root = import.meta.dirname;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.png': 'image/png' };
const browser = await launchBrowser();
const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
let failed = false;
p.on('pageerror', e => { failed = true; console.error('page error:', e.message); });
p.on('console', m => { if (m.type() === 'warning' || m.type() === 'error') console.log(`[${m.type()}]`, m.text().slice(0, 300)); });
await p.route('http://localhost:8799/**', async r => {
  const f = join(root, decodeURIComponent(new URL(r.request().url()).pathname));
  try { await r.fulfill({ body: await readFile(f), contentType: types[extname(f)] ?? 'application/octet-stream' }); } catch { await r.fulfill({ status: 404 }); }
});
await p.goto(`http://localhost:8799/${name}${name.includes('?') ? '&' : '?'}render`);
await p.waitForFunction(() => typeof window.seek === 'function', null, { timeout: 60000 });
// Several times (t1,t2,...) show the steady cost after the first frame's shader compile; the last is saved
// WebGL only queues GPU work: a 1-pixel readback makes the timing include the GPU, not just the JS
const ts = t.split(',').map(Number);
for (const ti of ts) {
  const ms = await p.evaluate(async t => {
    const s = performance.now();
    await window.seek(t);
    const gl = document.querySelector('canvas').getContext('webgl2');
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
    return performance.now() - s;
  }, ti);
  const file = ts.length > 1 ? out.replace(/\.png$/, `-${ti}.png`) : out;
  await p.screenshot({ path: file });
  console.log(`seek(${ti}) took ${(ms / 1000).toFixed(1)} s -> ${file}`);
}
await browser.close();
process.exit(failed ? 1 : 0);
