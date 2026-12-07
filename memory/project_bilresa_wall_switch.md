---
name: bilresa wall switch
description: Status of the IKEA BILRESA 4-button wall switch backplate (OpenSCAD edit of a MakerWorld design), open items, and licensing setup
type: project
---

Started 2026-10-27. Code at `assets/code/procedural-mesh/bilresa-wall-switch/` — no content page yet.

**What it is:** `backplate_v1.scad` merges the enclosure + base of MakerWorld 2712956 (MatejB, "IKEA BILRESA to four button wall switch conversion") into one part that screws onto a Swedish flush box (apparatdosa, DIN 49073-1, 60 mm c/c). Two BILRESA dual-button remotes donate their PCBs; the designer's two cap STLs snap onto the base's Ø5 rod and rock on it. Screws go through counterbored wells cut into the rod at x=±30, slotted ±2 mm, seat 1.6 mm above the wall face. Battery-cradle ribs trimmed 5 mm per end (`RIB_TRIM`) because the BILRESA PCB isn't flat.

**Licensing:** designer files are Standard Digital File License (personal use). Source STLs (enclosure, base, both caps) live in `input/bilresa/` (gitignored); `backplate_*.stl` is gitignored in `.gitignore`. Only the `.scad` and renders get committed.

**Verified:** 2026-10-27 — v1 without rib trim printed in PLA, screwed onto an empty box, caps fit perfectly. 2026-10-29 — with PCB in, the rib ends had to be cut by hand (3-5 mm, down to the shoulder) — that's what `RIB_TRIM` now does.

**Open:**
- Print and verify the rib-trimmed version with PCBs in; check whether batteries can be changed with only the caps off.
- Layout: each BILRESA is one row of the 2×2 grid (unrotated). User found the IKEA Home smart app doesn't allow per-button assignment, so one remote = one device. Mounting the whole backplate 90° (screws vertical, if the box ring allows) turns rows into columns — no model change needed.
- Unverified whether a BILRESA can control a FYRTUR-type blind via DIRIGERA at all.
- Boxes with live joints: keep a rated cover under the backplate (PLA isn't glow-wire rated, EN 60669-1). The existing round doslock is larger than the 85.2 backplate — options: (A) backplate sits flat on top, longer screws; (B) a wider ~95 mm "hood" variant with a back pocket. Needs lid Ø, thickness, flat/domed.
- PETG suggested over PLA for snap/screw durability; resin ("ABS-like") rejected (brittle under screw clamping and snap fatigue).

**Tooling:** OpenSCAD snapshot (Homebrew cask `openscad@snapshot`, 2026.10.11) at `/opt/homebrew/bin/openscad`; always render with `--backend Manifold`. Imported-STL unions need a small overlap (0.2 mm) — coincident faces left internal cracks. System python has no numpy; geometry was analysed with pure-python ray-cast / height-map scripts over binary STLs. Slicer is Anycubic; caps print rotated 180° around X (face on bed).
