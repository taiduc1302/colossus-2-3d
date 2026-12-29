"""Builds the public 3D viewer of Colossus 2 as a static site for GitHub Pages.

python tools/build_site.py --scene-dir <scene folder> --kit <sequence kit folder> --models <models folder> [--out docs]

Reads the Colossus scene (interactive page mode, no film cut) and the sequence kit (both kept outside this repository), read only.
Unlike the kit's build.py (one self-contained HTML, 110 MB), it writes separate files:
  index.html        page, three.js and the engine inline
  scene.js          the scene and its data
  tex/, sky_band.jpg, plants.webp   textures loaded by URL
  models/*.glb.gz   the machine models, gzip; the page unpacks them with DecompressionStream
  models/eq_*       the equipment made as exact parts, see add_equipment.py
so every file stays far below GitHub's 100 MB limit and the models download about half as heavy."""
import argparse, base64, gzip, json, pathlib, re, shutil
import add_equipment, slim_models

MODELS = {"excavator": "excavator_dgm1660", "bdozer": "dozer_bulldozer", "adt": "artic_truck_adt", "water": "watertruck_kraz_250",
          "soil": "roller_road_roller", "loader": "loader_wheel_loader", "tele": "telehandler_telehandler_telescopic_forklift",
          "pickup": "pickup_lightbody_90_md_utility", "flat": "flatbed_lightbody_90_md_flatbed", "box20": "container_classic_shipping_container_free_gameread",
          "mixer": "mixer_concrete_mixer_truck", "pumpt": "concrete_pump_concrete_pump_truck_boom_pump", "grader": "grader_motor_grader",
          "survey": "survey_geodetic_tripod_penn_state_wilkes_barre", "toilet": "toilet_porta_potty_porta_loo", "ltower": "generator_light_tower"}
ENGINE = ["core", "picture", "ground", "water", "plants", "materials", "paths", "machines", "player"]
SCENE_FILES = ["cuts.js", "bshots.js", "data.js", "panel_data.js", "people.js", "panel.js", "colossus_v7.js"]

