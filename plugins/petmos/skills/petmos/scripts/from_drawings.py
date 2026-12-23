"""Turn finished drawings into a looping animation: remove a flat background, line the poses up, build the files.

One picture with the poses in a row (--poses N), or one picture per pose, all the same size. Pixels are
kept or made transparent; nothing is redrawn. The result is a DRAFT until someone has watched it.
"""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageColor, ImageDraw


def sibling(name):
    spec = importlib.util.spec_from_file_location('petmos_' + name, Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


q = sibling('queue')
MAX_PIXELS = 16 * 1024 * 1024
MARGIN = 8


def close_to(image, colour, tolerance):
    """L mask: 255 where every channel is within `tolerance` of `colour`."""
    bands = ImageChops.difference(image.convert('RGB'), Image.new('RGB', image.size, colour)).split()
    worst = ImageChops.lighter(ImageChops.lighter(bands[0], bands[1]), bands[2])
    return worst.point(lambda v: 255 if v <= tolerance else 0)


def border(image):
    w, h = image.size
    strips = [image.crop(box) for box in ((0, 0, w, 1), (0, h - 1, w, h), (0, 0, 1, h), (w - 1, 0, w, h))]
    return [tuple(raw[i:i + 4]) for raw in (s.tobytes() for s in strips) for i in range(0, len(raw), 4)]


def cut_out(path, background, tolerance, holes):
    """Return the drawing as RGBA and a note on what was done to its background."""
    q.require(path.is_file() and not path.is_symlink(), f'No such picture: {path}')
    with Image.open(path) as opened:
        q.require(getattr(opened, 'n_frames', 1) == 1, f'{path.name} is already animated; give still pictures')
        q.require(opened.width * opened.height <= MAX_PIXELS, f'{path.name} is larger than 16 megapixels; make it smaller first')
        image = opened.convert('RGBA')
    if background == 'keep' or (background == 'auto' and image.getchannel('A').getextrema()[0] == 0):
        q.require(image.getchannel('A').getextrema()[0] == 0, f'{path.name} has no transparent pixels to keep')
        return image, {'source': path.name, 'background': 'already transparent'}
    edge = [pixel[:3] for pixel in border(image)]
    if background == 'auto':
        colour = max(set(edge), key=edge.count)
    else:
        colour = ImageColor.getrgb(background)[:3]
    near = sum(all(abs(a - b) <= tolerance for a, b in zip(pixel, colour)) for pixel in edge)
    q.require(near >= 0.95 * len(edge),
              f'{path.name}: the background is not one flat colour ({near * 100 // len(edge)} % of the edge matches). '
              'Use a picture with a flat or transparent background, or give --background and a higher --tolerance')
    same = close_to(image, colour, tolerance)
    # A one-pixel frame joins all outside background, so one fill reaches it and stops at the drawing.
    framed = Image.new('L', (image.width + 2, image.height + 2), 255)
    framed.paste(same, (1, 1))
    ImageDraw.floodfill(framed, (0, 0), 128)
    outside = framed.crop((1, 1, image.width + 1, image.height + 1)).point(lambda v: 255 if v == 128 else 0)
    enclosed = same.histogram()[255] - outside.histogram()[255]
    gone = same if holes else outside
    image.putalpha(ImageChops.multiply(image.getchannel('A'), ImageChops.invert(gone)))
    return image, {'source': path.name, 'background': '#%02x%02x%02x' % colour,
                   'enclosed_background_pixels': enclosed, 'enclosed_removed': bool(holes)}


def split_row(image, poses):
    """Cut a row into poses at the empty columns. Rows are kept, so a jump stays a jump."""
    columns, _ = image.getchannel('A').getprojection()
    islands, start = [], None
    for x, filled in enumerate([*columns, 0]):
        if filled and start is None:
            start = x
        elif not filled and start is not None:
            islands.append((start, x))
            start = None
    q.require(len(islands) == poses, f'Found {len(islands)} separate figures in the row, not {poses}. '
              'The figures must not touch or overlap sideways, and loose specks count as figures')
    width = max(b - a for a, b in islands)
    cells = []
    for a, b in islands:
        cell = Image.new('RGBA', (width, image.height), (0, 0, 0, 0))
        cell.paste(image.crop((a, 0, b, image.height)), ((width - (b - a)) // 2, 0))
        cells.append(cell)
    return cells


def build(sources, output, *, poses=None, name='animation', timing=(120,), background='auto', tolerance=48,
          holes=False, loop=True):
    output = Path(output)
    q.require(not output.exists() and not output.is_symlink(), 'The output folder exists; choose a new one')
    q.require(bool(q.ID.fullmatch(name)), 'Use a short name with small letters, digits and hyphens')
    q.require(type(tolerance) is int and 0 <= tolerance <= 128, 'Tolerance is 0 to 128')
    cut = [cut_out(Path(s), background, tolerance, holes) for s in sources]
    if len(cut) == 1:
        q.require(type(poses) is int and 2 <= poses <= 64, 'Give --poses with the number of figures in the row')
        cells = split_row(cut[0][0], poses)
    else:
        q.require(poses in (None, len(cut)), f'--poses says {poses}, but {len(cut)} pictures were given')
        cells = [image for image, _ in cut]
        q.require(len({c.size for c in cells}) == 1, 'Separate pictures must all have the same size, so the poses line up')
    boxes = [c.getchannel('A').getbbox() for c in cells]
    q.require(all(boxes), 'One of the poses is empty after the background was removed')
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    canvas = [x1 - x0 + 2 * MARGIN, y1 - y0 + 2 * MARGIN]
    ground = canvas[1] - MARGIN - 1
    times = list(timing) * len(cells) if len(timing) == 1 else list(timing)
    q.require(len(times) == len(cells), f'Give one time for all poses or {len(cells)} times')

    output.mkdir(parents=True)
    paths = []
    for i, cell in enumerate(cells, 1):
        frame = Image.new('RGBA', tuple(canvas), (0, 0, 0, 0))
        frame.paste(cell.crop((x0, y0, x1, y1)), (MARGIN, MARGIN))
        path = output / 'source-frames' / f'frame_{i:03d}.png'
        path.parent.mkdir(exist_ok=True)
        frame.save(path)
        paths.append(path.relative_to(output).as_posix())
    lift = [y1 - b[3] for b in boxes]
    character = {
        'schema_version': 1, 'character_id': name, 'display_name': name,
        'geometry': {'canvas': canvas, 'pivot': [canvas[0] // 2, ground + 1], 'alpha_mode': 'straight',
                     'alpha_threshold': 0, 'ground_y': ground, 'airborne_lift_max': max(lift)},
        'states': [{'id': name, 'frames': paths, 'timing_ms': times, 'loop': loop,
                    'airborne_indices': [i for i, v in enumerate(lift) if v]}]}
    (output / 'character.json').write_text(json.dumps(character, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    bundle = sibling('bundle')
    preview = bundle.make_preview(output, 'character.json', 'frames-v1', output / 'draft')
    files = [(p.relative_to(output / 'draft').as_posix(), p.read_bytes())
             for p in sorted((output / 'draft').rglob('*')) if p.is_file()]
    archive = bundle.zip_new(output / f'{name}-DRAFT.zip', files)
    return {'status': 'DRAFT', 'geometry_ok': preview['geometry_ok'], 'poses': len(cells), 'canvas': canvas,
            'lift_px': lift, 'pictures': [note for _, note in cut],
            'animation': None if preview['animated_png_skipped_too_large'] else str(output / 'draft' / f'animation-{name}.png'),
            'preview': str(output / 'draft' / 'preview.html'), 'zip': archive['path'],
            'visual_review': 'NOT_RUN'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pictures', nargs='+', type=Path)
    p.add_argument('--output', type=Path, required=True, help='a new folder')
    p.add_argument('--poses', type=int, help='number of figures, when one picture holds them in a row')
    p.add_argument('--name', default='animation')
    p.add_argument('--timing', default='120', help='milliseconds per pose: one number, or one per pose with commas')
    p.add_argument('--background', default='auto', help='auto, keep (already transparent), or a colour such as #00ff00')
    p.add_argument('--tolerance', type=int, default=48)
    p.add_argument('--holes', action='store_true', help='also remove background colour that the drawing encloses')
    p.add_argument('--once', action='store_true', help='play once instead of looping')
    a = p.parse_args()
    try:
        times = [int(t) for t in a.timing.split(',')]
        result = build(a.pictures, a.output, poses=a.poses, name=a.name, timing=times, background=a.background,
                       tolerance=a.tolerance, holes=a.holes, loop=not a.once)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, TypeError) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
