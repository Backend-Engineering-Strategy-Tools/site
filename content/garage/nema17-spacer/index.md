---
title: "NEMA17 Motor Spacer"
description: "Parametric standoff block for a NEMA17 stepper motor — 42x42x20mm, standard 31mm bolt pattern, 23mm center bore — designed in Blender Python for the laser cutter's motion system."
date: 2026-09-07
draft: false
layout: single
showReadingTime: false
tags: ["3d-printing", "blender", "python", "parametric", "laser-cutter"]
---

Standoff block for a NEMA17 stepper on the [laser cutter build](/garage/laser-cutter/)'s motion system — holds the motor off the mounting bracket/plate.

{{< download href="/code/procedural-mesh/nema17-spacer/spacer.py" label="spacer.py" >}}

---

## Spec

Plain rounded box, 42×42×20mm — matches the NEMA17 body face (42.3mm nominal), same fixed standard as the bolt pattern below — with 5 through-holes cut out:

- **Corner bolts** — 4× M4 clearance (4.5mm), on the NEMA17-standard 31×31mm bolt pattern. That spacing is fixed across NEMA17 motors regardless of body length or torque rating, so it's not motor-specific.
- **Center bore** — 23mm, clearing the motor's 22mm raised boss with ~0.5mm radial clearance so it's a loose fit, not a press fit.

Corner radius on the block itself is cosmetic (3mm) — just to avoid printing sharp 90° corners.

{{< carousel images="code/procedural-mesh/nema17-spacer/renders/*" interval="2800" >}}

{{< download href="/code/procedural-mesh/nema17-spacer/nema17_spacer.stl" label="nema17_spacer.stl" >}}

---

## Status

Dimensions are the NEMA17 standard (31mm bolt pattern, 22mm boss/23mm bore, 42.3mm body face) rather than a one-off measurement, so the design should hold regardless of which NEMA17 motor ends up in the build.
