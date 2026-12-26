"""Puts the exact equipment into the page: the models (web/models/eq_*.glb) and the code that stands them in the scene (web/equipment.js).
build_site.py calls it for every build. On its own it updates a page that is already built; a second run replaces the first.

python tools/add_equipment.py docs"""
import gzip, hashlib, json, pathlib, re, sys
WEB = pathlib.Path(__file__).resolve().parent.parent / "web"
A, B = "/* equipment: start */", "/* equipment: end */"
READY = "    S.onReady = start; K.loadModels(S, window.GLB, start);"          # the code goes before this line of the scene
CALL, CALLED = "started = true; K.createPlayer(S, film);", "started = true; attachEquipment(); K.createPlayer(S, film);"


def without(js):
    """The scene as it was before."""
    return re.sub(re.escape(A) + ".*?" + re.escape(B) + "\r?\n", "", js, flags=re.S).replace(CALLED, CALL)


def scene(js):
    """The scene with the code in it."""
    js = without(js); nl = "\r\n" if "\r\n" in js else "\n"; code = (A + "\n" + (WEB / "equipment.js").read_text(encoding="utf-8") + B + "\n").replace("\r\n", "\n").replace("\n", nl)
    for old, new in ((READY, code + READY), (CALL, CALLED)):
        assert js.count(old) == 1, f"the scene has {js.count(old)} places like {old!r}, one is needed"; js = js.replace(old, new)
    return js


def page(html, models, version):
    """The page that loads the models: their names, the total for the progress bar, a new version of scene.js for the browsers that keep the old one."""
    m = re.search(r"const names = (\[.*?\]), got = \{\}, total = (\d+);", html); assert m, "the loader of the page has changed"
    names = [n for n in json.loads(m.group(1)) if not n.startswith("eq_")] + sorted(f.name[:-7] for f in models.glob("eq_*.glb.gz")); total = sum((models / (n + ".glb.gz")).stat().st_size for n in names)
    html = html.replace(m.group(0), f"const names = {json.dumps(names)}, got = {{}}, total = {total};"); return re.sub(r'scene\.js\?v=[^"]*"', f'scene.js?v={version}"', html)


def apply(out):
    out = pathlib.Path(out); s, h = out / "scene.js", out / "index.html"; js = scene(s.read_bytes().decode("utf-8")).encode("utf-8"); size = 0      # bytes: the line ends of the page stay as they are
    for old in (out / "models").glob("eq_*.glb.gz"):
        old.unlink()
    for f in sorted((WEB / "models").glob("eq_*.glb")):
        z = gzip.compress(f.read_bytes(), 9, mtime=0); (out / "models" / (f.stem + ".glb.gz")).write_bytes(z); size += len(z)
    s.write_bytes(js); h.write_bytes(page(h.read_bytes().decode("utf-8"), out / "models", hashlib.sha1(js).hexdigest()[:8]).encode("utf-8"))
    print("equipment:", len(list((WEB / "models").glob("eq_*.glb"))), "models,", round(size / 1e6, 2), "MB; scene.js", round(len(js) / 1e6, 2), "MB")


if __name__ == "__main__":
    apply(sys.argv[1])
