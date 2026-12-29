"""No rack stands in another one, at any stage that shows the inside of Building 1. Needs Chrome and playwright, else skipped:  python -m unittest tests.test_racks

A pod of 24 racks exists twice in the scene: in the main set, and as a set of its own that two people push in, one by one, in the close-up. Only one of the two may be drawn."""
import functools, http.server, pathlib, threading, unittest

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
DOCS = pathlib.Path(__file__).resolve().parent.parent / "docs"

# Every rack that is really drawn at the moment t, as a box or as an exact part: how many, and how many of them share their place with another one.
RACKS = """t => { renderAt(t); const sets = [], add = (o, L) => { const a = o.instanceMatrix.array; for (let i = 0; i < o.count; i++) { const k = 16 * i; if (Math.hypot(a[k], a[k + 1], a[k + 2]) > 0.5) L.push([a[k + 12], a[k + 14]].map(v => v.toFixed(1)).join()); } return L; };
  const all = []; FILM.stage.scene.traverse(o => { if (o.isInstancedMesh) all.push(o); }); const main = all.find(o => o.instanceMatrix.count === 4608), drawn = o => { if (!o.count || !(o.layers.mask & 1)) return false; for (; o; o = o.parent) if (!o.visible) return false; return true; };
  const boxes = [], exact = {}; all.filter(drawn).forEach(o => { if (o.geometry === main.geometry && o.material === main.material) add(o, boxes); else if (o.name === "rack") add(o, exact[o.material.uuid + o.geometry.attributes.position.count] ||= []); });
  const L = boxes.concat(Object.values(exact)[0] || []); return { racks: L.length, exact: L.length - boxes.length, twice: L.length - new Set(L).size }; }"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


@unittest.skipUnless(sync_playwright, "needs playwright")
class Racks(unittest.TestCase):
    def test_every_rack_is_drawn_once(self):
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(DOCS))); threading.Thread(target=srv.serve_forever, daemon=True).start(); self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown)
        with sync_playwright() as p:
            try: b = p.chromium.launch(channel="chrome", headless=True, args=["--enable-gpu", "--ignore-gpu-blocklist"])
            except Exception as e: self.skipTest("no Chrome: " + str(e).splitlines()[0])
            q = b.new_page(viewport={"width": 640, "height": 400}); q.route(lambda u: not u.startswith("http://127.0.0.1"), lambda r: r.abort())
            q.goto(f"http://127.0.0.1:{srv.server_port}/"); q.wait_for_function("window.FILM_READY && !document.getElementById('load')", timeout=120000)
            starts = q.evaluate("Object.fromEntries(FILM.steps.map((s, k) => [s.id, [FILM.starts[k], s.seconds]]))"); got = {}
            for stage in ("halls", "walk", "heat", "money"):                                # halls: at its end the close-up, all 24 racks are in
                a, long = starts[stage]; got[stage] = q.evaluate(RACKS, a + long - 0.3)
            b.close()
        for stage, r in got.items():
            with self.subTest(stage=stage, **r): self.assertEqual((r["racks"], r["twice"]), (4608, 0)); self.assertGreater(r["exact"] if stage == "halls" else 1, 0)


if __name__ == "__main__":
    unittest.main()
