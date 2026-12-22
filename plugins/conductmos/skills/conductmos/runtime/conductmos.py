"""conductMOS: validate editable projects, build portable HTML presentations, check them as drawn, and keep one file per slide.

Python 3.10+ standard library only. No model, network, server, or account connection.
"""
from __future__ import annotations

import argparse
import base64
from functools import lru_cache
import html
import json
import math
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAX_BYTES = 20 * 1024 * 1024
FONTS = ("system", "serif", "mono")


@lru_cache(maxsize=1)
def motion_catalog() -> dict:
    return json.loads((ROOT / "motion-presets.json").read_text(encoding="utf-8"))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def number(value: object, low: float, high: float, name: str) -> None:
    require(type(value) in (int, float) and math.isfinite(value) and low <= value <= high,
            f"{name} must be a number from {low} to {high}")


def text(value: object, maximum: int, name: str) -> None:
    require(isinstance(value, str) and len(value.encode("utf-16-le")) <= 2 * maximum,
            f"{name} must be text, at most {maximum} characters in Studio")


def colour(value: object, name: str) -> None:
    require(isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value) is not None,
            f"{name} must be a colour such as #263236")


def identifier(value: object, name: str) -> None:
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", value) is not None,
            f"{name} must use 1–80 letters, numbers, underscores or dashes")


def validate_motion(owner: dict, options: dict, label: str, matches: set[str] | None = None, *, timing: bool = False) -> None:
    if "motion" not in owner:
        return
    settings = owner["motion"]
    require(isinstance(settings, dict), f"{label} motion must be an object")
    for key, value in settings.items():
        if key == "wordGapMs" and timing:
            limits = motion_catalog()["timing"][key]
            number(value, limits["minimum"], limits["maximum"], f"{label} word gap in milliseconds")
            require(int(value) == value, f"{label} word gap must be a whole number")
        elif key == "match" and matches is not None:
            identifier(value, "Match key")
            require(value not in matches, f"{label} repeats match key {value!r} on this slide")
            matches.add(value)
        else:
            require(key in options and isinstance(value, str) and value in options[key],
                    f"{label} has an unsupported motion setting {key!r}: {value!r}")


