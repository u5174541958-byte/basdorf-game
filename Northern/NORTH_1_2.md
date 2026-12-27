# BASDORF North 1.2 RC

Base: `9265704ce3018b4d9f5c60580eef53068849f6c6` (`codex/northern-expansion-1`). New independent branch `codex/north-1.2`. Existing 128 near/far chunk pairs, models, world byte files, collision and terrain arrays, coordinates and zone limits are unchanged. No old map geometry was replaced.

## Navigation

`navigation.py` creates two matching north-up map tiles, each 2048 × 2048 at 0.6 m/px using the existing classified surface rasters. Rail lines follow existing rail meshes. The browser map masks non-playable areas; there is no invented road/rail link. White = carriageway, light grey = pavers/walkways, green-grey = loose surface, grey = buildings, ochre = tracks. Unity also consumes the generated map pictures through its existing importer. The full browser map fits both areas, supports pan, anchored zoom, pinch and +/−, locate player, fit, click/tap waypoint, clearing it; distance is straight-line, not routing. Minimap follows the player, car or F2 camera with a speed-dependent scale. The full map opens with M or touch, closes with Escape or the button. Place labels use known in-game reference coordinates; exact business entrances are not claimed. `index.html` and `north.html` are synchronized, including the latest F2 free camera and original browser controls.

## Visual consistency

Calibrate northern asphalt / paving / gravel / grass diffuse brightness towards the existing southern material range. A 28 m fade after the technical seam at Z=614.4 avoids an abrupt colour jump. Approximate linear gains 0.54–0.66 are based on the observed median colors in the existing north/old ground raster; asphalt is 0.66. Keep surface textures, geometry, physically measured shapes and existing lane paint. Both browser and Unity shaders use a corresponding calibration; browser far terrain and grass use an approximate common gain. Four path material disagreements from the 1.1 audit remain unresolved until the correct southern materials/approaches are verified. No claim of visually perfect road markings, real-world facade match or measured FPS is made.

## House library

`house_library.json`: 16 selected low-rise references from the existing inventory which was marked photo-confirmed. They are references, not surveyed copies of a target building. `house_library.py --match 14 13 6.5` finds size-compatible candidates (max mismatch 16%), including 90-degree rotation. `--extract house-01 /tmp/house.npz` exports actual local vertices, vertex material/UV/colors, class indices and original collider arrays. Re-bake map-dependent roof materials 20–24 at the destination, validate ground elevation and footprint, and mark target appearance C. Do not substitute when LoD2 geometry is available. The catalog does not yet place new building copies in the world; its purpose is reducing future modelling costs.

## Reproduction / validation

- `python Northern/navigation.py` (numpy, Pillow)
- `python Northern/upgrade_browser.py` (idempotent markup and script generation)
- `python Northern/offline.py BASDORF-North-1.2-RC.html` (offline start near Prenzlauer Straße, all 260 assets embedded; WebGL 2)
- `node Northern/test_map_logic.cjs` with `@napi-rs/canvas`: 13 passing checks for projection, both raster tiles, responsive rendering, camera/car/foot markers, zoom, panning, waypoints. Visual review of rendered mini/full map at desktop and mobile dimensions. No local browser executable was installed; automated Chromium integration test is supplied separately and can run in GitHub Actions. Live WebGL2 and native Unity remain unverified in this environment.
- Browser script syntax checks via `node --check`; all 260 embedded asset bytes verified against their original files, all 128 existing world part manifest entries unchanged. Tested one real house extraction (579 vertices / 327 triangles) and dimensions matcher; no live prototype placement.
- Existing 1.1 QA results (28 crossings / 1039 matching edges) remain historical results; the underlying world meshes are unchanged. Existing Unity failures for lamp colliders and old carriageway obstructions are not fixed by changes to navigation or colour.

Next: run WebGL and Unity tests, verify four old/north path material transitions against real data, align edge markings on the main road, fix old collider issues, validate seven foundations and start reusing the house catalog in new areas only.
