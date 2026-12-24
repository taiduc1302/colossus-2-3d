"""Checks of the page's text, without a browser:  python -m unittest tests.test_links"""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE, FILM = "https://taiduc1302.github.io/lingang-3d/", "https://youtu.be/yH6Sb2yTNLs"
read = lambda name: (ROOT / name).read_text(encoding="utf-8")


class EpisodeTwo(unittest.TestCase):
    def test_page_and_readme_link_to_the_page_and_the_film(self):
        for name in ("README.md", "web/overlay.html", "docs/index.html"):
            for url in (PAGE, FILM): self.assertIn(url, read(name), name)

    def test_the_last_stage_shows_the_links_and_announces_nothing(self):
        scene = read("docs/scene.js")
        stage = re.search(r'\{ id: "next",.*?\}\]', scene).group(0) + re.search(r'next: \["C-001.*?\]', scene).group(0) + re.search(r'chap === "next"\) c = \{.*?\};', scene).group(0)
        self.assertNotRegex(stage, r"(?i)coming next|under the sea|next film|(title|big): \"next")
        card = re.search(r'<div id="xo-ep2">.*?</div>\n', read("docs/index.html"), re.S).group(0)
        self.assertIn(PAGE, card); self.assertIn(FILM, card)

    def test_the_published_page_holds_the_overlay_of_this_repository(self):
        o = dict(re.findall(r'"--(yt|article|repo)", default="([^"]+)"', read("tools/build_site.py")))
        overlay = read("web/overlay.html").replace("__YT__", o["yt"]).replace("__ARTICLE__", o["article"]).replace("__REPO__", o["repo"])
        self.assertIn(overlay, read("docs/index.html"))


if __name__ == "__main__":
    unittest.main()
