---
name: pending input/lab notes
description: Raw draft in input/lab/ awaiting integration into existing pages — not yet in content/
type: project
---

`input/lab/print-delamination-notes.md` (added 2026-08-14, from a Studio M/Claude Code session
working cross-repo) is a genericized writeup of resin-print and Blender/bpy boolean-solver
debugging lessons, split into two pieces with a placement recommendation for each:

- Print-process/orientation lessons (peel force vs. backing thickness, printing prismatic parts
  with their constant-cross-section axis vertical to eliminate overhangs, round vs. rectangular
  self-supporting holes) → likely `content/garage/3d-printing.md` or a new `homelab/` narrative post
- bpy/boolean gotchas → likely additions to the existing "Gotchas from real builds" section on
  `content/public-notes/frameworks-tools/blender-python/index.md`, which already has close cousins
  of both (the "'Manifold' doesn't mean 'one connected solid'" and "Font/glyph-derived cutters need
  an explicit manifold pass" entries) - the file explains the overlap and what's genuinely new
  (a different root cause for the first, a reusable `assert_volume_grew` detection pattern for the
  second) versus what should just be a cross-reference/second-example.

**Why it's sitting in input/ instead of content/:** deliberate - this repo's own convention treats
input/research/ as uncommitted raw material, and the user specifically asked for this to be dropped
there rather than published directly, so integration/final placement can happen as its own
considered step instead of a same-session copy-paste.

**How to apply:** next time this repo is worked on, check whether `input/lab/print-delamination-notes.md`
has been integrated yet. If not, it's still pending - read it and fold the pieces into the two pages
above (or wherever else fits better on reflection), then delete it from input/.