def validate_project(p: object, minutes: float | None = None) -> dict:
    require(isinstance(p, dict), "The project must be a JSON object")
    require(p.get("format") == "conductMOS" and p.get("version") == 1, "This file must be a conductMOS version 1 project")
    identifier(p.get("id"), "Project ID")
    text(p.get("title"), 300, "Project title")
    number(p.get("width"), 480, 3840, "Canvas width")
    number(p.get("height"), 270, 2160, "Canvas height")
    theme = p.get("theme")
    require(isinstance(theme, dict), "Theme is missing")
    for key in ("paper", "ink", "accent"):
        colour(theme.get(key), f"Theme {key}")
    require(theme.get("font") in FONTS, "Theme font must be system, serif, or mono")
    if "motion" in p:
        validate_motion(p, motion_catalog()["presets"], "Project", timing=True)
    assets = p.get("assets")
    require(isinstance(assets, dict) and len(assets) <= 200, "Assets must be an object with no more than 200 images")
    asset_bytes = 0
    for key, data in assets.items():
        identifier(key, "Image ID")
        require(isinstance(data, str), "Image data must be text")
        match = re.fullmatch(r"data:image/(png|jpeg|webp|gif);base64,([A-Za-z0-9+/=]+)", data)
        require(match is not None, "Images must be embedded PNG, JPEG, WebP, or GIF data; remote links and SVG are not supported")
        try:
            decoded = base64.b64decode(match.group(2), validate=True)
        except ValueError as exc:
            raise ValueError("The image has invalid base64 data") from exc
        require(len(decoded) <= 5 * 1024 * 1024, "Each image must be at most 5 MB")
        asset_bytes += len(data)
    require(asset_bytes <= MAX_BYTES, "The project images are too large; use smaller image files")
    slides = p.get("slides")
    require(isinstance(slides, list) and 1 <= len(slides) <= 100, "A project needs 1–100 slides")
    slide_ids, element_ids = set(), set()
    for index, s in enumerate(slides):
        prefix = f"Slide {index + 1}"
        require(isinstance(s, dict), f"{prefix} must be an object")
        identifier(s.get("id"), f"{prefix} ID")
        require(s["id"] not in slide_ids, "Slide IDs must be unique")
        slide_ids.add(s["id"])
        for field in ("title", "notes", "cue"):
            text(s.get(field), 20000 if field != "title" else 300, f"{prefix} {field}")
        number(s.get("duration"), 0, 7200, f"{prefix} seconds")
        if s.get("background"):
            colour(s["background"], f"{prefix} background")
        step_notes = s.get("stepNotes", {})
        require(isinstance(step_notes, dict), f"{prefix} stepNotes must be an object")
        for key, note in step_notes.items():
            require(re.fullmatch(r"(?:[0-9]|1[0-9]|20)", key) is not None, "Step-note keys must be 0–20")
            text(note, 20000, "Step note")
        elements = s.get("elements")
        require(isinstance(elements, list) and len(elements) <= 100, f"{prefix} can contain at most 100 elements")
        if "motion" in s:
            validate_motion(s, motion_catalog()["presets"], prefix, timing=True)
        matches: set[str] = set()
        for e in elements:
            require(isinstance(e, dict), "Each canvas element must be an object")
            identifier(e.get("id"), "Element ID")
            require(e["id"] not in element_ids, "Element IDs must be unique throughout the project")
            element_ids.add(e["id"])
            require(e.get("type") in ("text", "shape", "image", "html"), "Element type must be text, shape, image, or html")
            for key in ("x", "y", "w", "h"):
                number(e.get(key), 0 if key in ("x", "y") else 1,
                       p["width"] if key in ("x", "w") else p["height"], f"Element {key}")
            require(e["x"] + e["w"] <= p["width"] + .01 and e["y"] + e["h"] <= p["height"] + .01,
                    "Keep every element inside the canvas")
            number(e.get("opacity"), 0, 100, "Element opacity")
            require(type(e.get("reveal")) is int and 0 <= e["reveal"] <= 20, "Show-on-click must be a whole number from 0 to 20")
            if "motion" in e:
                element_options = {"arrival": motion_catalog()["arrivals"]}
                if e["type"] == "text":
                    element_options["role"] = motion_catalog()["roles"]
                validate_motion(e, element_options, prefix, matches if e["type"] == "text" else None)
            if e["type"] == "text":
                text(e.get("text"), 20000, "Element text")
                number(e.get("size"), 8, 600, "Text size")
                colour(e.get("color"), "Text colour")
                require(e.get("font") in FONTS, "Text font is not supported")
                require(type(e.get("bold")) is bool, "Bold must be true or false")
                require(e.get("align") in ("left", "center", "right"), "Text alignment must be left, center, or right")
            elif e["type"] == "shape":
                colour(e.get("fill"), "Shape colour")
                number(e.get("radius"), 0, 400, "Shape corner radius")
            elif e["type"] == "html":
                text(e.get("code"), 200000, "HTML graphic code")
                text(e.get("title"), 300, "HTML graphic title")
            else:
                require(e.get("asset") in assets, "An image points to a missing asset")
                text(e.get("alt"), 1000, "Image description")
                require(e.get("fit") in ("contain", "cover"), "Image fit must be contain or cover")
    if minutes is not None:
        require(abs(sum(s["duration"] for s in slides) - minutes * 60) < .01,
                f"Slide timings must add up to {minutes:g} minutes")
    require(len(json.dumps(p, ensure_ascii=False).encode("utf-8")) <= MAX_BYTES, "Project file must be at most 20 MB")
    return p


