# episMOS Releases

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

## Plugin catalogue

`docs/catalog.json` lists every tool in the episMOS field guide with its release status. The guide reads it to show which plugins have a public package and to build the download address from the plugin id and version. An entry is marked `stable` only after its release holds `<id>-<version>.zip` and the matching `.sha256` file.

Each tool has a small release page under `docs/plugins/<id>/` (instructMOS: `docs/plugins/instructmos/download.html`). The page reads the catalogue through `docs/plugins/dispatch.js`, shows the status, version and SHA-256, and offers the ZIP only for a `stable` entry.

## Publish a web release

1. Put the tested offline HTML in `docs/instructmos/index.html` and push to `main`. GitHub Pages updates its copy.
2. Create the next `instructmos-web-rN` tag on the current `main` commit and push the tag. The workflow publishes the tagged HTML and its SHA-256 checksum.
3. Verify that GitHub Pages, the latest download and the tagged release match. Deployment to Simply is a separate step.

Run the workflow manually with an existing tag to verify an earlier release.

## Publish a stable plugin release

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
