#!/usr/bin/env python3
"""Turn a photographic plate (one subject, flat green or blue background) into parts for a 3D model.

  plate.py cut plate.png out/                      cut out every subject, clean its edge, measure its outline
  plate.py inflate out/plate-1.png model.glb       rounded body with the plate as its surface, no Blender needed
  plate.py sheet compare.jpg Before=a.png Now=b.png Photo=c.jpg    the same view side by side

Needs Python 3.10+, numpy, scipy and Pillow. Existing files are not overwritten without --force.
See ../../references/lifelike.md.
"""
import argparse, io, json, struct, sys
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    from scipy import ndimage as nd
except ImportError as e:
    sys.exit(f"Missing package: {e.name}. Install numpy, scipy and Pillow in this Python first.")


def target(path, force):
    path = Path(path)
    if path.exists() and not force:
        sys.exit(f"{path} exists. Choose a new name or pass --force.")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def bleed(rgb, alpha):
    """Give edge and see-through pixels the colour of the nearest solid one, so no background shows in the rim.
    Wide see-through parts, such as fins, keep their own colour."""
    solid = nd.binary_erosion(alpha > .97, iterations=2)
    if not solid.any():
        solid = alpha >= alpha.max()
    d, i = nd.distance_transform_edt(~solid, return_indices=True)
    swap = (alpha < .35) | (d <= 4)
    return np.where(swap[..., None], rgb[i[0], i[1]], rgb)


