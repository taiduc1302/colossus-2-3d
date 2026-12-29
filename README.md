# Colossus 2 in 3D

**Open the 3D page: https://taiduc1302.github.io/colossus-2-3d/**

How the Memphis site of Colossus 2, the world's largest AI data center by Epoch AI's ranking, could have been built. It starts with a finished warehouse next to a forest in February 2025 and ends with about 1.2 GW of AI computers by late 2026.

This is a civil estimator's reconstruction from public data: lidar, aerial photos, satellite images, county records and public bid prices. Turn it, zoom it and step through the build in 16 stages. A plan sheet and the numbers follow each stage.

- Film (3 min): https://youtu.be/dwTAiMOj37o
- Article and newsletter: https://www.linkedin.com/newsletters/applied-ai-for-estimating-7492958600961675265
- Episode 2 of the series, the data center in the sea off Shanghai: 3D page https://taiduc1302.github.io/lingang-3d/, film https://youtu.be/yH6Sb2yTNLs

## How to use

| Control | What it does |
|---|---|
| **Play** | Runs the whole build in about two minutes. |
| **Next** / **Back** | Steps one stage at a time. |
| **Stages** | Jumps to any of the 16 stages. |
| Drag | Turns the view. |
| Right-drag or Shift + drag | Moves the view. |
| Scroll | Zooms. |
| **Reset view** | Returns to the stage's camera. |

The page loads about 40 MB the first time. A desktop browser works best; phones work too.

## What is real and what is a concept

Every stage carries a tag:

- `RECORD`: public records and reports.
- `MEASURED`: traced on aerial photos and lidar.
- `CONCEPT`: the author's assumption.
- `ESTIMATE`: the author's cost estimate.

The engineering, the hall layout and the build order are a concept, not the owner's design. The equipment (battery blocks, chillers, racks, switchboards, transformers, pipes) has typical shapes and sizes, it is not a maker's product. Illustration from public data. Not affiliated with SpaceX, SpaceX Super Intelligence or xAI.

## Files

- `docs/`: the page as served by GitHub Pages.
  - `index.html`: page, engine, three.js.
  - `scene.js`: the scene and its data.
  - `models/`: machine models, gzip. `eq_*` is the equipment made as exact parts.
  - textures.
- `tools/build_site.py`: builds `docs/` from the scene and the 3D kit. Those two stay outside this repository.
- `web/overlay.html`: the help, the stage menu and the links.
- `web/equipment.js`, `web/models/`: the equipment and the code that stands it in the scene. Near the camera an exact part, further away a lighter version. The scripts that make the models stay outside this repository.
- `tools/add_equipment.py`: puts both into `docs/`. `build_site.py` calls it; it also runs on its own: `python tools/add_equipment.py docs`.
- `tools/slim_models.py`: rounds the noise off the numbers in the machine models, so that they load faster. `build_site.py` calls it.
- `CREDITS.md`: models, textures, libraries and data, with their licences.

Made by [Michael Vu](https://www.linkedin.com/in/vutaiduc/), civil estimator.
