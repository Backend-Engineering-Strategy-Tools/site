---
name: laser cutter build
description: Status of the DIY laser cutter build pages — laser-cutter.md, extrusion-feet, nema17-spacer, all published as of 2026-09-07
metadata:
  type: project
---

User is building a laser cutter from scratch, following along a build his brother did. Brother
sells his own electronics kits/boards at [Lectronz](https://lectronz.com/stores/tweetys-wild-thinking)
(confirmed: custom keyboard kits — Lotus 58, Chameleon series, macropads — not laser-cutter-specific
gear) and [Tindie](https://www.tindie.com/stores/tweetydabird/) (unverified — fetch returned 403).
`laser-cutter.md` intro links both as a general shoutout, phrased as "electronics kits and boards"
rather than claiming laser-relevance.

**Published pages** (as of 2026-09-07, all `draft: false`):
- `content/garage/laser-cutter.md` — hub page. Frame on 20-series T-slot extrusion. Control
  interface repurposes a [touchscreen HUD machine](/projects/touchscreen-hud/). Enclosure/Motion
  System/Software Stack sections still literally say "Build notes to follow" — published as a stub
  anyway per explicit user request ("publish what we got"), tracked in `input/TODO.md` under a new
  "Garage — published stubs" section (mirrors the existing Homelab convention for
  `proxmox-cluster.md`).
- `content/garage/extrusion-feet/index.md` — parametric printed feet for the frame's T-slot
  extrusion, single-track (2020) and dual-track (2040) variants. Predates this session (committed
  2026-08-04 as `71d83af`).
- `content/garage/nema17-spacer/index.md` — motor standoff, built this session. 42×42×20mm
  block (matches NEMA17 body face standard, not a one-off measurement), 31mm bolt pattern (4×
  M4 clearance), 23mm center bore (22mm NEMA17 boss + 0.5mm clearance). Script at
  `assets/code/procedural-mesh/nema17-spacer/spacer.py`, run via
  `blender --background --python spacer.py` (Blender 5.1 at `/Applications/Blender.app`).
  Published without physical test-fit/print — dimensions are the NEMA17 standard, not measured off
  the actual hardware, so should hold regardless of which specific NEMA17 motor is used, but flag
  this if the user reports a fit problem later.

**Both new-part pages listed** in `content/garage/_index.md`'s "Blender / Scripted" bullet list,
cross-linked to each other and to `laser-cutter.md` — this index needed a manual bullet added per
part; it's not auto-generated.

**How to apply:** next session, check `input/TODO.md`'s "Garage — published stubs" entry for
laser-cutter to see whether Enclosure/Motion System/Software Stack have been filled in yet. If the
user mentions test-fitting the NEMA17 spacer, update this file with the outcome (fits as-is vs.
needed a dimension correction).
