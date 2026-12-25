"""Tests for skills/animos/scripts/photo-model/plate.py. Run: python plugins/animos/extras/verification/test_plate.py"""
import json, struct, subprocess, sys, tempfile, unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

TOOL = Path(__file__).parents[2] / "skills/animos/scripts/photo-model/plate.py"


def run(*args):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True)


def glb(path):
    raw = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", raw)
    n = struct.unpack_from("<I", raw, 12)[0]
    assert (magic, version, total) == (b"glTF", 2, len(raw))
    return json.loads(raw[20:20 + n]), raw[28 + n:]


class Plate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def plate(self, name="p.png", key=(0, 255, 0), boxes=((60, 60, 340, 180),), fill=(200, 60, 40)):
        im = Image.new("RGB", (400, 240), key); d = ImageDraw.Draw(im)
        for b in boxes:
            d.ellipse(b, fill=fill)
        im.save(self.d / name); return self.d / name

    def test_cut_measures_and_removes_the_background(self):
        for key in ((0, 255, 0), (0, 0, 255)):
            r = run("cut", self.plate(key=key), self.d / "c", "--force"); self.assertEqual(r.returncode, 0, r.stderr)
            a = np.asarray(Image.open(self.d / "c/p-1.png")); j = json.loads((self.d / "c/p-1.json").read_text())
            self.assertEqual(a.shape[2], 4)
            self.assertLessEqual(np.abs(a[..., :3].astype(int) - [200, 60, 40]).max(), 3)   # also under the see-through edge
            width = max(j["right"]) - min(v for v in j["left"] if v >= 0) + 1
            self.assertAlmostEqual(width, 281, delta=2)

    def test_reading_order_and_expect(self):
        p = self.plate(boxes=((220, 20, 380, 100), (20, 30, 180, 90), (100, 140, 300, 220)))
        self.assertEqual(run("cut", p, self.d / "c", "--expect", 3).returncode, 0)
        x = [json.loads((self.d / f"c/p-{i}.json").read_text())["box"][0] for i in (1, 2, 3)]
        self.assertLess(x[0], x[1]); self.assertGreater(x[2], x[0])
        r = run("cut", p, self.d / "e", "--expect", 2); self.assertNotEqual(r.returncode, 0); self.assertIn("Found 3", r.stderr)

    def test_bad_backgrounds_stop(self):
        self.assertIn("not flat green or blue", run("cut", self.plate(key=(255, 255, 255)), self.d / "c").stderr)
        self.assertIn("not one flat colour", run("cut", self.plate(boxes=((-50, 60, 340, 180),)), self.d / "c").stderr)

    def test_inflate_is_closed_round_and_faces_outward(self):
        run("cut", self.plate(), self.d / "c"); r = run("inflate", self.d / "c/p-1.png", self.d / "m.glb", "--depth", 1)
        self.assertEqual(r.returncode, 0, r.stderr)
        doc, blob = glb(self.d / "m.glb")

        def read(i):
            a = doc["accessors"][i]; v = doc["bufferViews"][a["bufferView"]]
            t, k = {5126: ("<f4", 3), 5125: ("<u4", 1)}[a["componentType"]]
            return np.frombuffer(blob, t, a["count"] * k, v["byteOffset"]).reshape(-1, k)
        volume = 0
        for p in doc["meshes"][0]["primitives"]:
            P, T = read(p["attributes"]["POSITION"]), read(p["indices"]).reshape(-1, 3)
            volume += np.einsum("ij,ij->i", P[T[:, 0]], np.cross(P[T[:, 1]], P[T[:, 2]])).sum() / 6
        # An ellipsoid 1 wide and 120/280 tall and deep has this volume; a positive sign means faces point outward.
        self.assertAlmostEqual(volume, 4 / 3 * np.pi * .5 * (60 / 280) ** 2, delta=.02)

    def test_flat_back_and_no_overwrite(self):
        run("cut", self.plate(), self.d / "c"); run("cut", self.plate("q.png", boxes=((150, 20, 250, 220),)), self.d / "c")
        a, b = self.d / "c/p-1.png", self.d / "m.glb"
        self.assertEqual(run("inflate", a, b, "--flat", "0,0,1,1").returncode, 0)
        z = max(x["max"][2] for x in glb(b)[0]["accessors"] if x["type"] == "VEC3" and "max" in x)
        self.assertLess(z, .03)
        self.assertIn("exists", run("inflate", a, b).stderr)
        other = run("inflate", a, self.d / "n.glb", "--back", self.d / "c/q-1.png")
        self.assertNotEqual(other.returncode, 0); self.assertIn("do not share", other.stderr)
        self.assertEqual(run("inflate", a, self.d / "n.glb", "--back", a).returncode, 0)

    def test_sheet(self):
        r = run("sheet", self.d / "s.jpg", f"Photo={self.plate()}", f"Model={self.plate('r.png')}", "--height", 240)
        self.assertEqual(r.returncode, 0, r.stderr)
        with Image.open(self.d / "s.jpg") as im:
            self.assertEqual(im.size, (808, 284))


if __name__ == "__main__":
    unittest.main()
