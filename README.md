# Seifert Surfaces

Seifert surfaces of knots and links, as sculptural meshes for Blender.

A Seifert surface is an orientable surface whose boundary is exactly a given knot or link. This addon computes them and builds ready-to-use meshes: two sides with different colours, optional thickness, an openwork version and a tube along the border.

## Features

- 9 presets and a catalogue of 25 knots and links (prime knots, torus knots, Turk's heads, links and composites).
- Three families: torus knots/links T(p,q), lemniscate braids (figure-eight knot, Borromean rings, Turk's heads) and **any knot from a braid word** (e.g. `1 -2 1 -2`).
- Two methods for braids: *Smooth field* (smooth surface, no self-intersections, free border) and *Disks and bands* (classic construction, relaxed).
- Controls for phase, resolution, relaxation, cut radius and flattening.
- Optional thickness (Solidify), openwork lattice, border tube and two-sided materials.
- Reports genus, number of borders, Euler characteristic, Alexander polynomial and determinant.
- The calculation runs in a separate thread, with a progress bar; Esc or Cancel stops it.
- Interface in English, with Italian translation.

## Requirements

Blender 4.2 LTS or later (also works in Blender 5.x). No external dependencies.

## Installation

- **Blender Extensions:** *Preferences → Get Extensions*, search for *Seifert Surfaces*.
- **From a zip:** download `seifert_surfaces_vX_Y_Z.zip` from the [Releases](../../releases) page, then *Preferences → Add-ons → Install from Disk…* and enable the addon.

The panel appears in the 3D Viewport sidebar (N), tab **Seifert**.

## Documentation

User manuals (Italian and English, PDF) are attached to each release.

## Quality check

`tools/seifert_quality_check.py` runs all presets and catalogue entries and checks, for each surface, the number of pieces, boundary loops, non-manifold edges and self-intersections:

```
blender --background --python tools/seifert_quality_check.py -- <folder containing seifert_surfaces>
```

(or `python tools/seifert_quality_check.py <folder>` with Blender installed as a Python module). Version 1.0.0 passes on all 34 entries at resolution 80: one piece, no non-manifold edges, no self-intersections.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

By Drakan.
