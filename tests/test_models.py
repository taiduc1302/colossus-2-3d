"""The machine models are rounded, not changed:  python -m unittest tests.test_models  (needs numpy and Pillow, as tools/slim_models.py does)"""
import gzip, io, pathlib, re, struct, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools"))
try:
    import numpy as np, slim_models
    from PIL import Image
except ImportError:
    slim_models = None


@unittest.skipUnless(slim_models, "needs numpy and Pillow")
class Models(unittest.TestCase):
    def test_a_model_keeps_its_shape_and_its_pixels(self):
        rnd = np.random.default_rng(1); P = (rnd.random((300, 3)) * [9, 3, 3]).astype("<f4"); N = rnd.normal(size=(300, 3)); N = (N / np.linalg.norm(N, axis=1, keepdims=True)).astype("<f4"); T = rnd.random((300, 2)).astype("<f4"); I = np.arange(300, dtype="<u2")
        f = io.BytesIO(); pic = Image.fromarray((rnd.random((16, 16, 4)) * 255).astype("u1"), "RGBA"); pic.save(f, "PNG"); blocks = [P.tobytes(), N.tobytes(), T.tobytes(), T.tobytes(), I.tobytes(), f.getvalue()]; B, views = b"", []
        for b in blocks: views.append({"buffer": 0, "byteOffset": len(B), "byteLength": len(b)}); B += b + b"\0" * (-len(b) % 4)
        acc = [{"bufferView": k, "componentType": 5126 if k < 4 else 5123, "count": 300, "type": t} for k, t in enumerate(("VEC3", "VEC3", "VEC2", "VEC2", "SCALAR"))]; acc[0].update(min=P.min(0).tolist(), max=P.max(0).tolist())
        J = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(B)}], "bufferViews": views, "accessors": acc, "images": [{"bufferView": 5, "mimeType": "image/png"}], "textures": [{"source": 0}],
             "materials": [{"name": "m", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2, "TEXCOORD_1": 3}, "indices": 4, "material": 0}]}]}
        new = slim_models.slim(slim_models.write(J, B)); j, b = slim_models.read(new); p = j["meshes"][0]["primitives"][0]
        def numbers(i, kind="<f4"): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(b[v["byteOffset"]:v["byteOffset"] + v["byteLength"]], kind).reshape(a["count"], -1)
        self.assertLess(np.abs(numbers(p["attributes"]["POSITION"]) - P).max(), 9 / 130000); self.assertLess(np.abs(numbers(p["attributes"]["NORMAL"]) - N).max(), 1 / 2000); self.assertLess(np.abs(numbers(p["attributes"]["TEXCOORD_0"]) - T).max(), 1 / 32000)
        self.assertEqual(numbers(p["indices"], "<u2").ravel().tolist(), I.tolist()); self.assertNotIn("TEXCOORD_1", p["attributes"])                   # no material reads the second set
        v = j["bufferViews"][j["images"][0]["bufferView"]]; self.assertTrue(np.array_equal(np.array(Image.open(io.BytesIO(b[v["byteOffset"]:v["byteOffset"] + v["byteLength"]])).convert("RGBA")), np.array(pic)))
        self.assertEqual(struct.unpack("<I", new[8:12])[0], len(new)); self.assertEqual(slim_models.slim(new), new)

    def test_every_machine_of_the_page_is_light_and_the_bar_knows_the_total(self):
        files = sorted((ROOT / "docs" / "models").glob("*.glb.gz")); self.assertGreater(len(files), 16)
        for f in files:
            if not f.name.startswith("eq_"): self.assertEqual(slim_models.read(gzip.decompress(f.read_bytes()))[0]["asset"].get("extras"), slim_models.NOTE, f.name)
        self.assertEqual(int(re.search(r"got = \{\}, total = (\d+);", (ROOT / "docs" / "index.html").read_text(encoding="utf-8")).group(1)), sum(f.stat().st_size for f in files))


if __name__ == "__main__":
    unittest.main()
