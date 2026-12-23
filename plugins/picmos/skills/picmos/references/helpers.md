# Optional local helpers

These helpers are not required to generate an ordinary image. Use them only when the
host exposes the actual package files and a suitable Python runtime. Resolve real paths;
a skill URI or described filename is not a mounted file. Do not install dependencies
silently. Core declaration helpers use Python's standard library. Image operations require
Pillow already available. Read a script before executing it on user files.

From the actually resolved `skills/picmos` directory, the CLI entry points are:

```sh
python scripts/recipes.py --id 16
python scripts/recipes.py --list
python scripts/inspect_image.py actual-output.png --dimensions 1024 1024 --format PNG
python scripts/inspect_image.py actual-cutout.png --transparency required
python scripts/preserve.py actual-source.png actual-patch.png approved-mask.png new-output.png --confirm-mask
python scripts/contracts.py actual-order.json --source-id actual-resolved-source
```

The example filenames are placeholders, not existing user assets. The preserve command
writes a new PNG and therefore needs that actual write/mask scope; inspect is read-only.
Do not run example commands until the real inputs and desired output are resolved.

Callable utilities: `compile_image_brief` / `resolve_references` for declarations,
`select_approved_source` / `reduce_locks` for caller-bound user decisions,
`compare_directions` for declared variant axes, and `series_order` / `series_coverage`
for task-local row/count organisation. They neither authenticate user decisions nor
run the native image tool. Prefer direct model reasoning for a simple creative task.

## Round-two additions

From the actual skill directory (filenames below are placeholders):

```sh
python scripts/crop.py source.png new-crop.png --ratio 16 9 --keep-box 10 20 120 200 --confirm-crop
python scripts/blend.py source.png patch.png weights.png support.png new-blend.png --confirm-masks
python scripts/compare.py source.png candidate.png --support support.png
```

Crop and blend write new PNGs; compare is read-only. The confirmation switches represent
an already-covered user mandate, not a new mandatory confirmation question and not proof
of authentication. Both writers accept optional `--source-sha256` for actual source binding.
Read [editing](editing.md) and [delivery](delivery.md) for supported modes, masks, limits,
metadata and the encoded-color boundary before using a writer on a user's actual image.

Callable additions: `scene.validate_scene` / `compile_scene` preserve structured entity
and relation declarations; `crop.plan_crop` / `plan_slots` reason about geometry only;
`blend.blend_images` mixes actual arrays; `compare.compare_files` reads real pixel changes.
`image_io.write_png_new` is an internal shared writer, not another user-facing image model.
Ordinary native creation still needs no Python or local preflight.

`review.bound_review(candidate, review, requirements, source_path=...)` is read-only:
actual file identity plus declared-check coverage, not reviewer authentication or image
judgement. `series.series_file_coverage(plan, outputs, allow_content_reuse=False)` checks
actual bounded PNG files and decoded duplicates; set reuse only when genuinely wanted.
These callable helpers do not run an image model or persist state.
