#!/usr/bin/env python3
"""Deterministic crop, zoom, and asset-metadata gate for vibeMOS Visual Auditor.

This tool never performs generative enhancement. Zoom files are inspection aids only.
Coordinates are x1,y1,x2,y2 and may be pixels or normalized 0..1 values.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "Pillow is required. Install with: python -m pip install Pillow"
    ) from exc


def parse_region(value: str) -> tuple[str, tuple[float, float, float, float]]:
    try:
        name, coords = value.split(":", 1)
        parts = tuple(float(x.strip()) for x in coords.split(","))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Region must be NAME:x1,y1,x2,y2"
        ) from exc
    if not name.strip() or len(parts) != 4:
        raise argparse.ArgumentTypeError("Region must be NAME:x1,y1,x2,y2")
    x1, y1, x2, y2 = parts
    if x2 <= x1 or y2 <= y1:
        raise argparse.ArgumentTypeError("Region requires x2>x1 and y2>y1")
    return name.strip(), (x1, y1, x2, y2)


def safe_name(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip("-")
    return cleaned or "region"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def has_alpha(image: Image.Image) -> bool:
    # PNG can carry transparency in any mode through a tRNS chunk.
    return image.mode in {"RGBA", "LA", "PA"} or "transparency" in image.info


def has_transparent_pixels(image: Image.Image) -> bool:
    if not has_alpha(image):
        return False
    return image.convert("RGBA").getchannel("A").getextrema()[0] < 255


def to_pixel_box(
    coords: tuple[float, float, float, float],
    width: int,
    height: int,
    normalized: bool,
) -> tuple[int, int, int, int]:
    x1, y1, x2, y2 = coords
    if normalized:
        if not all(0.0 <= n <= 1.0 for n in coords):
            raise ValueError("Normalized region coordinates must be within 0..1")
        box = (
            round(x1 * width),
            round(y1 * height),
            round(x2 * width),
            round(y2 * height),
        )
    else:
        box = (round(x1), round(y1), round(x2), round(y2))
    px1, py1, px2, py2 = box
    if px1 < 0 or py1 < 0 or px2 > width or py2 > height:
        raise ValueError(f"Region {box} falls outside {width}x{height}")
    if px2 <= px1 or py2 <= py1:
        raise ValueError(f"Region {box} has no area")
    return box


def normalized_box(
    box: tuple[int, int, int, int], width: int, height: int
) -> list[float]:
    x1, y1, x2, y2 = box
    return [
        round(x1 / width, 6),
        round(y1 / height, 6),
        round(x2 / width, 6),
        round(y2 / height, 6),
    ]


def make_grid(image: Image.Image, divisions: int, output: Path) -> None:
    canvas = image.convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")
    width, height = canvas.size
    line_fill = (255, 48, 48, 170)
    label_fill = (255, 255, 255, 235)
    label_bg = (0, 0, 0, 150)
    font = ImageFont.load_default()

    for i in range(divisions + 1):
        x = round(i * width / divisions)
        y = round(i * height / divisions)
        draw.line((x, 0, x, height), fill=line_fill, width=1)
        draw.line((0, y, width, y), fill=line_fill, width=1)
        if i < divisions:
            x_label = f"x={i/divisions:.1f}"
            y_label = f"y={i/divisions:.1f}"
            draw.rectangle((x + 2, 2, x + 53, 14), fill=label_bg)
            draw.text((x + 4, 3), x_label, fill=label_fill, font=font)
            draw.rectangle((2, y + 2, 53, y + 14), fill=label_bg)
            draw.text((4, y + 3), y_label, fill=label_fill, font=font)

    canvas.save(output, "PNG")


FORMAT_ALIASES = {"JPG": "JPEG", "TIF": "TIFF"}


def image_format(image: Image.Image, path: Path) -> str:
    return (image.format or path.suffix.lstrip(".") or "UNKNOWN").upper()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create exact crops/zooms and measure actual asset gates."
    )
    parser.add_argument("image", type=Path, help="Source image file")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument(
        "--region",
        type=parse_region,
        action="append",
        default=[],
        help='Repeatable region: "name:x1,y1,x2,y2"',
    )
    parser.add_argument(
        "--normalized",
        action="store_true",
        help="Interpret region coordinates as 0..1 values",
    )
    parser.add_argument(
        "--zoom", type=int, nargs="+", default=[4, 8], help="Zoom factors"
    )
    parser.add_argument(
        "--resampling",
        choices=["nearest", "lanczos", "both"],
        default="both",
    )
    parser.add_argument(
        "--grid",
        type=int,
        default=0,
        help="Write a coordinate grid with N divisions (0 disables)",
    )
    parser.add_argument("--min-long-edge", type=int)
    parser.add_argument("--aspect", type=float, help="Expected width/height ratio")
    parser.add_argument(
        "--aspect-tolerance",
        type=float,
        default=0.01,
        help="Relative tolerance, e.g. 0.01 = 1%%",
    )
    parser.add_argument("--expected-format", type=str)
    alpha = parser.add_mutually_exclusive_group()
    alpha.add_argument(
        "--require-alpha",
        action="store_true",
        help="Require at least one pixel that is not fully opaque, in any frame",
    )
    alpha.add_argument(
        "--forbid-alpha",
        action="store_true",
        help="Fail if an alpha channel or transparency key exists, even if opaque",
    )
    parser.add_argument(
        "--report", type=Path, help="JSON report path; defaults inside out-dir"
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    source: Path = args.image
    if not source.is_file():
        print(f"ERROR: image not found: {source}", file=sys.stderr)
        return 1
    if any(z < 1 for z in args.zoom):
        print("ERROR: zoom factors must be >= 1", file=sys.stderr)
        return 1
    if args.grid < 0:
        print("ERROR: grid divisions must be >= 0", file=sys.stderr)
        return 1
    if args.aspect is not None and args.aspect <= 0:
        print("ERROR: aspect must be > 0", file=sys.stderr)
        return 1

    # Output names must also be distinct on case-insensitive filesystems.
    seen_stems: dict[str, str] = {}
    for region_name, _ in args.region:
        stem = safe_name(region_name).casefold()
        if stem in seen_stems:
            print(
                f"ERROR: regions {seen_stems[stem]!r} and {region_name!r} "
                "map to the same crop filename. Use distinct region names.",
                file=sys.stderr,
            )
            return 1
        seen_stems[stem] = region_name

    args.out_dir.mkdir(parents=True, exist_ok=True)
    report_path = args.report or args.out_dir / "critical-detail-report.json"

    try:
        with Image.open(source) as raw:
            frames = int(getattr(raw, "n_frames", 1))
            decoded_format = image_format(raw, source)
            image = ImageOps.exif_transpose(raw).copy()
            alpha_present = has_alpha(image)
            transparent_pixels = has_transparent_pixels(image)
            for index in range(1, frames):
                raw.seek(index)
                alpha_present = alpha_present or has_alpha(raw)
                transparent_pixels = transparent_pixels or has_transparent_pixels(raw)
    except (OSError, SyntaxError) as exc:
        print(f"ERROR: cannot decode image: {exc}", file=sys.stderr)
        return 1

    width, height = image.size
    ratio = width / height
    source_mode = image.mode
    if source_mode == "CMYK":  # PNG crops cannot store CMYK.
        image = image.convert("RGB")

    gates: dict[str, Any] = {}
    if args.min_long_edge is not None:
        gates["min_long_edge"] = {
            "expected": args.min_long_edge,
            "observed": max(width, height),
            "pass": max(width, height) >= args.min_long_edge,
        }
    if args.aspect is not None:
        relative_error = abs(ratio - args.aspect) / args.aspect
        gates["aspect"] = {
            "expected": args.aspect,
            "observed": round(ratio, 8),
            "relative_error": round(relative_error, 8),
            "tolerance": args.aspect_tolerance,
            "pass": relative_error <= args.aspect_tolerance,
        }
    if args.expected_format:
        expected = args.expected_format.upper().lstrip(".")
        expected = FORMAT_ALIASES.get(expected, expected)
        gates["format"] = {
            "expected": expected,
            "observed": decoded_format,
            "pass": decoded_format == expected,
        }
    if args.require_alpha:
        gates["alpha"] = {
            "expected": True,
            "observed": alpha_present,
            "transparent_pixels": transparent_pixels,
            "pass": transparent_pixels,
        }
    if args.forbid_alpha:
        gates["alpha"] = {
            "expected": False,
            "observed": alpha_present,
            "pass": not alpha_present,
        }

    grid_path: str | None = None
    if args.grid:
        grid_file = args.out_dir / f"{source.stem}-grid-{args.grid}.png"
        make_grid(image, args.grid, grid_file)
        grid_path = str(grid_file)

    regions_report: list[dict[str, Any]] = []
    for region_name, coords in args.region:
        try:
            box = to_pixel_box(coords, width, height, args.normalized)
        except ValueError as exc:
            print(f"ERROR: {region_name}: {exc}", file=sys.stderr)
            return 1

        crop = image.crop(box)
        stem = safe_name(region_name)
        native_path = args.out_dir / f"{stem}-native.png"
        crop.save(native_path, "PNG")

        # Pillow silently uses nearest for palette and 1-bit images.
        zoom_source = crop
        if crop.mode in {"P", "1"}:
            zoom_source = crop.convert("RGBA" if alpha_present else "RGB")

        zoom_outputs: list[dict[str, Any]] = []
        methods = (
            [args.resampling]
            if args.resampling != "both"
            else ["nearest", "lanczos"]
        )
        resample_map = {
            "nearest": Image.Resampling.NEAREST,
            "lanczos": Image.Resampling.LANCZOS,
        }
        for factor in sorted(set(args.zoom)):
            for method in methods:
                zoomed = zoom_source.resize(
                    (crop.width * factor, crop.height * factor),
                    resample=resample_map[method],
                )
                zoom_path = args.out_dir / f"{stem}-{factor}x-{method}.png"
                zoomed.save(zoom_path, "PNG")
                zoom_outputs.append(
                    {
                        "factor": factor,
                        "method": method,
                        "path": str(zoom_path),
                        "dimensions": [zoomed.width, zoomed.height],
                        "evidence_note": "inspection aid only; no new source detail",
                    }
                )

        regions_report.append(
            {
                "name": region_name,
                "pixel_box": list(box),
                "normalized_box": normalized_box(box, width, height),
                "native_dimensions": [crop.width, crop.height],
                "native_crop": str(native_path),
                "zoom_outputs": zoom_outputs,
            }
        )

    gate_values = [entry["pass"] for entry in gates.values()]
    all_gates_pass = all(gate_values) if gate_values else None
    report = {
        "source": {
            "path": str(source),
            "sha256": sha256(source),
            "decoded_format": decoded_format,
            "dimensions": [width, height],
            "aspect_ratio": round(ratio, 8),
            "mode": source_mode,
            "crop_mode": image.mode,
            "alpha": alpha_present,
            "transparent_pixels": transparent_pixels,
            "frames": frames,
        },
        "grid": grid_path,
        "regions": regions_report,
        "gates": gates,
        "all_requested_gates_pass": all_gates_pass,
        "epistemic_note": (
            "Crops preserve source pixels, except that CMYK is converted to RGB "
            "(mode versus crop_mode). Zoom outputs are inspection aids and "
            "must not be reported as native resolution or recovered detail."
        ),
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

    if all_gates_pass is False:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
