// Sound for the time-driven scenes: synthesized effects, sound files and voice lines, mixed offline.
// Used by the scenes (voiceTimeline) and by render.mjs (mix). Same list in, same audio out to
// within float rounding (measured: at most 1e-7 per sample between runs): the noise is seeded and
// nothing depends on the clock. A gain of 0 mutes an effect.
//
//   window.SOUNDS = [
//     { t: 3.2, sfx: 'whoosh', gain: 0.4 },        // synthesized: whoosh, pop, chime, thud, tick, riser
//     { t: 0,   src: 'music.mp3', gain: 0.25 },    // a file, relative to the scene page
//   ];

export const SAMPLE_RATE = 48000;
const decoded = new Map();

async function load(src) {
  const url = new URL(src, location.href).href;
  if (!decoded.has(url)) {
    decoded.set(url, (async () => {
      const res = await fetch(url);
      if (!res.ok) throw new Error(`sound file ${src}: HTTP ${res.status}`);
      return new OfflineAudioContext(1, 1, SAMPLE_RATE).decodeAudioData(await res.arrayBuffer());
    })());
  }
  return decoded.get(url);
}

// Voiceover with one file per line: each line starts when the previous one has ended plus a pause.
// `gap` is one pause for all, or a list where gap[i] is the pause after line i: put camera moves
// and effects in the pauses so they are not masked by speech.
// The scene derives its beat times from `starts`/`ends`, so a new recording re-times the whole video.
export async function voiceTimeline(srcs, { lead = 0.8, gap = 0.6, tail = 1.5, gain = 1 } = {}) {
  const buffers = await Promise.all(srcs.map(load));
  const starts = [], ends = [];
  let t = lead;
  buffers.forEach((b, i) => {
    starts.push(+t.toFixed(3)); t += b.duration; ends.push(+t.toFixed(3));
    t += Array.isArray(gap) ? (gap[i] ?? gap.at(-1)) : gap;
  });
  return { starts, ends, duration: +(ends.at(-1) + tail).toFixed(3), sounds: srcs.map((src, i) => ({ t: starts[i], src, gain })) };
}

function noise(ctx, seconds, seed) {
  const buf = ctx.createBuffer(1, Math.ceil(seconds * ctx.sampleRate), ctx.sampleRate);
  const d = buf.getChannelData(0);
  let s = seed | 0 || 1;
  for (let i = 0; i < d.length; i++) { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; d[i] = (s >>> 0) / 2147483648 - 1; }
  return buf;
}

// Every gain starts silent. A GainNode defaults to 1 until its first event, and when t is not a
// whole sample a source can start one sample before that event: a full-level click that ignores
// `gain` (measured: a tick at gain 0.05 peaked as loud as at gain 0.5).
const silentGain = ctx => new GainNode(ctx, { gain: 0 });

