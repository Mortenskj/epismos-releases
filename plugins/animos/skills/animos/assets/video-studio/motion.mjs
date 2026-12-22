// Checks the motion of an MP4 frame by frame, from the file itself, so a rendered or edited film is judged in
// motion and not only from stills. It finds pictures held 3 or more frames inside a move (a clip at the wrong
// speed), a still that moves only in jumps (a slow zoom done in whole pixels), uneven repeats, a single duplicated
// frame, a one-frame flash, one frame of another picture, and flicker. Still shots, cuts, fades, animation on twos
// and the regular one-in-five repeat of a 24 fps picture shown at 30 fps pass. Hard cuts are found and listed, and
// a finding next to a cut is named so (a shot shorter than its slot, padded with its last frame, is fixed in the edit).
//   node motion.mjs <video.mp4> [--strips <dir>] [--json <file>] [--accept <accepted.json>]
// --accept takes findings someone has looked at and accepted: [{ "kind": "hold", "t": 7.867, "reason": "..." }].
// A finding of that kind within 0.1 s of t is marked accepted and no longer fails; an entry that matches nothing is
// reported, so the list does not outlive the film it was written for. Every entry needs a reason.
// Exit 0: nothing found, or every finding accepted. Exit 1: open findings, listed with their times; --strips writes
// the frames around each one. Exit 2: the file or the accepted list could not be read. The last stdout line is JSON.
// Idea from the brief of Abyssal Garden (MIT, Noniv/abyssal-garden): check a recording for faults in motion.
import { launchBrowser } from './browser.mjs';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { join, basename, extname, resolve } from 'node:path';

const args = process.argv.slice(2);
const opt = name => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
const video = args.find((a, i) => !a.startsWith('--') && !args[i - 1]?.startsWith('--'));
if (!video) { console.error('usage: node motion.mjs <video.mp4> [--strips <dir>] [--json <file>] [--accept <accepted.json>]'); process.exit(2); }
const stripsDir = opt('--strips'), jsonFile = opt('--json'), acceptFile = opt('--accept');
const KINDS = ['hold', 'stepped', 'stutter', 'hitch', 'flash', 'flicker', 'pop'];
let accepts = [];
if (acceptFile) {
  try { accepts = JSON.parse(await readFile(acceptFile, 'utf8')); } catch (e) { console.error(`could not read ${acceptFile}: ${e.message}`); process.exit(2); }
  const bad = Array.isArray(accepts) ? accepts.find(a => !KINDS.includes(a?.kind) || !Number.isFinite(a?.t) || !String(a?.reason ?? '').trim()) : accepts;
  if (bad !== undefined) { console.error(`${acceptFile}: each accepted finding needs a kind (${KINDS.join(', ')}), a time t and a reason; not ${JSON.stringify(bad)}`); process.exit(2); }
}

// Analysis size and thresholds. A frame is a repeat of the one before when under 0.15% of its pixels change by
// more than 4 levels of luma (0-255) and the mean change is under 0.25. The frames around a repeat must change at
// least 0.3% of the pixels to count as motion. 640x360 is needed to see a 1 px zoom step of a 1080p still: at
// 320x180 the end-card judder of a real film fell under the threshold.
const AW = 640, AH = 360, LEVEL = 4, REPEAT_SHARE = 0.0015, REPEAT_MEAN = 0.25, MOVE_SHARE = 0.003;
const LONGEST_HOLD = 6;      // a longer run of repeats is a still section, not a hold
const STEP_GAP = [2, 12];    // repeats between the jumps of stepped motion
const WINDOW = 30;           // frames around a short repeat that are looked at for uneven repeats and isolation
const STUTTER = 0.3;         // more than 30% short repeats in a window is uneven (24 fps at 30 fps repeats 20%)
const FLASH = 4, POP_RATIO = 1.6, POP_MEAN = 3, FLICKER = 1.5, POP_HIST = 0.15, POP_HIST_RATIO = 1.8;
// a hard cut: one frame that changes 3 times more than any other frame within 4 on either side, in pixels (mean over
// 10) or in colours (over 25%). The frame after it changes little, which tells a cut from one frame of another picture,
// and the window (not only the two neighbours) keeps a jump between held frames from looking like a cut.
const CUT_MEAN = 10, CUT_HIST = 0.25, CUT_RATIO = 3, CUT_WINDOW = 4, CUT_NEAR = 6;   // a finding within 6 frames of a cut is at it

