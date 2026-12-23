# Scene Compositor — run contract

**Current actual scope:** 2D post-production prototype for upright 540 × 960 footage at constant 30 fps with an explicit user-checked polygon seed, up to 10 s. Only a single source clip and a user-declared coloured right-side plate ROI are supported. Not an automatic video editor, face segmenter, 3D scene tracker, professional matte, commercial grading tool, or independent commercial director.

## Input JSON

- `source`: local path to authorized existing media; never URL or external upload. The engine does not ask for payment or credentials.
- `start`, `duration`, `fps=30`, `size=[540,960]`: timings and output. The acceptance fixture is 4 s. Only a 540×960 result has been test-qualified.
- `crop=[x,y,w,h]`: upright source coordinates **after** FFmpeg honours rotation metadata, not raw encoded pixels. Must align with 9:16 output.
- `mask_guide.outer`: human-reviewed polygon around the subject, coordinates in 540×960 composition space; `seeds` four-tuples `[cx,cy,rx,ry]` marking likely foreground; `fade_start/end` y coordinates where the matte's authority ends.
- `plate_roi=[left,top,right,bottom]`, `plate_hint=[x,y]`: green-plate detection anchor. Detector uses HSV threshold and continuity; it can fail on other colours, low light or ambiguous scenes. Review actual output, never claim universal object tracking.
- `text`: fixed four semantic levels (`top`, `sub`, `behind`, `footer`). These are genuine strings, not source-of-truth for factual claims. The example names/achievements must be adjusted to each case.
- `rights`: declared source scope, not legal clearance.

## Output

- `output.mp4`: a genuine H264/AAC local MP4; original identity pixels preserved in subject.
- `motion_A_natural_sound.mp4`: identical composited video stream with unaltered-location recording audio (gain differs).
- `clean_baseline.mp4`: matching 4-s crop without added visual effects, for blind visual comparison.
- `original_score.wav`: original synthesized audio test track (no stock music).
- `render_stats.json`: tracking coordinates/areas and mask evidence; these are instrument readings, not perceptual scores.
- `debug/`: sampled frame and mask images. Not full-frame human evaluation.

## Required safety and truth boundaries

- Source video may contain additional people and logos; protect only the approved subject. Do not use foreign sponsor marks as owned branding.
- The sample mask is reviewed for the *upper body*, not all hair, hands, equipment or legs. Lower-body matte errors can occur; never call it a complete rotoscope.
- The real bar plate is tracked from coloured pixels; the graphic arc is intentionally a design treatment, not evidence of physical sparks/light.
- Keep scene facts and athlete-level facts separate. Unknown rights hold publication.
- No strobe, synthetic acceleration of the actual lift, implied multiple real achievements from a repeated attempt or unsupported claims.
- FFmpeg `-f null` and luminance scans cannot establish human auditory, visual or medical safety; review the actual movie on the destination screen.

## Upgrade criteria

If the image needs hair-level or high-occlusion precision, implement a manually reviewed frame-by-frame matte or route to an available professional compositor. Stop generating effects if the primary story, footage coverage, rights or sound has not been resolved.
