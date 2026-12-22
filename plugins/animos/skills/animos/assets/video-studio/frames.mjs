// Checks a rendered MP4 from the file itself. Usage: node frames.mjs <video.mp4> <sheet.png> [t1,t2,...]
// Prints the tracks (codec, size, duration, frames), decodes frames at the given times into one sheet,
// and lists sound onsets found in the decoded audio, so timing is checked in the file, not in the page.
import { launchBrowser } from './browser.mjs';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
const [video, sheet, times = '1.2,4.2,9.2'] = process.argv.slice(2);
const root = import.meta.dirname;
const browser = await launchBrowser();
const p = await browser.newPage({ viewport: { width: 1600, height: 400 } });
await p.route('http://localhost:8799/**', async r => {
  const path = decodeURIComponent(new URL(r.request().url()).pathname);
  if (path === '/') return r.fulfill({ body: '<!doctype html><title>check</title>', contentType: 'text/html' });   // a secure origin to decode on
  const f = join(root, path);
  try { await r.fulfill({ body: await readFile(f), contentType: f.endsWith('.mjs') ? 'text/javascript' : 'application/octet-stream' }); } catch { await r.fulfill({ status: 404 }); }
});
await p.goto('http://localhost:8799/');
// The video goes in as a local file, not through the route: an 81 MB body through route.fulfill closed the page
await p.setContent('<input type="file" id="f">');
await p.setInputFiles('#f', join(process.cwd(), video));
const info = await p.evaluate(async ([, ts]) => {
  const { Input, ALL_FORMATS, BlobSource, CanvasSink, AudioBufferSink } = await import('/node_modules/mediabunny/dist/bundles/mediabunny.min.mjs');
  const input = new Input({ source: new BlobSource(document.getElementById('f').files[0]), formats: ALL_FORMATS });
  const v = await input.getPrimaryVideoTrack(), a = await input.getPrimaryAudioTrack();
  const stats = await v.computePacketStats();
  const sink = new CanvasSink(v, { width: 480, height: 270, fit: 'fill' });
  const shots = [];
  for (const t of ts) { const f = await sink.getCanvas(t); shots.push({ t, at: +f.timestamp.toFixed(3), png: f.canvas.toDataURL ? f.canvas.toDataURL() : await new Promise(res => { const c = document.createElement('canvas'); c.width = 480; c.height = 270; c.getContext('2d').drawImage(f.canvas, 0, 0); res(c.toDataURL()); }) }); }
  let onsets = [], peak = 0;
  if (a) {
    // 10 ms RMS envelope of channel 0; an onset is a jump of 12 dB above the previous 50 ms
    const env = [];
    for await (const { buffer, timestamp } of new AudioBufferSink(a).buffers()) {
      const x = buffer.getChannelData(0), w = Math.round(buffer.sampleRate * 0.01);
      for (let i = 0; i + w <= x.length; i += w) { let s = 0; for (let k = i; k < i + w; k++) { s += x[k] * x[k]; peak = Math.max(peak, Math.abs(x[k])); } env.push({ t: timestamp + i / buffer.sampleRate, r: Math.sqrt(s / w) }); }
    }
    for (let i = 5; i < env.length; i++) {
      const before = Math.max(...env.slice(i - 5, i).map(e => e.r), 1e-5);
      if (env[i].r > before * 4 && env[i].r > 0.01 && (!onsets.length || env[i].t - onsets.at(-1) > 0.15)) onsets.push(+env[i].t.toFixed(2));
    }
  }
  return { video: `${v.codec} ${v.displayWidth}x${v.displayHeight}`, frames: stats.packetCount, duration: +(await v.computeDuration()).toFixed(3),
    audio: a ? `${a.codec} ${a.numberOfChannels} ch ${a.sampleRate} Hz` : 'none', peakDb: +(20 * Math.log10(peak || 1e-9)).toFixed(1), onsets, shots };
}, [`/${video.replaceAll('\\', '/')}`, times.split(',').map(Number)]);
console.log(JSON.stringify({ ...info, shots: info.shots.map(s => ({ t: s.t, decodedAt: s.at })) }));
await p.setContent('<body style="margin:0;background:#111;display:flex;gap:8px;padding:8px;font:14px sans-serif;color:#ddd">' + info.shots.map(s => `<div><img src="${s.png}" width="480"><p>${s.t} s (frame at ${s.at} s)</p></div>`).join(''));
await p.screenshot({ path: sheet, fullPage: true });
await browser.close();
