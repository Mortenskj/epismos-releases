# Stable Audio adapter

**Verified public docs: 2026-09-27.** Registry: [capability-registry.yaml](../generation/capability-registry.yaml).

## Model scope først

Stable Audio 3.0-familien og de dokumenterede Stable Audio 2.5 API-workflows må ikke blandes til én fiktiv featureliste. I snapshotet er 3.0-familien den aktuelle 2026-generation med op til seks minutters variable generationer; 2.5-API'et dokumenterer text-to-audio, audio-to-audio og inpainting med egne limits/specs.

Når brugeren ikke angiver model/API, hold briefet model-neutralt og verificér den konkrete workflow-feature før et funktionsafhængigt råd.

## Oversæt soundMOS-briefet

Lever en `STABLE AUDIO BRIEF` med scene/song intent, duration intent, instrument-/texture roles, development, production character og eventuel reference/edit intent. Brug audio-to-audio/inpaint kun på et model/API-scope der faktisk dokumenterer det.

## Repair og grænser

Local repair/inpainting er model-specifikt; overfør ikke Suno/Eleven/Mureka edit-syntax. Den rå researchs blanketpåstand om “ingen vokal” er ikke promoveret som universel current regel. Lov hverken vokal eller fravær af vokal uden model-specifik current dokumentation.

Officielle specs dokumenterer capability, ikke superiority eller brugerens plan/adgang.
