"""Two clean stills of the 3D site from ONE camera: before (Feb 2025) and after (end of the film), for a before/after thumbnail.

python tools/before_after_stills.py <docs_url> <outdir> [--view "-90,140,2,150,56,1120,30"] [--size 1600x900] [--scale 2] [--samples 24]
<docs_url>: the built site served over http (models are fetched), e.g. http://127.0.0.1:8941/
The view is [x, y, z, azimuth, elevation, distance, fov] as in the scene's steps."""
import argparse, os
from playwright.sync_api import sync_playwright

FLAGS = ["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"]
p = argparse.ArgumentParser(); p.add_argument("url"); p.add_argument("out")
p.add_argument("--view", default="-90,140,2,150,56,1120,30"); p.add_argument("--size", default="1600x900")
p.add_argument("--scale", type=float, default=2); p.add_argument("--samples", type=int, default=24)
p.add_argument("--before", default="buy", help="step id whose start is the 'before' moment")
p.add_argument("--after", default="money", help="step id whose end is the 'after' moment")
o = p.parse_args(); os.makedirs(o.out, exist_ok=True); W, H = (int(v) for v in o.size.split("x")); view = None if o.view.startswith("step:") else [float(v) for v in o.view.split(",")]

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True, args=FLAGS)
    g = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=o.scale); errs = []
    g.on("pageerror", lambda e: errs.append(str(e)[:300]))
    g.goto(o.url.rstrip("/") + "/#render"); g.wait_for_function("window.FILM_READY === true", timeout=300000)
    g.add_style_tag(content="body *:not(canvas){visibility:hidden!important} canvas{visibility:visible!important}")
    g.evaluate("n => { window.SAMPLES = n }", o.samples)
    ids = g.evaluate("FILM.steps.map(s => s.id)")
    if o.view.startswith("step:"):          # e.g. step:hook = the view at the end of that step
        view = g.evaluate("id => { const s = FILM.steps.find(x => x.id === id); return s.path ? s.path(s.seconds) : s.view; }", o.view[5:])
        print("view", [round(v, 2) for v in view])
    for name, sid, at_end in (("before", o.before, False), ("after", o.after, True)):
        k = ids.index(sid)
        g.evaluate("([k, v]) => { const s = FILM.steps[k]; s.path = () => v.slice(); s.drift = 0; s.cut = true; }", [k, view])
        t = g.evaluate("([k, e]) => FILM.starts[k] + (e ? FILM.steps[k].seconds - 0.05 : 0.05)", [k, at_end])
        g.evaluate("t => renderAt(t)", t); g.screenshot(path=os.path.join(o.out, f"{name}.png"))
        print(name, sid, round(t, 2))
    print("errors", errs[:3]); b.close()
