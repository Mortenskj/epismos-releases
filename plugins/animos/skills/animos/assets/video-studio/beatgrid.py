"""Beat grid from a music file for aniMOS videos: python beatgrid.py music.mp3 beats.json [--bpm-hint 128]
Writes {"bpm", "t0", "period", "beats": [...], "residual_ms", "multiple_note"} so a scene can put cuts on beats.
Method (adapted from video-shotcraft references/music-beat-sync.md, Apache-2.0): librosa beat_track, each beat moved
to the start of its onset (backtrack), then a least-squares fit t_n = t0 + n * period over the whole sequence.
librosa's tempo can come out at half or double the true tempo: pass --bpm-hint, or check that kicks land on the beats.
Needs: pip install librosa soundfile (Python 3.13+ for librosa 1.1)."""
import json, sys
import numpy as np, librosa

MIN_BEATS = 4


def beat_grid(y, sr, bpm_hint=None, hop=256):
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    _, beats = librosa.beat.beat_track(onset_envelope=env, sr=sr, hop_length=hop, tightness=400, units="time")
    onsets = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="time", backtrack=True)
    if len(onsets):
        near = onsets[np.argmin(np.abs(onsets[None, :] - beats[:, None]), axis=1)]
        beats = np.where(np.abs(near - beats) < 0.06, near, beats)
    # A line through 2 or 3 points says little and its residual is near zero by construction; 1 point gives T = 0.
    if len(beats) < MIN_BEATS:
        raise ValueError(f"too few beats for a grid: found {len(beats)}, need at least {MIN_BEATS}")
    i = np.arange(len(beats)); A = np.vstack([i, np.ones_like(i)]).T
    (T, t0), *_ = np.linalg.lstsq(A, beats, rcond=None)
    if not (np.isfinite(T) and T > 0):
        raise ValueError(f"fitted beat period is not positive ({T})")
    resid = float(np.max(np.abs(beats - (t0 + i * T))))
    note = None
    if bpm_hint:
        k = (60.0 / T) / bpm_hint
        if abs(k - 2) < 0.15: T *= 2; note = "halved to match --bpm-hint"
        elif abs(k - 0.5) < 0.08: T /= 2; note = "doubled to match --bpm-hint"
    while t0 - T >= 0: t0 -= T
    n = int((len(y) / sr - t0) / T) + 1
    return {"bpm": 60.0 / T, "t0": float(t0), "period": float(T), "beats": [round(t0 + k * T, 4) for k in range(n)],
            "residual_ms": round(1000 * resid, 2), "multiple_note": note}

if __name__ == "__main__":
    a = sys.argv[1:]
    hint = float(a[a.index("--bpm-hint") + 1]) if "--bpm-hint" in a else None
    y, sr = librosa.load(a[0], sr=None, mono=True)
    try:
        g = beat_grid(y, sr, hint)
    except ValueError as e:
        sys.exit(f"beatgrid: {e}")   # exit code 1, no beats.json written
    json.dump(g, open(a[1], "w"), indent=1)
    print(f"{g['bpm']:.2f} BPM, first beat {g['t0']:.3f} s, {len(g['beats'])} beats, fit residual {g['residual_ms']} ms"
          + (f", {g['multiple_note']}" if g["multiple_note"] else ""))
