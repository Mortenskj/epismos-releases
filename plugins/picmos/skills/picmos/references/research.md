# Source register and evidence boundary

This is the historical provenance register for the 2026-10-09/10 builds, consolidated
for this candidate. These links were not all reopened during the current hardening run.
Read current primary documentation when a task depends on a volatile capability.
The host's actual tools and the current operating contract govern execution.

## Task-relevant sources

| Source | Reason to consult it | Boundary |
|---|---|---|
| [OpenAI image prompting](https://developers.openai.com/api/docs/guides/image-prompting) | Concrete scenes, constraints and reference roles. | API controls are not native host controls. |
| [Images in ChatGPT](https://help.openai.com/en/articles/11084440-images-in-chatgpt) | Current native editing behaviour and limitations. | Selection/prompting is not proof of exact preservation. |
| [Adobe reference images](https://helpx.adobe.com/ca/photoshop/desktop/create-open-import-images/create-images/use-reference-images-for-consistent-results.html) | Existing reference-role workflows. | No Adobe integration or novelty claim follows. |
| [Adobe Harmonize](https://helpx.adobe.com/ca/photoshop/desktop/repair-retouch/remove-objects-fill-space/blend-subjects-with-harmonize.html) | An existing alternative for subject/background integration. | Local channel crossfade is not generative harmonization. |
| [GenEval](https://proceedings.neurips.cc/paper_files/paper/2023/hash/a3bf71c7c63f0c3bcb7ff67c67b1e7b1-Abstract-Datasets_and_Benchmarks.html) | Compositional alignment as a distinct evaluation construct. | No detector is bundled or executed. |
| [GEditBench v2](https://arxiv.org/abs/2603.28547) | Identity, structure and semantic consistency as edit-review concerns. | Historical abstract-level use; no judge or scores are transferred. |
| [HEIM](https://arxiv.org/abs/2311.04287) | Separating image-evaluation constructs. | Historical model results are not a current ranking. |
| [CHI fixation study](https://arxiv.org/abs/2403.11164) and [design-education study](https://doi.org/10.1017/S0890060425100061) | Research context for testing alternative ideas and reference use. | Different designs do not support a universal claim that AI/reference use helps or harms creativity. |

## Packaging sources, only for maintenance

[Plugin packaging](https://developers.openai.com/plugins/build/plugins),
[skills guidance](https://developers.openai.com/plugins/build/skills) and the
[Agent Plugins schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)
are format/authoring sources. Local validation, account import, native activation and
actual tool execution are separate observations. Ordinary image tasks do not load them.

## Owner sources and attribution

K1–K5 remain unchanged with actual byte bindings in [source-map](source-map.json).
The 50 recipe cards are community-source adaptations, not fifty validated generations.
The original source archive and detailed development history remain maintenance material.
Optional designMOS/forgeMOS handoff attribution is in [integrations](integrations.md).
These methods are not runtime dependencies or automatic permission to access projects.

## What remains unproven

The plugin's added visual value over a good native baseline remains unverified until a
matched [benchmark](benchmark.md) is run on actual outputs. Source citations, hashes,
helper tests and model agreement do not establish owner acceptance, originality,
legal clearance or comparative superiority. Keep brief fit, preservation, craft and
correction cost separate, and record the scope of any real result.
