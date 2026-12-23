---
name: vidmos-scene-compositor
description: "Pilot real-person 2D scene compositing with user-guided masks and measured object-colour tracking, foreground/background layering, sound A/B and verifiable rendered MP4. Use with genuine source footage and a Python/FFmpeg runtime; do not call it automatic rotoscoping, DaVinci Fusion, depth estimation or high-end VFX."
---

# vidMOS Scene Compositor · supervised 2D pilot

A new **optional** video execution lane under vidMOS. Owner: Morten Oxholm Skjærbæk. Keep the original Director, Reels, Shotcraft, Take Review, and Production Log. This does not replace those skills.

## When to route here

Use when the requested footage-driven effect needs a foreground/background separation, graphic lettering behind a real subject or a simple vector mark registered to a visible object **and** the available system can run Python, OpenCV, Pillow, FFmpeg, ffprobe with user-authorized source media. The installed skill is **not** a renderer on the user's mobile device.

A professional roto for fast action, hair, transparent edges, reflections, camera moves, heavy occlusion or multi-object VFX still needs an observed capable professional compositor. Do not substitute this pilot when those capabilities are required. A good technical MP4 is not creative approval.

## Production contract

1. **Intent first:** retrieve brief, accepted subject identity, intended audience response, story mechanism, artwork, rights and factual scope. Keep facts about the person apart from what the clip shows. Do not present a stated personal record as the filmed attempt.
2. **Select the right source:** freeze original file/interval and only use its real pixels for face, body and equipment. A generated insert requires separate consent and tool.
3. **Declare the guide:** construct a project JSON with an upright crop and reviewed polygon/foreground seeds for only the needed masking region. This is a hand-guided GrabCut, **not a model that discovers subjects autonomously**.
4. **Render the moving shot:** track a *coloured physical marker* only when the clip has one, and only inside a configured ROI; place text behind the foreground matte, mix real recorded sound with an original optional score and produce A/B with **identical video bytes** when testing the score.
5. **Review before wider use:** visually review full motion/edges and report matte contamination, tracking drift, mask failures, text legibility, chronology and sound assessment. Script statistics are technical signals, not visual or auditory taste judgments.
6. **Deliver:** original/clean comparison, composited video, project JSON, source manifest/hash and a technical receipt. No publishing without scope and rights. Use private Drive only when permitted and confirm readback.

Read [scene contract](references/scene-contract.md) and [quality gate](references/qa-and-acceptance.md) for usage, the exact limitations and an external acceptance oracle.

## Command

```sh
python skills/vidmos-scene-compositor/scripts/scene_compositor.py \
  --project path/to/scene.json \
  --output path/to/scene_with_sound.mp4 \
  --debug path/to/preview_frames
```

The example JSON has placeholders; replace them with actually supplied local source paths and *inspected* per-scene mask guides. Python dependencies: `numpy`, `opencv-python`, `Pillow`; FFmpeg and ffprobe must exist. Current tested configuration: Linux, 540 × 960, H.264/AAC, four seconds, 30 fps, original footage. All results are drafts until human evaluation. This pilot does not invoke Adobe/Resolve/Remotion or any external account.

Do not infer a universal template from one example. Never carry its guides onto an unrelated face, camera angle or product. If a single clip cannot provide the intended story/coverage, state the need for new actual footage rather than fabricating camera views or claiming a crop creates coverage.
