# Changelog

## 1.0.1

- The calculation no longer uses a separate thread: it runs in small steps driven by the timer, with progress bar and cancel (button or Esc). Same results as 1.0.0.
- The "Replace previous" box is now called "Overwrite" and is off by default: each generation adds a new object unless it is ticked.
- The preset (or catalog entry) in use stays highlighted until a knot or surface parameter is changed.
- Own identifiers (scene property, operators, panel classes, materials, marker on the objects) renamed with a `seifert_surfaces` / `SEIFERTSURF` prefix, so they cannot clash with other add-ons. For scripts: `bpy.ops.seifert_surfaces.genera()` and `scene.seifert_surfaces`.

## 1.0.0

First public release.

- Families: torus T(p,q), lemniscate braids, any knot from a braid word.
- Methods for braids: Smooth field and Disks and bands.
- 9 presets, catalogue of 25 knots and links.
- Phase, resolution, relaxation, cut radius, flatten.
- Thickness, openwork, border tube, two-sided materials.
- Genus, borders, Euler characteristic, Alexander polynomial, determinant.
- Threaded calculation with progress bar and cancel (button or Esc).
- Italian translation of the interface.
