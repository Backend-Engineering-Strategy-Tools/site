---
name: tea stand
description: Tea bag stand (fika box) garage post: half-length build printing, print photos pending
type: project
---

Page `content/garage/tea-stand/` (published), script + outputs at
`assets/code/procedural-mesh/tea-stand/` (`tea_stand.py` Blender build, `-- --test` for the
hinge test piece; `draw_teapot.py` plain Python + shapely regenerates `teapot_contours.json`).

**State (2026-12-07):**
- First print at full size (160mm interior) worked: hinge, 110° stop and teapot inlay all fine.
  Wife found it too big.
- Halved to 80 x 95 x 85 interior (~12 bags, near-square footprint, agreed), 3-knuckle hinge
  over 60mm, 60mm teapot. Pin is a **2mm** stainless rod (holes 2.2 box / 2.6 lid). Pushed;
  this version is printing.
- Pending: print photos + a print section on the post.

**Design decisions:** envelope size from tea-chest compartments (~95 x 83mm), so only length is
free to change. IPX4-style rain shedding (20mm skirt, no gasket). PLA multi-colour on the
ACE Gen2. Flush 0.8mm teapot inlay, exported as one pre-coloured 3MF with the lid. Lid prints
upside down. Colours in CONFIG are placeholders (cream + dark green).
