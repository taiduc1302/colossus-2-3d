"""Checks of the page's text, without a browser:  python -m unittest tests.test_links"""
import json, pathlib, re, shutil, subprocess, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE, FILM = "https://taiduc1302.github.io/lingang-3d/", "https://youtu.be/yH6Sb2yTNLs"
read = lambda name: (ROOT / name).read_text(encoding="utf-8")

# Runs the overlay's own script on a stand-in page of three stages and reports on which of them the card is switched on.
STAGES = """
const els = {}, timers = [];
const el = () => { const c = new Set(); return { textContent: "", onclick: null, appendChild() {}, querySelector: () => el(), addEventListener() {},
  classList: { add: k => c.add(k), remove: k => c.delete(k), contains: k => c.has(k), toggle: (k, on = !c.has(k)) => (on ? c.add(k) : c.delete(k), on) } }; };
const window = { FILM: { steps: [{ title: "a" }, { title: "b" }, { title: "c" }] }, FILM_READY: false };
const document = { getElementById: id => els[id] ||= el(), createElement: el, addEventListener() {} };
new Function("window", "document", "setInterval", "setTimeout", SCRIPT)(window, document, f => timers.push(f), () => 0);
const shown = k => { document.getElementById("number").textContent = String(k + 1).padStart(2, "0"); timers.forEach(f => f()); return document.getElementById("xo-ep2").classList.contains("on"); };
const loading = shown(2); window.FILM_READY = true;
console.log(JSON.stringify({ loading, stages: [0, 1, 2, 1].map(shown) }));
"""


class EpisodeTwo(unittest.TestCase):
    def test_page_and_readme_link_to_the_page_and_the_film(self):
        for name in ("README.md", "web/overlay.html", "docs/index.html"):
            for url in (PAGE, FILM): self.assertIn(url, read(name), name)

    def test_the_last_stage_announces_nothing_and_the_card_holds_both_links(self):
        scene = read("docs/scene.js")
        stage = re.search(r'\{ id: "next",.*?\}\]', scene).group(0) + re.search(r'next: \["C-001.*?\]', scene).group(0) + re.search(r'chap === "next"\) c = \{.*?\};', scene).group(0)
        self.assertNotRegex(stage, r"(?i)coming next|under the sea|next film|(title|big): \"next")
        card = re.search(r'<div id="xo-ep2">.*?</div>\n', read("docs/index.html"), re.S).group(0)
        self.assertIn(PAGE, card); self.assertIn(FILM, card)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_the_card_is_switched_on_at_the_last_stage_only(self):
        page = read("docs/index.html")
        self.assertRegex(page, r"#xo-ep2\{[^}]*display:none\}\n#xo-ep2\.on\{display:block\}")
        self.assertIn('$("number").textContent = String(k + 1).padStart(2, "0")', page)          # the stage number the script reads
        script = re.search(r'<script>\n(\(\(\) => \{\n  const \$ = id [^\n]*"xo-help".*?)</script>', page, re.S).group(1)
        r = subprocess.run(["node", "-"], input="const SCRIPT = " + json.dumps(script) + ";" + STAGES, capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {"loading": False, "stages": [False, False, True, False]})

    def test_the_published_page_holds_the_overlay_of_this_repository(self):
        o = dict(re.findall(r'"--(yt|article|repo)", default="([^"]+)"', read("tools/build_site.py")))
        overlay = read("web/overlay.html").replace("__YT__", o["yt"]).replace("__ARTICLE__", o["article"]).replace("__REPO__", o["repo"])
        self.assertIn(overlay, read("docs/index.html"))


class Controls(unittest.TestCase):
    def test_moving_the_view_has_its_angle(self):
        """Right-drag and Shift + drag calculate with look.az. Behind a // comment it was never set, and one such drag emptied the picture until Reset."""
        lines = [line for line in read("docs/index.html").splitlines() if "look.az = az;" in line]
        self.assertEqual(len(lines), 1); self.assertNotIn("//", lines[0].split("look.az = az;")[0])


if __name__ == "__main__":
    unittest.main()
