"""Makes the machine models of the page lighter without a change to the eye. build_site.py calls it for every build; a second run changes nothing.

python tools/slim_models.py docs

The models come with 32-bit numbers whose last digits are noise: gzip cannot pack noise. What is done, in every models/*.glb.gz that is not eq_* (those are packed that way already):
  points      rounded to at most 1/130,000 of the size of the model: 0.07 mm on a machine of 9 m
  normals     and tangents to 1/1024, that is 0.06 degrees
  textures    their coordinates to 1/16,384 of the picture, a sixteenth of a pixel; a set of coordinates that no material reads goes
  PNG         becomes lossless WebP: the same pixels
Nothing else is touched: no triangle, part, name or JPEG picture. The format stays plain glTF, the page reads it as before."""
import gzip, io, json, math, pathlib, struct, sys
import numpy as np
from PIL import Image

PARTS, NORMAL, TEXEL, NOTE = 1 << 16, 1 / 1024, 1 / 16384, "rounded by tools/slim_models.py"
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}; SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}


def read(data):
    n = struct.unpack("<I", data[12:16])[0]; return json.loads(data[20:20 + n]), data[28 + n:]


def write(J, B):
    j = json.dumps(J, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); j += b" " * (-len(j) % 4); B += b"\0" * (-len(B) % 4)
    return struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(B), 0x004E4942) + B


def coordinates_read(node, found):
    """The numbers of the coordinate sets that a material reads."""
    if isinstance(node, dict):
        if isinstance(node.get("index"), int): found.add(node.get("extensions", {}).get("KHR_texture_transform", {}).get("texCoord", node.get("texCoord", 0)))
        for v in node.values(): coordinates_read(v, found)
    elif isinstance(node, list):
        for v in node: coordinates_read(v, found)
    return found


def slim(data):
    """A GLB in, a GLB out."""
    J, B = read(data)
    if J["asset"].get("extras") == NOTE: return data
    V, A, step, unread = J["bufferViews"], J["accessors"], {}, set()
    own = lambda i: V[A[i]["bufferView"]].get("byteStride") in (None, WIDE[A[i]["type"]] * SIZE[A[i]["componentType"]]) and "sparse" not in A[i]
    for m in J["meshes"]:
        box = [A[p["attributes"]["POSITION"]] for p in m["primitives"]]; size = max(max(a["max"][k] for a in box) - min(a["min"][k] for a in box) for k in range(3))
        for p in m["primitives"]:
            read_ = coordinates_read(J["materials"][p["material"]], set()) if "material" in p else set()
            for name, i in list(p["attributes"].items()):
                if A[i]["componentType"] != 5126 or not own(i): continue
                kind = name.split("_")[0]
                if kind == "POSITION": s = 2.0 ** math.floor(math.log2(max(size, 1e-9) / PARTS))
                elif kind in ("NORMAL", "TANGENT"): s = NORMAL
                elif kind == "TEXCOORD":
                    s = TEXEL
                    if int(name[9:]) not in read_ and name != "TEXCOORD_0": del p["attributes"][name]; continue      # the page may lay a picture of its own on set 0
                else: continue
                step[i] = min(s, step.get(i, s))
    new, views, where, made = bytearray(), [], {}, {}

    def put(raw, like):
        new.extend(b"\0" * (-len(new) % 4)); v = {k: q for k, q in like.items() if k not in ("byteOffset", "byteLength", "byteStride")}; v.update(buffer=0, byteOffset=len(new), byteLength=len(raw)); new.extend(raw); views.append(v); return len(views) - 1
    used = {i for m in J["meshes"] for p in m["primitives"] for i in [*p["attributes"].values(), p.get("indices")] if i is not None} | {i for a in J.get("animations", []) for s in a["samplers"] for i in (s["input"], s["output"])} | {s["inverseBindMatrices"] for s in J.get("skins", []) if "inverseBindMatrices" in s}
    whole = {A[i]["bufferView"] for i in used if not own(i) or "bufferView" not in A[i]}
    renumber, accessors = {}, []
    for i in sorted(used):
        a = A[i] = dict(A[i]); v = V[a["bufferView"]]; o = v.get("byteOffset", 0)
        if a["bufferView"] in whole:                                      # several kinds of numbers mixed in one block: it stays as it is
            if a["bufferView"] not in where: where[a["bufferView"]] = put(B[o:o + v["byteLength"]], v); views[-1].update({k: v[k] for k in ("byteStride",) if k in v})
            a["bufferView"] = where[a["bufferView"]]
        else:
            o += a.get("byteOffset", 0); raw = B[o:o + a["count"] * WIDE[a["type"]] * SIZE[a["componentType"]]]
            if i in step:
                q = np.frombuffer(raw, "<f4").reshape(a["count"], -1).astype(float); w = q[:, 3:].copy(); q = np.round(q / step[i]) * step[i] + 0.0
                if a["type"] == "VEC4": q[:, 3:] = w                       # which way a tangent turns
                q = q.astype("<f4"); raw = q.tobytes()
                if "min" in a: a["min"], a["max"] = [float(x) for x in q.min(0)], [float(x) for x in q.max(0)]
            key = (raw, v.get("target")); made.setdefault(key, None)
            if made[key] is None: made[key] = put(raw, v)
            a.pop("byteOffset", None); a["bufferView"] = made[key]
        renumber[i] = len(accessors); accessors.append(a)
    for m in J["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: renumber[i] for k, i in p["attributes"].items()}
            if "indices" in p: p["indices"] = renumber[p["indices"]]
    for a in J.get("animations", []):
        for s in a["samplers"]: s["input"], s["output"] = renumber[s["input"]], renumber[s["output"]]
    for s in J.get("skins", []):
        if "inverseBindMatrices" in s: s["inverseBindMatrices"] = renumber[s["inverseBindMatrices"]]
    for im in J.get("images", []):
        v = V[im["bufferView"]]; o = v.get("byteOffset", 0); raw = B[o:o + v["byteLength"]]
        if raw[:4] == b"\x89PNG":
            I = Image.open(io.BytesIO(raw)); f = io.BytesIO()
            if I.mode in ("RGB", "RGBA") and not {"gamma", "icc_profile", "srgb"} & set(I.info):
                I.save(f, "WEBP", lossless=True, quality=100, method=6, exact=True); assert np.array_equal(np.array(Image.open(io.BytesIO(f.getvalue())).convert(I.mode)), np.array(I))
                if len(f.getvalue()) < len(raw): raw, im["mimeType"] = f.getvalue(), "image/webp"
        im["bufferView"] = put(raw, v)
    J["accessors"], J["bufferViews"], J["buffers"], J["asset"]["extras"] = accessors, views, [{"byteLength": len(new) + -len(new) % 4}], NOTE
    return write(J, bytes(new))


def apply(out):
    was = now = 0
    for f in sorted((pathlib.Path(out) / "models").glob("*.glb.gz")):
        if f.name.startswith("eq_"): continue
        old = f.read_bytes(); data = gzip.decompress(old); new = slim(data); was += len(old)
        if new != data: f.write_bytes(gzip.compress(new, 9, mtime=0))
        now += f.stat().st_size; print(f"{f.name[:-7]:10} {len(old) / 1e6:5.2f} -> {f.stat().st_size / 1e6:5.2f} MB")
    print("machine models", round(was / 1e6, 2), "->", round(now / 1e6, 2), "MB")


if __name__ == "__main__":
    apply(sys.argv[1])