// Each effect schedules its own nodes into `out` at time t. Peak level is roughly 0.5 at gain 1.
const EFFECTS = {
  whoosh(ctx, out, t, g, seed) {               // filtered noise sweeping up and away, 0.7 s
    const src = ctx.createBufferSource(); src.buffer = noise(ctx, 0.8, seed);
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 1.2;
    bp.frequency.setValueAtTime(300, t); bp.frequency.exponentialRampToValueAtTime(2800, t + 0.45);
    bp.frequency.exponentialRampToValueAtTime(900, t + 0.7);
    const amp = silentGain(ctx); amp.gain.setValueAtTime(0.0001, t);
    amp.gain.exponentialRampToValueAtTime(0.9 * g, t + 0.32); amp.gain.exponentialRampToValueAtTime(0.0001, t + 0.7);
    src.connect(bp).connect(amp).connect(out); src.start(t); src.stop(t + 0.8);
  },
  pop(ctx, out, t, g) {                         // short pitched pop, 0.15 s
    const osc = ctx.createOscillator(); osc.type = 'sine';
    osc.frequency.setValueAtTime(620, t); osc.frequency.exponentialRampToValueAtTime(190, t + 0.09);
    const amp = silentGain(ctx); amp.gain.setValueAtTime(0.0001, t);
    amp.gain.exponentialRampToValueAtTime(0.5 * g, t + 0.006); amp.gain.exponentialRampToValueAtTime(0.0001, t + 0.15);
    osc.connect(amp).connect(out); osc.start(t); osc.stop(t + 0.16);
  },
  chime(ctx, out, t, g) {                       // soft bell, 1.4 s
    [[880, 0.3], [1320, 0.16], [2640, 0.06]].forEach(([f, level]) => {
      const osc = ctx.createOscillator(); osc.frequency.value = f;
      const amp = silentGain(ctx); amp.gain.setValueAtTime(0.0001, t);
      amp.gain.exponentialRampToValueAtTime(level * g, t + 0.012); amp.gain.exponentialRampToValueAtTime(0.0001, t + 1.4);
      osc.connect(amp).connect(out); osc.start(t); osc.stop(t + 1.45);
    });
  },
  thud(ctx, out, t, g, seed) {                  // low impact, 0.35 s
    const osc = ctx.createOscillator();
    osc.frequency.setValueAtTime(130, t); osc.frequency.exponentialRampToValueAtTime(42, t + 0.25);
    const amp = silentGain(ctx); amp.gain.setValueAtTime(0.0001, t);
    amp.gain.exponentialRampToValueAtTime(0.6 * g, t + 0.008); amp.gain.exponentialRampToValueAtTime(0.0001, t + 0.35);
    osc.connect(amp).connect(out); osc.start(t); osc.stop(t + 0.36);
    const n = ctx.createBufferSource(); n.buffer = noise(ctx, 0.1, seed);
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900;
    const na = silentGain(ctx); na.gain.setValueAtTime(0.25 * g, t); na.gain.exponentialRampToValueAtTime(0.0001, t + 0.09);
    n.connect(lp).connect(na).connect(out); n.start(t); n.stop(t + 0.1);
  },
  tick(ctx, out, t, g, seed) {                  // dry click, 0.03 s
    const n = ctx.createBufferSource(); n.buffer = noise(ctx, 0.04, seed);
    const hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 3000;
    const amp = silentGain(ctx); amp.gain.setValueAtTime(0.5 * g, t); amp.gain.exponentialRampToValueAtTime(0.0001, t + 0.03);
    n.connect(hp).connect(amp).connect(out); n.start(t); n.stop(t + 0.04);
  },
  riser(ctx, out, t, g, seed) {                 // builds for 1.2 s and ends at t + 1.2
    const osc = ctx.createOscillator(); osc.type = 'triangle';
    osc.frequency.setValueAtTime(180, t); osc.frequency.exponentialRampToValueAtTime(1100, t + 1.2);
    const n = ctx.createBufferSource(); n.buffer = noise(ctx, 1.3, seed);
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 0.8;
    bp.frequency.setValueAtTime(400, t); bp.frequency.exponentialRampToValueAtTime(5000, t + 1.2);
    const amp = silentGain(ctx); amp.gain.setValueAtTime(0.0001, t);
    amp.gain.exponentialRampToValueAtTime(0.35 * g, t + 1.15); amp.gain.exponentialRampToValueAtTime(0.0001, t + 1.25);
    osc.connect(amp); n.connect(bp).connect(amp); amp.connect(out);
    osc.start(t); osc.stop(t + 1.3); n.start(t); n.stop(t + 1.3);
  },
};
export const EFFECT_NAMES = Object.keys(EFFECTS);

// Renders the whole sound list to one stereo AudioBuffer of exactly `duration` seconds.
export async function mix(sounds, duration) {
  const ctx = new OfflineAudioContext(2, Math.ceil(duration * SAMPLE_RATE), SAMPLE_RATE);
  const limiter = ctx.createDynamicsCompressor();      // only catches peaks, so overlaps do not clip
  limiter.threshold.value = -3; limiter.knee.value = 0; limiter.ratio.value = 20;
  limiter.attack.value = 0.002; limiter.release.value = 0.1;
  limiter.connect(ctx.destination);
  const files = await Promise.all(sounds.map(s => (s.src ? load(s.src) : null)));
  sounds.forEach((s, i) => {
    const gain = s.gain ?? 1;
    if (s.src) {
      const src = ctx.createBufferSource(); src.buffer = files[i];
      const amp = silentGain(ctx); amp.gain.value = gain;
      src.connect(amp).connect(limiter); src.start(s.t);
    } else if (EFFECTS[s.sfx]) {
      // gain <= 0 means muted: skip it, because the envelopes ramp exponentially and Web Audio
      // rejects a 0 target (RangeError), which would abort the whole render.
      if (gain > 0) EFFECTS[s.sfx](ctx, limiter, s.t, gain, 0x9e3779b1 ^ (i * 7919 + 1));
    } else {
      throw new Error(`unknown sfx "${s.sfx}" (known: ${EFFECT_NAMES.join(', ')})`);
    }
  });
  return ctx.startRendering();
}