def player_html(project: dict) -> str:
    validate_project(project)
    raw = json.dumps(project, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = (ROOT / "player.template.html").read_text(encoding="utf-8")
    require(template.count("__PROJECT_DATA__") == 1, "Player template placeholder is missing or repeated")
    return template.replace("__PROJECT_DATA__", raw)


def notes_html(project: dict) -> str:
    esc = html.escape
    elapsed, sections = 0, []
    for index, s in enumerate(project["slides"]):
        minutes = lambda value: f"{int(value)//60}:{int(value)%60:02}"
        steps = "".join(f'<h3>Click step {esc(key)}</h3><p>{esc(note)}</p>' for key, note in sorted(s.get("stepNotes", {}).items(), key=lambda pair: int(pair[0])))
        sections.append(f'<section><p class="label">{index+1} · {minutes(elapsed)}–{minutes(elapsed+s["duration"])}</p><h2>{esc(s["title"] or "Untitled slide")}</h2><p>{esc(s["notes"])}</p><aside><strong>Do:</strong> {esc(s["cue"])}</aside>{steps}</section>')
        elapsed += s["duration"]
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'"><title>{esc(project['title'])} — speaker notes</title><style>body{{font:20px/1.7 system-ui,sans-serif;background:#f4f1e9;color:#263236;max-width:900px;margin:auto;padding:35px}}h1{{font-size:42px;line-height:1.1;font-weight:400}}h2{{font-size:31px;font-weight:400}}section{{border-top:1px solid #bcc6b9;padding:30px 0;break-before:page}}p,aside{{white-space:pre-wrap}}.label{{font-size:12px;color:#687967}}aside{{background:#e2e7dc;padding:20px}}@media print{{body{{background:white;padding:0;font-size:12pt}}}}</style></head><body><p class="label">conductMOS · READABLE SPEAKER NOTES</p><h1>{esc(project['title'])}</h1>{''.join(sections)}</body></html>'''


DECK, EXT = "deck.json", {"png": "png", "jpeg": "jpg", "webp": "webp", "gif": "gif"}
KINDS = {"png": "png", "jpg": "jpeg", "jpeg": "jpeg", "webp": "webp", "gif": "gif"}   # file ending -> kind of picture
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{n}" for n in range(1, 10)), *(f"LPT{n}" for n in range(1, 10))}   # names Windows keeps for itself
JUNK = ("thumbs.db", "desktop.ini")   # files a computer adds to a folder by itself, like those whose name starts with a dot


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def split_project(p: dict, folder: Path) -> None:
    """Write a project as a folder: deck.json, one file for each slide, one file for each picture."""
    require(not folder.exists() or (folder.is_dir() and not any(folder.iterdir())), f"{folder} is not empty; choose a new folder")
    was_there = folder.exists()
    try:
        (folder / "slides").mkdir(parents=True, exist_ok=True)
        (folder / "assets").mkdir(exist_ok=True)
        width, slides, assets = max(2, len(str(len(p["slides"])))), [], {}
        for number, slide in enumerate(p["slides"], 1):
            slides.append(f"{number:0{width}}-{slide['id']}.json")
            write_json(folder / "slides" / slides[-1], slide)
        for key, data in p["assets"].items():
            kind, encoded = re.fullmatch(r"data:image/(png|jpeg|webp|gif);base64,(.*)", data).groups()
            raw = base64.b64decode(encoded)
            exact = base64.b64encode(raw).decode() == encoded      # otherwise keep the text itself, so nothing changes on the way back
            stem = "asset-" + key if key.upper() in RESERVED else key
            name, n = f"{stem}.{EXT[kind] if exact else 'dataurl'}", 1
            while name.lower() in {v.lower() for v in assets.values()}:   # two names that differ only by case are one file on Windows
                n += 1
                name = f"{stem}-{n}.{EXT[kind] if exact else 'dataurl'}"
            assets[key] = name
            if exact:
                (folder / "assets" / name).write_bytes(raw)
            else:
                (folder / "assets" / name).write_text(data, encoding="utf-8", newline="\n")
        write_json(folder / DECK, {k: slides if k == "slides" else assets if k == "assets" else v for k, v in p.items()})
        # read it back: a folder that would not give the same project again is not kept
        require(json.dumps(join_folder(folder), ensure_ascii=False) == json.dumps(p, ensure_ascii=False),
                "The folder did not come back the same as the project, so it was not kept")
    except BaseException:
        if was_there:
            for sub in ("slides", "assets"):
                shutil.rmtree(folder / sub, ignore_errors=True)
            (folder / DECK).unlink(missing_ok=True)
        else:
            shutil.rmtree(folder, ignore_errors=True)
        raise


def join_folder(folder: Path) -> dict:
    """Read a folder back into one project. The folder must hold exactly the files deck.json names."""
    require((folder / DECK).is_file(), f"{folder} is not a conductMOS folder: {DECK} is missing")
    deck = json.loads((folder / DECK).read_text(encoding="utf-8"))
    require(isinstance(deck, dict) and isinstance(deck.get("slides"), list) and isinstance(deck.get("assets"), dict),
            f"{DECK} must list the slides and the pictures")

    def files(sub: str, named: list) -> None:
        for name in named:
            require(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,120}", name) is not None, f"{DECK} names a file that is not a plain file name")
            require(named.count(name) == 1, f"{DECK} names {sub}/{name} twice")
            require(not (folder / sub / name).is_symlink(), f"{sub}/{name} is a link to a file elsewhere; the folder must hold the file itself")
            require((folder / sub / name).is_file(), f"{sub}/{name} is named in {DECK} but is missing")
        for found in sorted(f.name for f in (folder / sub).iterdir()) if (folder / sub).is_dir() else []:
            if found.startswith(".") or found.lower() in JUNK:
                continue
            require(found in named, f"{sub}/{found} is not named in {DECK}; add it there or remove the file")

    files("slides", deck["slides"])
    files("assets", list(deck["assets"].values()))
    slides, assets = [], {}
    for name in deck["slides"]:
        try:
            slides.append(json.loads((folder / "slides" / name).read_text(encoding="utf-8")))
        except ValueError as exc:
            raise ValueError(f"slides/{name} is not valid JSON: {exc}") from exc
    for key, name in deck["assets"].items():
        ext = name.rsplit(".", 1)[-1].lower()
        if ext == "dataurl":
            assets[key] = (folder / "assets" / name).read_text(encoding="utf-8").strip()
        else:
            require(ext in KINDS, f"assets/{name} must end in .png, .jpg, .jpeg, .webp or .gif")
            assets[key] = f"data:image/{KINDS[ext]};base64," + base64.b64encode((folder / "assets" / name).read_bytes()).decode()
    return {k: slides if k == "slides" else assets if k == "assets" else v for k, v in deck.items()}


def load_project(path: Path) -> object:
    """A project file, or a folder made by split."""
    if path.is_dir():
        return join_folder(path)
    require(path.stat().st_size <= MAX_BYTES, "Project file must be at most 20 MB")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "build", "qa", "split", "join"))
    parser.add_argument("project", type=Path, nargs="?")
    parser.add_argument("--out", type=Path, help="build: the presentation HTML to write; join: the project file to write")
    parser.add_argument("--dir", type=Path, help="split: the new folder to write, one file for each slide")
    parser.add_argument("--notes", type=Path, help="Optional separate readable notes HTML output")
    parser.add_argument("--minutes", type=float, help="Require timings to total this many minutes")
    parser.add_argument("--report", type=Path, help="qa: write the full report here as JSON")
    parser.add_argument("--shots", type=Path, help="qa: save a still of every slide and step in this folder")
    parser.add_argument("--allow", type=Path, help="qa: a JSON file of deliberate exceptions, finding -> reason")
    parser.add_argument("--browser", type=Path, help="qa: the Chrome, Edge or Chromium to use instead of looking for one")
    parser.add_argument("--selftest", action="store_true", help="qa: plant known faults and require that each is found")
    args = parser.parse_args()
    try:
        if args.command == "qa" and args.selftest:
            p = None
        else:
            require(args.project is not None, "Name the project file or folder")
            p = validate_project(load_project(args.project), args.minutes)
        if args.command in ("split", "join"):
            if args.command == "split":
                require(args.dir is not None, "Split needs --dir new-folder")
                split_project(p, args.dir)
            else:
                require(args.project.is_dir(), "Join needs a folder made by split")
                require(args.out is not None and args.out.suffix.lower() == ".json", "Join needs --out Your-talk.conductmos.json")
                require(not args.out.exists(), f"{args.out} already exists; choose a new name")
                write_json(args.out, p)
            print(json.dumps({"result": "PASS", "scope": "The data check passed; one file for each slide and each picture" if args.command == "split"
                              else "The data check passed; the folder holds exactly the files its deck.json names",
                              "slides": len(p["slides"]), "output": str(args.dir if args.command == "split" else args.out)}))
            return
        if args.command == "qa":
            sys.path.insert(0, str(ROOT))
            try:
                import conductmos_qa
            except ImportError:
                print(json.dumps({"result": "NOT_RUN", "scope": "Nothing was checked as drawn",
                                  "missing": "conductmos_qa.py must lie beside conductmos.py; the rendered check is in that file"}))
                raise SystemExit(2) from None
            raise SystemExit(conductmos_qa.run(p, args, player_html))
        if args.command == "build":
            require(args.out is not None and args.out.suffix.lower() == ".html", "Build needs --out Your-talk.html")
            require(args.out.resolve() != args.project.resolve(), "Output must not overwrite the editable project")
            if args.notes:
                require(args.notes.suffix.lower() == ".html" and args.notes.resolve() != args.out.resolve(), "Notes need a separate .html output path")
            args.out.write_text(player_html(p), encoding="utf-8", newline="\n")
            if args.notes:
                args.notes.write_text(notes_html(p), encoding="utf-8", newline="\n")
        print(json.dumps({"result": "PASS", "scope": "Project structure and bounds; not a browser or human review",
                          "slides": len(p["slides"]), "seconds": sum(s["duration"] for s in p["slides"]),
                          "output": str(args.out) if args.command == "build" else None}))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(1, f"conductMOS: {exc}\n")


if __name__ == "__main__":
    main()