def cut(a):
    im = np.asarray(Image.open(a.plate).convert("RGB")).astype(np.float32) / 255
    h, w = im.shape[:2]
    m = max(2, min(h, w) // 100)
    border = np.concatenate([im[:m].reshape(-1, 3), im[-m:].reshape(-1, 3), im[:, :m].reshape(-1, 3), im[:, -m:].reshape(-1, 3)])
    key = np.median(border, 0)
    k = int(key.argmax())
    others = [c for c in range(3) if c != k]
    full = float(key[k] - key[others].max())
    if k == 0 or full < .5:
        sys.exit(f"The background is not flat green or blue (border colour {np.round(key * 255).astype(int).tolist()}).")
    spread = np.abs(border - key).max(1)
    if (spread > .12).mean() > .02:
        sys.exit("The border is not one flat colour: the subject touches the edge, or the background has a gradient or shadow. Make the plate again.")
    # How much of the background shines through each pixel, and the subject's own colour without it.
    over = im[..., k] - im[..., others].max(-1)
    alpha = 1 - np.clip((over - .08) / (full * .92 - .08), 0, 1)
    rgb = np.clip((im - (1 - alpha[..., None]) * key) / np.maximum(alpha[..., None], .15), 0, 1)
    cap = rgb[..., others].max(-1) * (.8 + .2 * alpha)
    rgb[..., k] = np.where(alpha < .995, np.minimum(rgb[..., k], cap), rgb[..., k])
    lab, n = nd.label(nd.binary_dilation(alpha > .2, iterations=3))
    size = nd.sum(alpha > .2, lab, range(1, n + 1)) if n else []
    keep = [i + 1 for i in np.argsort(size)[::-1] if size[i] > .002 * h * w and size[i] > .05 * max(size)]
    if not keep:
        sys.exit("No subject found on the plate.")
    box = nd.find_objects(lab)
    if a.expect and len(keep) != a.expect:
        sys.exit(f"Found {len(keep)} subjects, expected {a.expect}. Subjects may touch each other.")
    row = max(box[i - 1][0].stop - box[i - 1][0].start for i in keep) / 2   # reading order: rows, then left to right
    mid = lambda i: (box[i - 1][0].start + box[i - 1][0].stop) / 2
    keep.sort(key=mid)
    rows, last = {}, None
    for i in keep:
        if last is None or mid(i) - last > row:
            last = mid(i)
        rows[i] = last
    keep.sort(key=lambda i: (rows[i], box[i - 1][1].start))
    for number, i in enumerate(keep, 1):
        ys, xs = box[i - 1]
        al = alpha[ys, xs] * (lab[ys, xs] == i)
        out = target(Path(a.out) / f"{Path(a.plate).stem}-{number}.png", a.force)
        rgba = np.dstack([bleed(rgb[ys, xs], al), al])
        Image.fromarray((rgba * 255 + .5).astype(np.uint8), "RGBA").save(out)
        on = al > .5
        first = lambda q, axis: np.where(q.any(axis), q.argmax(axis), -1)
        end = lambda q, axis: np.where(q.any(axis), q.shape[axis] - 1 - np.flip(q, axis).argmax(axis), -1)
        outline = dict(plate=Path(a.plate).name, box=[xs.start, ys.start, xs.stop, ys.stop], size=[on.shape[1], on.shape[0]],
                       top=first(on, 0).tolist(), bottom=end(on, 0).tolist(), left=first(on, 1).tolist(), right=end(on, 1).tolist())
        target(out.with_suffix(".json"), a.force).write_text(json.dumps(outline))
        both = on & on[:, ::-1]
        print(f"{out}  {on.shape[1]}x{on.shape[0]} px, see-through {((al > .05) & (al < .95)).sum() / max(1, (al > .05).sum()):.0%}, "
              f"left/right symmetry {both.sum() / max(1, (on | on[:, ::-1]).sum()):.2f}")


def load_cut(path, width):
    im = Image.open(path)
    if im.mode != "RGBA":
        sys.exit(f"{path} has no transparency. Run 'cut' first.")
    if im.width > width:
        im = im.resize((width, max(1, round(im.height * width / im.width))), Image.LANCZOS)   # colours are already bled
    return im


def inflate(a):
    front = load_cut(a.cut, a.texture)
    w, h = front.size
    images = [front]
    if a.back:
        back = load_cut(a.back, a.texture)
        ratio = (back.width / back.height) / (w / h)
        back = back.resize((w, h), Image.LANCZOS)
        p, q = np.asarray(front)[..., 3] > 127, np.asarray(back)[..., 3] > 127
        same = (p & q).sum() / (p | q).sum()
        print(f"outline shared by the two plates: {same:.2f}")
        if same < .9 or not .95 < ratio < 1.05:
            sys.exit("The two plates do not share an outline. Make the second plate from the first and ask for the same outline.")
        images.append(back)
    al = np.minimum.reduce([np.asarray(i)[..., 3] for i in images]).astype(np.float32) / 255
    pad = 4
    on = np.pad(al > .6, pad)
    d = nd.distance_transform_edt(on)
    core = nd.distance_transform_edt(d <= a.thin * d.max()) <= a.thin * d.max()   # what is left when thin parts are taken away
    core &= on
    dist = nd.distance_transform_edt(core)
    # Radius of the widest circle that covers each pixel: a narrow snout or tail gets a round section of its own size.
    radius = np.zeros_like(dist)
    for r in np.linspace(1, dist.max(), 40):
        radius[nd.distance_transform_edt(dist < r) < r] = r
    radius = np.maximum(nd.gaussian_filter(radius, w * .015), dist) * a.round
    z = np.sqrt(np.clip(radius ** 2 - np.clip(radius - dist, 0, None) ** 2, 0, None)) * core
    for x0, y0, x1, y1 in a.flat or []:
        keep = np.ones((h + 2 * pad, w + 2 * pad))
        keep[pad + int(y0 * h):pad + int(np.ceil(y1 * h)), pad + int(x0 * w):pad + int(np.ceil(x1 * w))] = .1
        z *= nd.gaussian_filter(keep, w * .02)
    z = nd.gaussian_filter(z, max(1, w * .004))[pad:-pad, pad:-pad] * a.depth
    # Close the rim one grid cell inside the opaque part, so the two halves meet under solid colour and no gap shows.
    cell = w / a.grid
    z *= np.clip(nd.distance_transform_edt(np.pad(al > .9, 1))[1:-1, 1:-1] / cell - 1, 0, 1)
    nx, ny = a.grid, max(2, round(a.grid * h / w))
    xs, ys = np.linspace(0, w - 1, nx + 1), np.linspace(0, h - 1, ny + 1)
    X, Y = np.meshgrid(xs, ys)
    zz = nd.map_coordinates(z, [Y, X], order=1)
    s = a.size / w
    gy, gx = np.gradient(zz, ys, xs)
    N = np.dstack([-gx, gy, np.ones_like(zz)])
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    P = np.dstack([(X - (w - 1) / 2) * s, ((h - 1) / 2 - Y) * s, zz * s])
    uv = np.dstack([(X + .5) / w, (Y + .5) / h]).reshape(-1, 2).astype("<f4")
    cells = {"solid": [], "edge": []}
    for r in range(ny):
        for c in range(nx):
            q = al[int(ys[r]):int(np.ceil(ys[r + 1])) + 1, int(xs[c]):int(np.ceil(xs[c + 1])) + 1]
            if q.max() > .02:
                v = r * (nx + 1) + c
                cells["solid" if q.min() > .95 else "edge"].append((v, v + nx + 1, v + nx + 2, v, v + nx + 2, v + 1))
    blob, views, acc, prims = bytearray(), [], [], []

    def add(data, target_=None):
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), **({"target": target_} if target_ else {})})
        blob.extend(data)
        return len(views) - 1

    def accessor(arr, kind, comp, tgt, **more):
        acc.append({"bufferView": add(arr.tobytes(), tgt), "componentType": comp, "count": len(arr), "type": kind, **more})
        return len(acc) - 1

    uvs = accessor(uv, "VEC2", 5126, 34962)
    materials, triangles = [], 0
    for side, sign in enumerate((1, -1)):
        p = (P * [1, 1, sign]).reshape(-1, 3).astype("<f4")
        n = (N * [1, 1, sign]).reshape(-1, 3).astype("<f4")
        attr = {"POSITION": accessor(p, "VEC3", 5126, 34962, min=p.min(0).tolist(), max=p.max(0).tolist()),
                "NORMAL": accessor(n, "VEC3", 5126, 34962), "TEXCOORD_0": uvs}
        for name, tri in cells.items():
            if not tri:
                continue
            idx = np.array(tri, "<u4").reshape(-1, 3)
            idx = (idx if sign > 0 else idx[:, ::-1]).copy().ravel()
            triangles += len(idx) // 3
            materials.append({"name": f"{'front' if sign > 0 else 'back'}-{name}", "alphaMode": "OPAQUE" if name == "solid" else "BLEND",
                              "pbrMetallicRoughness": {"baseColorTexture": {"index": min(side, len(images) - 1)}, "metallicFactor": 0, "roughnessFactor": a.roughness}})
            prims.append({"attributes": attr, "indices": accessor(idx, "SCALAR", 5125, 34963), "material": len(materials) - 1})
    pics = []
    for im in images:
        f = io.BytesIO()
        im.save(f, "PNG", optimize=True)
        pics.append({"bufferView": add(f.getvalue()), "mimeType": "image/png"})
    while len(blob) % 4:
        blob.append(0)
    doc = {"asset": {"version": "2.0", "generator": "aniMOS plate.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
           "nodes": [{"mesh": 0, "name": Path(a.cut).stem}], "meshes": [{"primitives": prims, "name": Path(a.cut).stem}], "materials": materials,
           "textures": [{"source": i, "sampler": 0} for i in range(len(pics))], "images": pics,
           "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}],
           "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    js = json.dumps(doc, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    data = struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob
    out = target(a.out, a.force)
    out.write_bytes(data)
    size = np.ptp(P.reshape(-1, 3), 0)
    print(f"{out}  {triangles} triangles, {len(data) / 1e6:.2f} MB, width {size[0]:.3f} height {size[1]:.3f} thickness {2 * P[..., 2].max():.3f}")


def sheet(a):
    pairs = [p.partition("=") for p in a.images]
    if any(not s for _, s, _ in pairs):
        sys.exit("Give every picture as Label=path.")
    pics = [(t, ImageOps.exif_transpose(Image.open(f)).convert("RGBA")) for t, _, f in pairs]
    H, bar = a.height, 44
    pics = [(t, i.resize((max(1, round(i.width * H / i.height)), H), Image.LANCZOS)) for t, i in pics]
    out = Image.new("RGB", (sum(i.width for _, i in pics) + 8 * (len(pics) - 1), H + bar), (18, 17, 18))
    d, x = ImageDraw.Draw(out), 0
    font = ImageFont.load_default(26)
    for t, i in pics:
        base = Image.new("RGBA", i.size, (128, 128, 128, 255))
        out.paste(Image.alpha_composite(base, i).convert("RGB"), (x, bar))
        d.text((x + 10, 6), t, font=font, fill=(240, 236, 228))
        x += i.width + 8
    out.save(target(a.out, a.force), quality=92)
    print(a.out, out.size)


def box(text):
    try:
        v = [float(n) for n in text.split(",")]
    except ValueError:
        v = []
    if len(v) != 4 or not (0 <= v[0] < v[2] <= 1 and 0 <= v[1] < v[3] <= 1):
        raise argparse.ArgumentTypeError("give X0,Y0,X1,Y1 between 0 and 1, for example 0,0,0.4,1")
    return v


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)
    c = sub.add_parser("cut"); c.set_defaults(run=cut)
    c.add_argument("plate"); c.add_argument("out"); c.add_argument("--expect", type=int, help="stop unless this many subjects are found")
    i = sub.add_parser("inflate"); i.set_defaults(run=inflate)
    i.add_argument("cut"); i.add_argument("out")
    i.add_argument("--back", help="cut plate of the opposite side, same outline seen through the subject")
    i.add_argument("--depth", type=float, default=.7, help="1 = as deep as it is tall, lower = flatter")
    i.add_argument("--round", type=float, default=1, help="lower gives a flatter middle and a rounder rim")
    i.add_argument("--thin", type=float, default=.3, help="parts thinner than this share of the body stay flat, such as fins")
    i.add_argument("--flat", type=box, action="append", metavar="X0,Y0,X1,Y1",
                   help="keep this part of the cut almost flat (0 to 1 from the upper left), such as a big tail fin or a wing; repeatable")
    i.add_argument("--grid", type=int, default=96); i.add_argument("--texture", type=int, default=1024)
    i.add_argument("--size", type=float, default=1, help="width in scene units"); i.add_argument("--roughness", type=float, default=.55)
    s = sub.add_parser("sheet"); s.set_defaults(run=sheet)
    s.add_argument("out"); s.add_argument("images", nargs="+", metavar="Label=path"); s.add_argument("--height", type=int, default=700)
    for p in (c, i, s):
        p.add_argument("--force", action="store_true")
    a = ap.parse_args()
    a.run(a)
