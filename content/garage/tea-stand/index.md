---
title: "Tea Bag Stand — Fika Box"
description: "Single-compartment box for enveloped tea bags with a hinged, rain-shedding lid and a two-colour teapot inlay — parametric, built in Blender Python."
date: 2026-12-06
draft: false
layout: single
showReadingTime: false
tags: ["3d-printing", "blender", "python", "parametric", "multi-material"]
---

A tea bag box for my wife's outdoor fika stand. One long compartment, bags standing on edge in a row like a card file, a lid that flips back and stays open, and a teapot on top.

{{< carousel images="code/procedural-mesh/tea-stand/renders_tea_stand/*" interval="2800" >}}

---

## Design

**Fits mixed envelope sizes.** Tea bag envelopes have no standard size, and brands differ. The interior follows the compartment size of common tea chests sold for standing enveloped bags (about 95 × 83 mm), plus 2 mm headroom: **160 × 95 × 85 mm inside**, about 25 bags. Outside: 165 × 100 × 87 mm.

**Rain.** The lid skirt drops 20 mm over the box on the front and both sides with a 1 mm gap, so rain runs off past the rim instead of into it. The skirt also covers the front finger notch (40 × 15 mm), which makes it possible to pinch out the last short envelopes in the row.

**Hinge.** Five alternating knuckles (box, lid, box, lid, box) on a 3 mm stainless rod just behind the back wall. Each lid knuckle carries a cam lobe that swings down as the lid opens and lands on the back wall's outer face at **110°**, so the lid rests leaning back on its own. The script checks the stop angle numerically in 2D before building any geometry, and fails if anything collides earlier.

**Teapot.** A silhouette drawn from simple primitives (body, foot, curved spout, ring handle, separate lid with knob) in `draw_teapot.py`, inlaid flush into the lid top as a second colour, 0.8 mm deep.

{{< carousel images="code/procedural-mesh/tea-stand/teapot_preview.png" >}}

---

## Printing

- **Box:** upright, open side up. The knuckle webs follow a 45° tangent underneath, so no supports.
- **Lid:** upside down, top face on the bed. No bridging over the skirt cavity, and the teapot side gets the smooth bed finish. The exported files are already flipped.
- **Teapot inlay:** use the lid `.3mf`. It holds the lid and the teapot as two pre-coloured parts in their real positions. Separate STLs get auto-centred by the slicer and the inlay loses its place.
- **Pin:** 3 mm stainless rod, 120 mm. Snug in the box knuckles (Ø3.2 holes), free in the lid knuckles (Ø3.6).
- **Walls:** 2.4 mm. Use enough perimeters to fill them solid (5–6 at a 0.4 mm nozzle).

The `--test` build makes a small 55 × 35 mm box with the same wall, lid and hinge cross-section, three knuckles and a 40 mm teapot, for checking the pin fit, the 110° stop and the inlay before committing to the full print.

{{< carousel images="code/procedural-mesh/tea-stand/renders_tea_stand_test/*" interval="2800" >}}

---

## Files

{{< download href="/code/procedural-mesh/tea-stand/tea_stand.py" label="tea_stand.py" >}}
{{< download href="/code/procedural-mesh/tea-stand/draw_teapot.py" label="draw_teapot.py" >}}
{{< download href="/code/procedural-mesh/tea-stand/teapot_contours.json" label="teapot_contours.json" >}}

Full size:

{{< download href="/code/procedural-mesh/tea-stand/tea_stand_box.stl" label="tea_stand_box.stl" >}}
{{< download href="/code/procedural-mesh/tea-stand/tea_stand_lid.3mf" label="tea_stand_lid.3mf" >}}
{{< download href="/code/procedural-mesh/tea-stand/tea_stand_lid.stl" label="tea_stand_lid.stl" >}}
{{< download href="/code/procedural-mesh/tea-stand/tea_stand_teapot.stl" label="tea_stand_teapot.stl" >}}

Test piece:

{{< download href="/code/procedural-mesh/tea-stand/tea_stand_test_box.stl" label="tea_stand_test_box.stl" >}}
{{< download href="/code/procedural-mesh/tea-stand/tea_stand_test_lid.3mf" label="tea_stand_test_lid.3mf" >}}

`tea_stand.py` runs headless: `blender --background --python tea_stand.py` for the full stand, `-- --test` for the test piece. The CONFIG block at the top holds the interior size, skirt, notch, hinge, teapot size and colours. `draw_teapot.py` runs in plain Python with shapely and matplotlib and regenerates `teapot_contours.json`.