LOADER = r"""<div id="load" style="position:absolute;inset:0;z-index:50;display:flex;align-items:center;justify-content:center;background:#c9d3de;font:600 15px 'Segoe UI',Arial,sans-serif;color:#192437">
<div style="width:min(420px,80vw);text-align:center"><div style="letter-spacing:.14em;text-transform:uppercase">Colossus 2 &middot; 3D build</div>
<div style="height:6px;background:#fff;margin:14px 0 8px"><div id="loadbar" style="height:100%;width:0;background:#e8601c"></div></div>
<div id="loadtxt" style="font-weight:400;font-size:13px;color:#647084">Loading the site, the buildings and the machines (about 40 MB)</div></div></div>
<script>
(async () => {
  const names = __NAMES__, got = {}, total = __TOTAL__; let done = 0;
  const bar = document.getElementById("loadbar"), txt = document.getElementById("loadtxt");
  const show = () => { bar.style.width = Math.min(100, 100 * done / total).toFixed(1) + "%"; };
  async function one(k) {
    const r = await fetch("models/" + k + ".glb.gz"); if (!r.ok) throw new Error(k + " " + r.status);
    const reader = r.body.getReader(), parts = []; let n = 0;
    for (;;) { const { done: d, value } = await reader.read(); if (d) break; parts.push(value); n += value.length; done += value.length; show(); }
    const gz = new Blob(parts).stream().pipeThrough(new DecompressionStream("gzip"));
    got[k] = new Uint8Array(await new Response(gz).arrayBuffer());
  }
  try {
    if (!("DecompressionStream" in window)) throw new Error("This browser is too old for the 3D page (no DecompressionStream).");
    await Promise.all(names.map(one));
  } catch (e) { txt.textContent = "Could not load: " + e.message; console.error(e); return; }
  const orig = KIT.bytes; KIT.bytes = s => s instanceof Uint8Array ? s : orig(s);
  window.GLB = got; txt.textContent = "Building the scene...";
  const s = document.createElement("script"); s.src = "scene.js?v=__VER__"; s.onload = () => setTimeout(() => { document.getElementById("load").remove(); }, 400); document.body.appendChild(s);
})();
</script>"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scene-dir", required=True); p.add_argument("--kit", required=True)
    p.add_argument("--models", required=True); p.add_argument("--out", default="docs"); p.add_argument("--ver", default="1")
    p.add_argument("--pre", default='window.LOOK = "c";')
    p.add_argument("--url", default="https://taiduc1302.github.io/colossus-2-3d/")
    p.add_argument("--repo", default="https://github.com/taiduc1302/colossus-2-3d")
    p.add_argument("--yt", default="https://youtu.be/dwTAiMOj37o")
    p.add_argument("--article", default="https://www.linkedin.com/newsletters/applied-ai-for-estimating-7492958600961675265")
    o = p.parse_args(); kit = pathlib.Path(o.kit); sd = pathlib.Path(o.scene_dir); out = pathlib.Path(o.out)
    for d in ("tex", "models"): (out / d).mkdir(parents=True, exist_ok=True)
    a = kit / "assets"; tex = {}
    for t in sorted((a / "tex").glob("*.jpg")): shutil.copy2(t, out / "tex" / t.name); tex[t.stem] = "tex/" + t.name
    shutil.copy2(a / "sky_band.jpg", out / "sky_band.jpg"); tex["sky_band"] = "sky_band.jpg"
    shutil.copy2(a / "plants.webp", out / "plants.webp"); tex["plants"] = "plants.webp"
    files = {"tex": tex, "env": base64.b64encode((a / "sky_env.bin").read_bytes()).decode(),
             "means": json.loads((a / "tex" / "means.json").read_text()), "plants": json.loads((a / "plants.json").read_text())}
    total = 0
    for k, f in MODELS.items():
        z = gzip.compress((pathlib.Path(o.models) / (f + ".glb")).read_bytes(), 9, mtime=0); (out / "models" / (k + ".glb.gz")).write_bytes(z); total += len(z)
    js = lambda path: pathlib.Path(path).read_text(encoding="utf-8").replace("</script", "<\\/script")
    scene = o.pre + "\n" + "\n".join(js(sd / n) for n in SCENE_FILES if (sd / n).exists())
    (out / "scene.js").write_text(scene, encoding="utf-8")
    parts = {"__THREE__": js(kit / "lib" / "three147.min.js"), "__GLTF__": js(kit / "lib" / "GLTFLoader147.js"),
             "__FILES__": json.dumps(files), "__GLB__": "{}", "__ENGINE__": "\n".join(js(kit / "engine" / (n + ".js")) for n in ENGINE), "__SCENE__": ""}
    html = (kit / "page.html").read_text(encoding="utf-8"); html = re.sub("|".join(parts), lambda m: parts[m.group(0)], html)
    loader = LOADER.replace("__NAMES__", json.dumps(list(MODELS))).replace("__TOTAL__", str(total)).replace("__VER__", o.ver)
    web = pathlib.Path(__file__).resolve().parent.parent / "web"
    overlay = (web / "overlay.html").read_text(encoding="utf-8").replace("__YT__", o.yt).replace("__ARTICLE__", o.article).replace("__REPO__", o.repo)
    html = html.replace("<script></script>\n</body>", loader + "\n" + overlay + "\n</body>")
    title = "Colossus 2 in 3D: how a gigawatt AI data center could have been built"
    desc = "Turn, zoom and step through the build of the Memphis site, stage by stage, with the plan and the numbers. A civil estimator's reconstruction from public data."
    head = (f'<title>{title}</title>\n<meta name="description" content="{desc}">\n<meta property="og:type" content="website">\n<meta property="og:title" content="{title}">\n'
            f'<meta property="og:description" content="{desc}">\n<meta property="og:image" content="{o.url}og.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="627">\n'
            f'<meta property="og:url" content="{o.url}">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="icon" href="data:,">')
    assert "<title>Sequence</title>" in html; html = html.replace("<title>Sequence</title>", head)
    shutil.copy2(web / "og.jpg", out / "og.jpg")
    assert loader in html, "loader not placed"
    (out / "index.html").write_text(html, encoding="utf-8")
    slim_models.apply(out)                                      # rounds the noise off the machine models: 11 of 51 MB less to load
    add_equipment.apply(out)                                    # the exact equipment in the places of the boxes
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print("site", out, "files", sum(1 for f in out.rglob("*") if f.is_file()), "total", round(size / 1e6, 1), "MB; models gz", round(total / 1e6, 1), "MB; scene.js", round((out / "scene.js").stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
