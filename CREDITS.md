# Credits

## 3D models of machines

All from Sketchfab under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed for the page: numbers rounded (points to about 0.1 mm), unused texture coordinates left out, PNG pictures stored as lossless WebP (`tools/slim_models.py`), gzip-compressed. Shapes, parts and pictures are the originals.

| File | Model | Author | Licence |
|---|---|---|---|
| `docs/models/excavator.glb.gz` | [DGM1660 Tracked Excavator v12-11-18](https://sketchfab.com/3d-models/dgm1660-tracked-excavator-v12-11-18-5d08010ce3ea44cbb57cf8d86a0403f2) | smithmisd | CC BY 4.0 |
| `docs/models/bdozer.glb.gz` | [Bulldozer](https://sketchfab.com/3d-models/bulldozer-b06a715d23a7450babac383b8bb7fb0a) | semyon.kan | CC BY 4.0 |
| `docs/models/adt.glb.gz` | [ADT Dump Truck](https://sketchfab.com/3d-models/adt-dump-truck-270ee486dae54da49a45bace433af279) | Victor.Bonnke | CC BY 4.0 |
| `docs/models/water.glb.gz` | [Kraz 250 water tanker](https://sketchfab.com/3d-models/kraz-250-water-tanker-069732fbdcc649a4b203eccc3aef3310) | Randonavt | CC BY 4.0 |
| `docs/models/soil.glb.gz` | [Road Roller](https://sketchfab.com/3d-models/road-roller-02c2ffa7c88f40fca1718e568adebda6) | Lassi Kaukonen | CC BY 4.0 |
| `docs/models/loader.glb.gz` | [Wheel Loader](https://sketchfab.com/3d-models/wheel-loader-5aab228535c04d2e910be88361ab1f1c) | vishal gawde | CC BY 4.0 |
| `docs/models/tele.glb.gz` | [Telehandler (Telescopic Forklift)](https://sketchfab.com/3d-models/telehandler-telescopic-forklift-bf47ad2e581d4850ba73b45aa0f88040) | doty_aecom | CC BY 4.0 |
| `docs/models/pickup.glb.gz` | [Lightbody '90 MD Utility - Low poly model](https://sketchfab.com/3d-models/lightbody-90-md-utility-low-poly-model-d3aca50a8f2b4917bb9f4ce2bf1ccfe5) | Daniel Zhabotinsky | CC BY 4.0 |
| `docs/models/flat.glb.gz` | [Lightbody '90 MD Flatbed - Low poly model](https://sketchfab.com/3d-models/lightbody-90-md-flatbed-low-poly-model-39195e554c7a41a2884186c10d5079c0) | Daniel Zhabotinsky | CC BY 4.0 |
| `docs/models/box20.glb.gz` | [Classic Shipping Container (Free/Gameready)](https://sketchfab.com/3d-models/classic-shipping-container-freegameready-772f4be391a245f699c54e6cf157c58d) | Sebastian Webster | CC BY 4.0 |
| `docs/models/mixer.glb.gz` | [Concrete Mixer Truck](https://sketchfab.com/3d-models/concrete-mixer-truck-8d1d88a5955f4e7da13562bb7bec146f) | doty_aecom | CC BY 4.0 |
| `docs/models/pumpt.glb.gz` | [Concrete Pump Truck (Boom Pump)](https://sketchfab.com/3d-models/concrete-pump-truck-boom-pump-4328809da1c94ffb95a8eeb60bb6ce9b) | doty_aecom | CC BY 4.0 |
| `docs/models/grader.glb.gz` | [Motor Grader](https://sketchfab.com/3d-models/motor-grader-0e99a75aae6b446cbc4cfbbd91e331af) | doty_aecom | CC BY 4.0 |
| `docs/models/survey.glb.gz` | [Geodetic Tripod (Penn State Wilkes-Barre)](https://sketchfab.com/3d-models/geodetic-tripod-penn-state-wilkes-barre-9194062cc71d4b5a815b5740efb2d146) | FIG_WG6.3_ImmersiveTech | CC BY 4.0 |
| `docs/models/toilet.glb.gz` | [Porta Potty | Porta Loo](https://sketchfab.com/3d-models/porta-potty-porta-loo-b970702ea74a456e89673e73cfb6d873) | Sean Thomas | CC BY 4.0 |
| `docs/models/ltower.glb.gz` | [Light Tower](https://sketchfab.com/3d-models/light-tower-9addea6a4129438b83a1fc3ed4a784ec) | krambulini | CC BY 4.0 |

## Equipment models

`docs/models/eq_*.glb.gz` are the author's own models: battery blocks, chillers and trailers, cooling cells, dry coolers, transformers, a crawler crane, steel, racks, coolant units, switchboards, pipes. Python scripts build them from a table of sizes with [build123d](https://github.com/gumyr/build123d) (Apache 2.0) and check every part. Typical shapes, no maker's drawings.

## Textures, sky and plants

From [Poly Haven](https://polyhaven.com), CC0: gravel_floor_02, aerial_asphalt_01, brown_mud_02, dry_mud_field_001, grass_ground, leafy_grass, gray_rocks, rust_coarse_01, concrete_wall_008, brushed_concrete, kloofendal_48d_partly_cloudy_puresky; the plant sheet is a render of tree_small_02, island_tree_01, island_tree_02, searsia_lucida, grass_medium_01 and grass_medium_02. Reduced in size, colours not changed.

## Libraries

[three.js](https://threejs.org) r147 and its GLTFLoader, MIT licence (inline in `docs/index.html`).

## Data in the scene

- Terrain: USGS 3DEP lidar (2017), public domain.
- Aerial photos: USDA NAIP (2021, 2023, 2025), public domain.
- Satellite images: Copernicus Sentinel-2.
- Outlines: (c) OpenStreetMap contributors, ODbL.
- Power, cost and site tracking: Epoch AI, CC BY 4.0.
- Records: Shelby County assessor and building permits.
