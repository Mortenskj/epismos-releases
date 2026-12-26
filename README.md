# The Copper Valley: A Field Guide to AI

[![A green clothbound field guide with a copper emblem, lying on moss in a sunlit forest](docs/field-guide-cover.jpg)](https://fieldguide.epismos.com/)

**[Open the book](https://fieldguide.epismos.com/)** in your browser, on a phone or a computer.

Thirty-eight AI tools, drawn as copper creatures in the woods around a real Danish lake. Each has a story, its habits, its limits and, where there is one, a download.

31 of the 38 are here as free plugins for Claude Code and Codex. They are MIT licensed, except for the bundled UBMA text in five of them (askMOS, episMOS, prismMOS, ubmaMOS and vidMOS), which stays all rights reserved. Nine have their instructions in Danish, searchMOS among them. New here? Start with one:

- [searchMOS](plugins/searchmos/) follows the main claims in a report back to their source.
- [antiMOS](plugins/antimos/) finds the sentences that could sit on anyone's website.
- [razorMOS](plugins/razormos/) makes code shorter without changing what it does.

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install searchmos@epismos-releases
```

All 31 are listed under [More plugins](#more-plugins) and in the sections above it.

## InstructMOS

[Open the release site](https://mortenskj.github.io/epismos-releases/) · [Open InstructMOS](https://instruct.epismos.com/?lang=en) · [See all releases](https://github.com/Mortenskj/epismos-releases/releases)

InstructMOS helps you choose where to save working instructions in ChatGPT, Claude or Gemini and try them on a task. Each web release includes a standalone HTML file for offline use and its SHA-256 checksum.

[Download the latest offline guide](https://github.com/Mortenskj/epismos-releases/releases/latest/download/instructmos.html)

## InstructMOS plugin

The plugin supports Claude Code, Codex and Gemini CLI. See the [plugin README](plugins/instructmos/) for installation commands, or open the [installation guide and download](https://mortenskj.github.io/epismos-releases/plugins/instructmos/). The guide is also [available in Danish](https://mortenskj.github.io/epismos-releases/plugins/instructmos/da/).

## antiMOS plugin

antiMOS is an editorial ghostwriter for distinctive writing, images and websites. It is packaged for Claude Code and Codex. See the [plugin README](plugins/antimos/) for installation commands, or download the ZIP from the [antiMOS 0.1.4 release](https://github.com/Mortenskj/epismos-releases/releases/tag/antimos-v0.1.4).

## razorMOS plugin

razorMOS simplifies code and skill instructions while preserving required behaviour. It is packaged for Claude Code and Codex. See the [plugin README](plugins/razormos/) for installation commands, or download the ZIP from the [razorMOS 0.1.3 release](https://github.com/Mortenskj/epismos-releases/releases/tag/razormos-v0.1.3).

## skillMOS plugin

skillMOS converts a skill into a plugin, builds or audits SKILL.md and plugin ZIPs, preserves source files, and helps diagnose why a skill does not load. It includes the plugMOS module, and its instructions are written in Danish. It is packaged for Claude Code and Codex. See the [plugin README](plugins/skillmos/) for installation commands, or download the ZIP from the [skillMOS 2.0.5 release](https://github.com/Mortenskj/epismos-releases/releases/tag/skillmos-v2.0.5).

## More plugins

These plugins are packaged for Claude Code and Codex. Each README holds the installation commands, and each release page shows the current version and offers the ZIP.

| Plugin and release page | What it does | Installation |
| --- | --- | --- |
| [aniMOS](https://mortenskj.github.io/epismos-releases/plugins/animos/) | aniMOS builds and refines Three.js scenes, edits animation timing offline, and renders storyboard frames and MP4 video with sound. | [README](plugins/animos/) |
| [bookMOS](https://mortenskj.github.io/epismos-releases/plugins/bookmos/) | bookMOS guides a complete book: audience, story, manuscript and dummy, character and world references, illustrations, layout, repair and checked delivery. | [README](plugins/bookmos/) |
| [conductMOS](https://mortenskj.github.io/epismos-releases/plugins/conductmos/) | conductMOS creates editable presentations with portable HTML, speaker notes, reveal steps and custom sandboxed HTML graphics. | [README](plugins/conductmos/) |
| [expertMOS](https://mortenskj.github.io/epismos-releases/plugins/expertmos/) | expertMOS looks at a task the way an experienced practitioner would, and applies the resulting decisions with the relevant specialist. | [README](plugins/expertmos/) |
| [guardMOS](https://mortenskj.github.io/epismos-releases/plugins/guardmos/) | guardMOS is a defensive security plugin. It turns services, threats and requirements into owned, testable defences with evidence. | [README](plugins/guardmos/) |
| [modelMOS](https://mortenskj.github.io/epismos-releases/plugins/modelmos/) | modelMOS recommends a model and reasoning effort for a task, and delegates only where the host offers its own agent controls. | [README](plugins/modelmos/) |
| [promptMOS](https://mortenskj.github.io/epismos-releases/plugins/promptmos/) | promptMOS turns a request into a clear prompt, keeps its requirements and source material, and stops there. | [README](plugins/promptmos/) |
| [statusMOS](https://mortenskj.github.io/epismos-releases/plugins/statusmos/) | statusMOS assesses whether a website, managed backend or AI system is ready to release: security, reliability, recovery and handover. An engineering manual in English is included. | [README](plugins/statusmos/) |
| [ubmaMOS](https://mortenskj.github.io/epismos-releases/plugins/ubmamos/) | ubmaMOS runs bounded audits of a plan, text or result in three sizes: 2-Line, Minimal and Full. | [README](plugins/ubmamos/) |
| [vibeMOS](https://mortenskj.github.io/epismos-releases/plugins/vibemos/) | vibeMOS helps you build software with an AI assistant. It holds four skills: Core, Governed Execution, Diagnostic Probe and Visual Auditor. | [README](plugins/vibemos/) |
| [loopMOS](https://mortenskj.github.io/epismos-releases/plugins/loopmos/) | loopMOS runs bounded loops where each round uses the feedback from the one before: an exact number of rounds, or until agreed checks pass. | [README](plugins/loopmos/) |
| [episMOS](https://mortenskj.github.io/epismos-releases/plugins/epismos/) | episMOS turns a request into a clear prompt, runs bounded UBMA audits of a plan or text, and points to the MOS plugin that fits a task. | [README](plugins/epismos/) |
| [harnessMOS](https://mortenskj.github.io/epismos-releases/plugins/harnessmos/) | harnessMOS checks a skill or plugin without changing it: it inspects the files, runs a bounded check where the host can run code, and says what was not covered. | [README](plugins/harnessmos/) |
| [picMOS](https://mortenskj.github.io/epismos-releases/plugins/picmos/) | picMOS helps you create, edit and review images with concise art direction, and keeps the details you have locked. | [README](plugins/picmos/) |
| [plugMOS](https://mortenskj.github.io/epismos-releases/plugins/plugmos/) | plugMOS finds the smallest skill, agent plugin or MCP integration that solves a concrete task, and says which layer was actually tested. | [README](plugins/plugmos/) |
| [poetMOS](https://mortenskj.github.io/epismos-releases/plugins/poetmos/) | poetMOS is an editor for people who have no editor: it finds what a text and its sources can carry, and what still has to be settled. | [README](plugins/poetmos/) |
| [reverseMOS](https://mortenskj.github.io/epismos-releases/plugins/reversemos/) | reverseMOS adapts existing software or a workflow into something you can use, by integration, extension, source reuse or reconstruction. | [README](plugins/reversemos/) |
| [reviewMOS](https://mortenskj.github.io/epismos-releases/plugins/reviewmos/) | reviewMOS reviews HTML, text, images and instructions. Each reviewer looks at one question and ties its findings to the material. | [README](plugins/reviewmos/) |
| [searchMOS](https://mortenskj.github.io/epismos-releases/plugins/searchmos/) | searchMOS writes sharper research prompts, answers questions from sources, and checks finished research reports, with counter-evidence and clear uncertainty. | [README](plugins/searchmos/) |
| [soundMOS](https://mortenskj.github.io/epismos-releases/plugins/soundmos/) | soundMOS takes a song from idea and lyrics to composition, vocals, arrangement and a clear brief for music-AI tools, and repairs only the weakest layer. | [README](plugins/soundmos/) |
| [uiMOS](https://mortenskj.github.io/epismos-releases/plugins/uimos/) | uiMOS turns user intent into a working web or app interface: visual design, layout, accessibility, interaction states and checks of the result. | [README](plugins/uimos/) |
| [innoMOS](https://mortenskj.github.io/epismos-releases/plugins/innomos/) | innoMOS plays first: seven silly, childish ideas for a problem, or three to five random things that have to become something together. It makes an idea real when you ask. | [README](plugins/innomos/) |
| [prismMOS](https://mortenskj.github.io/epismos-releases/plugins/prismmos/) | prismMOS weighs a plan or a claim against evidence, looks for the strongest objection, and says what to do next. It can also check a skill package, write a prompt, or pick up agreed work. | [README](plugins/prismmos/) |
| [vidMOS](https://mortenskj.github.io/epismos-releases/plugins/vidmos/) | vidMOS directs a video from the brief to the finished cut: story, shot cards, editing of your own footage, review of takes and delivery. | [README](plugins/vidmos/) |
| [askMOS](https://mortenskj.github.io/epismos-releases/plugins/askmos/) | askMOS works out what you mean with as few clicks and words as possible, and then does the task. It includes guided templates for a photo prompt, a video prompt, a prompt and a meeting. | [README](plugins/askmos/) |
| [petMOS](https://mortenskj.github.io/epismos-releases/plugins/petmos/) | petMOS creates and animates a character from its brief or existing artwork, and delivers real frames, a playable preview and a ZIP. | [README](plugins/petmos/) |
| [designMOS](https://mortenskj.github.io/epismos-releases/plugins/designmos/) | designMOS plans rooms and kitchens, protects a design you have already chosen, and improves a website one tested step at a time. | [README](plugins/designmos/) |

## Plugin catalogue

`docs/catalog.json` lists every tool in the episMOS field guide with its release status. The guide reads it to show which plugins have a public package and to build the download address from the plugin id and version. An entry is marked `stable` only after its release holds `<id>-<version>.zip` and the matching `.sha256` file.

Each tool has a small release page under `docs/plugins/<id>/` (instructMOS: `docs/plugins/instructmos/download.html`). The page reads the catalogue through `docs/plugins/dispatch.js`, shows the status, version and SHA-256, and offers the ZIP only for a `stable` entry.

## Publish a web release

1. Put the tested offline HTML in `docs/instructmos/index.html` and push to `main`. GitHub Pages updates its copy.
2. Create the next `instructmos-web-rN` tag on the current `main` commit and push the tag. The workflow publishes the tagged HTML and its SHA-256 checksum.
3. Verify that GitHub Pages, the latest download and the tagged release match. Deployment to Simply is a separate step.

Run the workflow manually with an existing tag to verify an earlier release.

## Publish the other plugins

1. Put the new public package in `plugins/<id>/` with a higher version in every manifest and in the first line of its README. List a new plugin in `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json` and `.gitattributes`.
2. Open a pull request. The **Plugin releases** workflow checks the package and builds the ZIP without publishing it.
3. Merge the pull request. The workflow creates the release `<id>-vX.Y.Z` with the ZIP and its `.sha256` file, compares GitHub's digest with its own, and marks the version `stable` in `docs/catalog.json`.

The workflow never replaces a published version, and it does not mark a plugin release as the latest one, because the latest release is the offline InstructMOS guide. Run it manually to finish a run that stopped halfway. `python3 scripts/release-plugins.py check` runs the same checks locally on the committed files.

## Publish a stable instructMOS plugin release

Create a public release tagged `instructmos-vX.Y.Z` with
`instructmos-X.Y.Z.zip` and `instructmos-X.Y.Z.zip.sha256`. Set the tag to
the commit containing the package source. Publish it as a stable release
once both files are uploaded.

The **InstructMOS plugin download pointer** workflow selects the highest
complete, stable plugin release and checks its SHA-256 file against GitHub's
ZIP digest. It then updates `docs/plugins/instructmos/latest.json`, which the
online guide reads from GitHub. The workflow skips web tags, drafts and
prereleases. Older releases retain their tags and assets.

Publish in GitHub or with `gh release create` under a user account. If a
workflow published the release using the built-in `GITHUB_TOKEN`, run
**InstructMOS plugin download pointer** manually afterward. You can also
run it after correcting release assets.