const browser = await launchBrowser();
let result;
try {
  const p = await browser.newPage({ viewport: { width: 1600, height: 400 } });
  const root = import.meta.dirname;
  await p.route('http://localhost:8799/**', async r => {
    const path = decodeURIComponent(new URL(r.request().url()).pathname);
    if (path === '/') return r.fulfill({ body: '<!doctype html><title>motion</title>', contentType: 'text/html' });
    try { await r.fulfill({ body: await readFile(join(root, path)), contentType: path.endsWith('.mjs') ? 'text/javascript' : 'application/octet-stream' }); }
    catch { await r.fulfill({ status: 404 }); }
  });
  await p.goto('http://localhost:8799/');
  // the video goes in as a local file: a large body through route.fulfill closed the page (see frames.mjs)
  await p.setContent('<input type="file" id="f">');
  await p.setInputFiles('#f', resolve(video));
  const m = await p.evaluate(async ([AW, AH, LEVEL]) => {
    const { Input, ALL_FORMATS, BlobSource, CanvasSink } = await import('/node_modules/mediabunny/dist/bundles/mediabunny.min.mjs');
    const input = new Input({ source: new BlobSource(document.getElementById('f').files[0]), formats: ALL_FORMATS });
    const v = await input.getPrimaryVideoTrack();
    if (!v) return { error: 'no video track' };
    const sink = new CanvasSink(v, { width: AW, height: AH, fit: 'fill', poolSize: 1 });
    const n = AW * AH, luma = d => { const y = new Float32Array(n); for (let i = 0, j = 0; i < n; i++, j += 4) y[i] = 0.2126 * d[j] + 0.7152 * d[j + 1] + 0.0722 * d[j + 2]; return y; };
    const cmp = (a, b) => { let s = 0, c = 0; for (let i = 0; i < n; i++) { const d = Math.abs(a[i] - b[i]); s += d; if (d > LEVEL) c++; } return [s / n, c / n]; };
    // colour histogram, 4 x 4 x 4 bins: motion inside a shot keeps it, another picture changes it
    const hist = d => { const h = new Float32Array(64); for (let j = 0; j < d.length; j += 4) h[(d[j] >> 6) * 16 + (d[j + 1] >> 6) * 4 + (d[j + 2] >> 6)]++; for (let k = 0; k < 64; k++) h[k] /= n; return h; };
    const tv = (a, b) => { let s = 0; for (let k = 0; k < 64; k++) s += Math.abs(a[k] - b[k]); return s / 2; };
    const ts = [], mean = [], share = [], meanY = [], gap2 = [], hd = [], hd2 = [];
    let prev = null, prev2 = null, ph = null, ph2 = null;
    for await (const f of sink.canvases()) {
      const d = f.canvas.getContext('2d').getImageData(0, 0, AW, AH).data, y = luma(d), h = hist(d);
      let sy = 0; for (let i = 0; i < n; i++) sy += y[i];
      ts.push(f.timestamp); meanY.push(sy / n);
      if (prev) { const [a, c] = cmp(y, prev); mean.push(a); share.push(c); } else { mean.push(0); share.push(1); }
      gap2.push(prev2 ? cmp(y, prev2)[0] : 0);
      hd.push(ph ? tv(h, ph) : 0); hd2.push(ph2 ? tv(h, ph2) : 0);
      prev2 = prev; prev = y; ph2 = ph; ph = h;
    }
    return { codec: v.codec, size: `${v.displayWidth}x${v.displayHeight}`, ts, mean, share, meanY, gap2, hd, hd2 };
  }, [AW, AH, LEVEL]);
  if (m.error) throw new Error(m.error);
  const N = m.ts.length, fps = N > 1 ? (N - 1) / (m.ts[N - 1] - m.ts[0]) : 0, at = i => +m.ts[i].toFixed(3);

  // 1. repeats, grouped into runs; short runs inside motion are holds or uneven repeats, long runs are stills
  const rep = m.share.map((s, i) => i > 0 && s < REPEAT_SHARE && m.mean[i] < REPEAT_MEAN);
  const runs = [];
  for (let i = 1; i < N; i++) if (rep[i]) { let j = i; while (j + 1 < N && rep[j + 1]) j++; runs.push({ a: i, b: j, len: j - i + 1 }); i = j; }
  const moving = i => i > 0 && i < N && !rep[i] && m.share[i] >= MOVE_SHARE;
  const short = runs.filter(r => r.len <= LONGEST_HOLD && moving(r.a - 1) && moving(r.b + 1));
  const findings = [];
  const holds = short.filter(r => r.len >= 2);
  const inShort = new Uint8Array(N); for (const r of short) for (let i = r.a; i <= r.b; i++) inShort[i] = 1;
  const nearby = (i, w = WINDOW / 2) => { let c = 0; for (let k = Math.max(1, i - w); k <= Math.min(N - 1, i + w); k++) c += inShort[k]; return c; };
  // merge holds closer than a window into one finding
  for (let k = 0; k < holds.length;) {
    let e = k; while (e + 1 < holds.length && holds[e + 1].a - holds[e].b <= WINDOW / 2) e++;
    const grp = holds.slice(k, e + 1), a = grp[0].a - 1, b = grp.at(-1).b;
    findings.push({ kind: 'hold', t0: at(a), t1: at(b), frames: [a, b], detail: `${grp.length} pictures held 3 or more frames, the longest ${Math.max(...grp.map(r => r.len)) + 1} frames` });
    k = e + 1;
  }
  const inHold = i => findings.some(f => f.kind === 'hold' && i >= f.frames[0] - WINDOW / 2 && i <= f.frames[1] + WINDOW / 2);
  // uneven repeats: too many short repeats around a frame, where no hold already explains them
  for (let i = 1; i < N; i++) {
    if (!inShort[i] || inHold(i) || nearby(i) / (WINDOW + 1) <= STUTTER) continue;
    let j = i; while (j + 1 < N && (inShort[j + 1] || !rep[j + 1]) && nearby(j + 1) / (WINDOW + 1) > STUTTER) j++;
    findings.push({ kind: 'stutter', t0: at(i), t1: at(j), frames: [i, j], detail: `${Math.round(100 * nearby(i) / (WINDOW + 1))}% of the frames around ${at(i)} s repeat the one before` });
    i = j + WINDOW / 2;
  }
  // stepped motion: a picture that only changes in jumps, at least 4 in a row, each 2-12 frames after the last (a slow
  // zoom or pan of a still done in whole pixels). Each jump can be tiny, so this does not ask for the 0.3% of motion.
  // Deliberate limited animation on twos has 1 repeat between changes and passes; on threes or slower it is reported.
  const changes = []; for (let i = 1; i < N; i++) if (!rep[i]) changes.push(i);
  for (let k = 0; k < changes.length;) {
    let e = k; while (e + 1 < changes.length && changes[e + 1] - changes[e] - 1 >= STEP_GAP[0] && changes[e + 1] - changes[e] - 1 <= STEP_GAP[1]) e++;
    const a = changes[k], b = changes[e];
    if (e - k >= 3 && !findings.some(f => f.kind === 'hold' && f.frames[0] <= b && f.frames[1] >= a)) {
      const gaps = changes.slice(k + 1, e + 1).map((c, j) => c - changes[k + j]);
      findings.push({ kind: 'stepped', t0: at(a), t1: at(b), frames: [a, b], detail: `the picture moves only in ${e - k + 1} jumps, every ${Math.min(...gaps)}-${Math.max(...gaps)} frames` });
    }
    k = e + 1;
  }
  // a single repeat with no other short repeat nearby: one duplicated frame in otherwise smooth motion
  for (const r of short) if (r.len === 1 && nearby(r.a) === 1) findings.push({ kind: 'hitch', t0: at(r.a), t1: at(r.a), frames: [r.a, r.a], detail: `frame ${r.a} repeats frame ${r.a - 1}` });

  // 2. brightness: alternating jumps are flicker; one frame off its neighbours is a flash
  const dY = m.meanY.map((y, i) => (i ? y - m.meanY[i - 1] : 0));
  const flick = new Uint8Array(N);
  for (let i = 1; i < N; i++) {
    let j = i; while (j + 1 < N && Math.abs(dY[j]) > FLICKER && Math.abs(dY[j + 1]) > FLICKER && Math.sign(dY[j]) !== Math.sign(dY[j + 1])) j++;
    if (j - i + 1 >= 4) { for (let k = i - 1; k <= j; k++) flick[k] = 1; findings.push({ kind: 'flicker', t0: at(i - 1), t1: at(j), frames: [i - 1, j], detail: `brightness alternates over ${j - i + 2} frames, up to ${Math.max(...dY.slice(i, j + 1).map(Math.abs)).toFixed(1)} levels` }); i = j; }
  }
  const flash = new Uint8Array(N);
  for (let i = 1; i + 1 < N; i++) {
    if (flick[i]) continue;
    const off = m.meanY[i] - (m.meanY[i - 1] + m.meanY[i + 1]) / 2;
    if (Math.abs(off) > FLASH && Math.abs(m.meanY[i + 1] - m.meanY[i - 1]) < FLASH / 2) {
      flash[i] = 1; findings.push({ kind: 'flash', t0: at(i), t1: at(i), frames: [i, i], detail: `frame ${i} is ${off > 0 ? 'brighter' : 'darker'} than both neighbours by ${Math.abs(off).toFixed(1)} levels` });
    }
  }
  // 3. one frame of another picture: far from both neighbours while the neighbours agree with each other, in pixels
  // (slow motion) or in colours (fast motion, where every step already changes most pixels)
  for (let i = 1; i + 1 < N; i++) {
    if (flick[i] || flash[i]) continue;
    const near = Math.min(m.mean[i], m.mean[i + 1]), across = m.gap2[i + 1];
    const hNear = Math.min(m.hd[i], m.hd[i + 1]), hAcross = m.hd2[i + 1];
    const px = near > POP_MEAN && near > POP_RATIO * Math.max(across, 0.5), col = hNear > POP_HIST && hNear > POP_HIST_RATIO * Math.max(hAcross, 0.02);
    if (px || col) findings.push({ kind: 'pop', t0: at(i), t1: at(i), frames: [i, i], detail: px
      ? `frame ${i} differs from both neighbours (${near.toFixed(1)}) more than they differ from each other (${across.toFixed(1)})`
      : `frame ${i}'s colours differ from both neighbours (${(100 * hNear).toFixed(0)}%) more than theirs from each other (${(100 * hAcross).toFixed(0)}%)` });
  }
  findings.sort((a, b) => a.frames[0] - b.frames[0]);

  // 4. hard cuts, and the findings next to one; then the findings someone has accepted
  const cuts = [], around = (v, i) => { let x = 0; for (let k = Math.max(1, i - CUT_WINDOW); k <= Math.min(N - 1, i + CUT_WINDOW); k++) if (k !== i) x = Math.max(x, v[k]); return x; };
  for (let i = 1; i + 1 < N; i++) {
    const px = m.mean[i] > CUT_MEAN && m.mean[i] > CUT_RATIO * around(m.mean, i);
    const col = m.hd[i] > CUT_HIST && m.hd[i] > CUT_RATIO * Math.max(around(m.hd, i), 0.02);
    if (px || col) cuts.push(i);
  }
  for (const f of findings) {
    const c = cuts.find(c => c >= f.frames[0] - CUT_NEAR && c <= f.frames[1] + CUT_NEAR);
    f.atCut = c === undefined ? null : at(c);
    const a = accepts.find(a => a.kind === f.kind && a.t >= f.t0 - 0.1 && a.t <= f.t1 + 0.1);
    f.accepted = a ? String(a.reason) : null;
    if (a) a.used = true;
  }
  const open = findings.filter(f => !f.accepted);
  const unusedAccepts = accepts.filter(a => !a.used).map(({ kind, t, reason }) => ({ kind, t, reason }));

  // 5. strips: the frames around each open finding, in colour, for a person or a reviewer to look at
  const strips = [];
  if (stripsDir && open.length) {
    await mkdir(stripsDir, { recursive: true });
    const stem = basename(video, extname(video));
    for (const [n, f] of open.slice(0, 12).entries()) {
      const idx = []; for (let i = Math.max(0, f.frames[0] - 2); i <= Math.min(N - 1, f.frames[1] + 2) && idx.length < 10; i++) idx.push(i);
      const imgs = await p.evaluate(async times => {
        const { Input, ALL_FORMATS, BlobSource, CanvasSink } = await import('/node_modules/mediabunny/dist/bundles/mediabunny.min.mjs');
        const input = new Input({ source: new BlobSource(document.getElementById('f').files[0]), formats: ALL_FORMATS });
        const sink = new CanvasSink(await input.getPrimaryVideoTrack(), { width: 320, height: 180, fit: 'fill' });
        const out = [];
        for (const t of times) { const c = (await sink.getCanvas(t)).canvas; out.push(c.toDataURL ? c.toDataURL() : await new Promise(res => c.convertToBlob().then(b => { const r = new FileReader(); r.onload = () => res(r.result); r.readAsDataURL(b); }))); }
        return out;
      }, idx.map(i => m.ts[i]));
      const sp = await browser.newPage({ viewport: { width: 1600, height: 300 } });
      await sp.setContent(`<body style="margin:0;background:#111;color:#ddd;font:13px sans-serif;padding:8px"><p>${f.kind} ${f.t0}–${f.t1} s: ${f.detail}</p><div style="display:flex;flex-wrap:wrap;gap:6px">` +
        imgs.map((src, k) => `<div><img src="${src}" width="320"><br>frame ${idx[k]} · ${at(idx[k])} s${idx[k] >= f.frames[0] && idx[k] <= f.frames[1] ? ' ◆' : ''}</div>`).join('') + '</div>');
      const file = join(stripsDir, `${stem}-${String(n + 1).padStart(2, '0')}-${f.kind}.png`);
      await sp.screenshot({ path: file, fullPage: true }); await sp.close();
      strips.push(file);
    }
  }
  const counts = Object.fromEntries(KINDS.map(k => [k, findings.filter(f => f.kind === k).length]));
  result = { video, codec: m.codec, size: m.size, frames: N, fps: +fps.toFixed(3), duration: N ? +(m.ts[N - 1] - m.ts[0] + 1 / (fps || 1)).toFixed(3) : 0,
    repeats: rep.filter(Boolean).length, shortRepeats: inShort.reduce((s, x) => s + x, 0), cuts: cuts.map(at), counts,
    open: open.length, accepted: findings.length - open.length, findings, unusedAccepts, strips, pass: open.length === 0 };
} catch (e) {
  console.error(`could not check ${video}: ${e.message}`);
  await browser.close();
  console.log(JSON.stringify({ video, error: e.message, pass: false }));
  process.exit(2);
}
await browser.close();
for (const f of result.findings) console.log(`${f.kind.padEnd(7)} ${f.t0}–${f.t1} s  ${f.detail}${f.atCut !== null ? `, next to the cut at ${f.atCut} s` : ''}${f.accepted ? `  (accepted: ${f.accepted})` : ''}`);
for (const a of result.unusedAccepts) console.log(`accepted ${a.kind} at ${a.t} s is no longer found; remove it from the list (${a.reason})`);
const atCut = result.findings.filter(f => !f.accepted && f.atCut !== null).length;
if (atCut) console.log(`${atCut} of ${result.open} open finding(s) sit next to a cut: the shot may be shorter than its slot and padded. Fix it where the film is cut together.`);
console.log(result.pass ? `motion ok: ${result.frames} frames, ${result.cuts.length} cuts, ${result.repeats} repeats, none inside a move beyond the normal rhythm${result.accepted ? `; ${result.accepted} accepted finding(s)` : ''}`
  : `${result.open} open motion finding(s) in ${result.frames} frames${result.accepted ? `, ${result.accepted} accepted` : ''}`);
if (jsonFile) await writeFile(jsonFile, JSON.stringify(result, null, 1));
console.log(JSON.stringify(result));
process.exit(result.pass ? 0 : 1);
