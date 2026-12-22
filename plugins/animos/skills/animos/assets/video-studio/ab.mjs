// Same-shot A/B sheet at 1920×1080. Usage: node ab.mjs <pageA.html[?query]> <pageB.html[?query]> <out.png> [t1,t2,...] [--crop x,y,w,h]
// Each time gives one full frame per page; the last time also gives a full-resolution crop (default: the
// 760×428 centre of the frame), where grain, noise and fine surface detail can be compared.
import { launchBrowser } from './browser.mjs';
import { readFile } from 'node:fs/promises';
import { join, extname } from 'node:path';
const argv = process.argv.slice(2), ci = argv.indexOf('--crop');
const [cx, cy, cw, ch] = ci >= 0 ? argv.splice(ci, 2)[1].split(',').map(Number) : [580, 326, 760, 428];
const [a, b, out, times = '1.2,4.2,9.2'] = argv;
const root = import.meta.dirname;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.png': 'image/png' };
const browser = await launchBrowser();
const cols = [];
for (const name of [a, b]) {
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.error(name, 'page error:', e.message));
  await p.route('http://localhost:8799/**', async r => {
    const f = join(root, decodeURIComponent(new URL(r.request().url()).pathname));
    try { await r.fulfill({ body: await readFile(f), contentType: types[extname(f)] ?? 'application/octet-stream' }); } catch { await r.fulfill({ status: 404 }); }
  });
  await p.goto(`http://localhost:8799/${name}${name.includes('?') ? '&' : '?'}render`);
  await p.waitForFunction(() => typeof window.seek === 'function', null, { timeout: 30000 });
  const shots = [];
  const ts = times.split(',').map(Number);
  for (const t of ts) {
    await p.evaluate(t => window.seek(t), t);
    shots.push({ label: `${t} s`, b64: (await p.screenshot()).toString('base64') });
  }
  shots.push({ label: `${ts.at(-1)} s · udsnit i fuld opløsning`, b64: (await p.screenshot({ clip: { x: cx, y: cy, width: cw, height: ch } })).toString('base64') });
  cols.push({ name, shots });
  await p.close();
}
const sheet = await browser.newPage({ viewport: { width: 1568, height: 300 } });
let html = '<style>body{margin:0;padding:16px;background:#0d0e11;color:#ddd;font:17px "Segoe UI",sans-serif;display:grid;grid-template-columns:repeat(2,760px);gap:16px}img{display:block;width:760px}p{margin:6px 0 0}</style>';
for (let i = 0; i < cols[0].shots.length; i++) for (const c of cols) html += `<div><img src="data:image/png;base64,${c.shots[i].b64}"><p><b>${c.name.split('/').pop()}</b> · ${c.shots[i].label}</p></div>`;
await sheet.setContent(html);
await sheet.screenshot({ path: out, fullPage: true });
await browser.close();
console.log('wrote', out);
