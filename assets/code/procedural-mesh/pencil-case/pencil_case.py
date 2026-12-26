# Pencil case: long box with a hinged lid that rests open at STOP_DEG and
# snaps shut at the front.
#
# Two printed parts plus a pin:
#   box  -- prints upright, open side up.
#   lid  -- built in its assembled pose, exported flipped 180 deg about X so
#           the top face prints on the bed.
#   pin  -- 2mm stainless rod, PIN_LEN long. Goes in from the +X end and
#           bottoms out in the closed -X end; a drop of glue seals the +X end.
#
# Hinge: same cross-section as tea-stand/tea_stand.py. Alternating box / lid
# knuckles on a pin axis just behind the back wall, with a cam lobe on each
# lid knuckle that lands on the back wall at STOP_DEG. The hinge and the front
# skirt are checked numerically in 2D before any geometry is built.
#
# Snap: a 45 deg ridge on the box front wall and one inside the lid skirt.
# The ridges overlap by SNAP_BOX + SNAP_LID - LID_CLR, which the long front
# wall gives way for.
#
# The box depends on LID_T, LID_CLR, the hinge and the snap: changing any of
# them means reprinting the box as well as the lid.
#
# Run headless:
#   blender --background --python pencil_case.py              # full size
#   blender --background --python pencil_case.py -- --test    # hinge/snap test
#   blender --background --python pencil_case.py -- --drawing <drawing.json>
#       lid with a drawing from trace_drawing.py as flush colour inlays in the
#       top face; writes a pre-coloured 3MF next to the JSON. Add
#       --message <message.json> (draw_message.py) for a flush text on the
#       inside, upright when the lid is open.

import bpy
import bmesh
import json
import math
import mathutils
import os
import sys
import zipfile
from mathutils.geometry import tessellate_polygon

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# ----------------------------
# CONFIG
# ----------------------------
# TEST_PIECE builds a short box with the real hinge, skirt and snap
# cross-section for a fast fit check before printing the full case.
TEST_PIECE = "--test" in ARGV
DRAWING = os.path.abspath(ARGV[ARGV.index("--drawing") + 1]) if "--drawing" in ARGV else None
MESSAGE = os.path.abspath(ARGV[ARGV.index("--message") + 1]) if "--message" in ARGV else None

INNER_L = 210.0   # mm -- X
INNER_W =  80.0   # mm -- Y
INNER_H =  40.0   # mm -- Z

WALL  = 2.4       # mm -- box walls
FLOOR = 2.4       # mm -- box floor
BOX_R = 6.0       # mm -- outer vertical corner radius

LID_T    = 2.4    # mm -- lid top slab
LID_WALL = 2.4    # mm -- lid skirt wall
LID_CLR  = 0.7    # mm -- skirt-to-box gap per side
SKIRT    = 8.0    # mm -- skirt depth below the rim

# Snap ridges, centred on X, 45 deg flanks (no supports on either part)
SNAP_LEN    = 60.0    # mm
SNAP_BOX    = 0.6     # mm -- box ridge protrusion
SNAP_LID    = 0.6     # mm -- lid ridge protrusion
SNAP_Z      = 3.0     # mm -- box ridge centre below the rim
SNAP_PLAY   = 0.3     # mm -- vertical play when closed
SNAP_EMBED  = 0.6     # mm -- ridge base into the wall

# Hinge (all knuckle geometry is relative to the pin axis)
HINGE_LEN   = 100.0   # mm -- total knuckle span, centred on X
HINGE_SEGS  = 5       # odd: box, lid, box, lid, box
KN_R        = 4.0     # mm -- knuckle outer radius
KN_GAP      = 0.8     # mm -- knuckle to back-wall outer face
KN_TOPCLR   = 0.4     # mm -- knuckle top below the lid top face
KN_CLR      = 0.4     # mm -- axial gap between knuckles
KN_EMBED    = 0.8     # mm -- box knuckle web into the back wall
TAB_INSET   = 0.2     # mm -- lid slab tab edges inset from knuckle ends
PIN_HOLE_BOX = 2.2    # mm -- 2mm pin, snug
PIN_HOLE_LID = 2.6    # mm -- 2mm pin, free running
PIN_END     = 3.0     # mm -- closed end of the pin bore
PIN_LEN     = 95.0    # mm -- leaves room for a glue drop at the open end
STOP_DEG    = 110.0   # deg -- lid rest angle when open
CAM_R       = KN_R + 2.5   # mm -- cam lobe tip radius

BOX_RGBA    = (0.10, 0.36, 0.62, 1.0)
LID_RGBA    = (0.92, 0.92, 0.90, 1.0)

INLAY_DEPTH = 0.8     # mm -- recess depth = inlay thickness (4 layers @ 0.2)
INLAY_RGBA  = {"blue": (0.08, 0.35, 0.72, 1.0), "black": (0.05, 0.05, 0.06, 1.0),
               "red": (0.80, 0.06, 0.05, 1.0)}

if TEST_PIECE:
    INNER_L, INNER_W = 110.0, 30.0

CORNER_SEGS = 8
CIRCLE_SEGS = 48
OVERSHOOT   = 1.0     # mm -- cutters poke past the surface they cut

TRACK_LABEL = "pencil_case_test" if TEST_PIECE else "pencil_case"

EXPORT_DIR    = os.path.dirname(os.path.abspath(__file__))
EXPORT_STL    = True
EXPORT_RENDER = True
RENDER_RES    = (1600, 900)

# ----------------------------
# DERIVED
# ----------------------------
RIM = FLOOR + INNER_H
OUT_L = INNER_L + 2 * WALL
OUT_W = INNER_W + 2 * WALL
Y_WALL_OUT = INNER_W / 2 + WALL            # back wall outer face

# Pin axis, and the hinge cross-section relative to it (y back, z up)
Y_AXIS = Y_WALL_OUT + KN_R + KN_GAP
RIM_REL = KN_R + KN_TOPCLR - LID_T         # rim / lid underside
TOP_REL = RIM_REL + LID_T                  # lid top face
Z_AXIS = RIM - RIM_REL
WALL_REL = -(KN_R + KN_GAP)                # back wall outer face
TAB_END = KN_R                             # lid slab tab covers the knuckle top

LID_X = OUT_L / 2 + LID_CLR + LID_WALL
LID_Y_FRONT = -(OUT_W / 2 + LID_CLR + LID_WALL)
LID_R_FRONT = BOX_R + LID_CLR + LID_WALL

SEG_LEN = (HINGE_LEN - (HINGE_SEGS - 1) * KN_CLR) / HINGE_SEGS
SEGS = []
for i in range(HINGE_SEGS):
    a = -HINGE_LEN / 2 + i * (SEG_LEN + KN_CLR)
    SEGS.append((a, a + SEG_LEN, "box" if i % 2 == 0 else "lid"))
LID_SEGS = [s for s in SEGS if s[2] == "lid"]
BOX_SEGS = [s for s in SEGS if s[2] == "box"]
TAB_X0 = LID_SEGS[0][0] + TAB_INSET
TAB_X1 = LID_SEGS[-1][1] - TAB_INSET

# Lid ridge sits below the box ridge by the overlap plus the play
SNAP_OVERLAP = SNAP_BOX + SNAP_LID - LID_CLR
Z_SNAP_BOX = RIM - SNAP_Z
Z_SNAP_LID = Z_SNAP_BOX - SNAP_OVERLAP - SNAP_PLAY
Y_FRONT = -OUT_W / 2                       # box front face
Y_SKIRT_IN = Y_FRONT - LID_CLR             # skirt inner face

assert HINGE_SEGS % 2 == 1, "HINGE_SEGS must be odd (box knuckles at both ends)"
assert HINGE_LEN < INNER_L, "hinge wider than the box"
assert PIN_LEN < HINGE_LEN - PIN_END, "pin longer than its bore"
assert SNAP_BOX < LID_CLR and SNAP_LID < LID_CLR, "a ridge touches the opposite wall"
assert SNAP_BOX + SNAP_LID > LID_CLR, "snap ridges do not overlap"
assert SKIRT < RIM, "skirt reaches the table"
assert KN_EMBED < WALL
assert 2 * INLAY_DEPTH < LID_T, "inlays on both faces meet inside the lid"
assert 0.0 < RIM_REL, "pin axis must sit below the rim"

# ----------------------------
# 2D HELPERS
# ----------------------------
def circle(r, n=CIRCLE_SEGS, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(2 * math.pi * i / n),
             cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def convex_hull(points):
    """Andrew's monotone chain, CCW, no collinear points."""
    pts = sorted(set(points))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]

def rect(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

def corner_arc(cx, cy, r, start_deg, segs=CORNER_SEGS):
    if r <= 0:
        return [(cx, cy)]
    return [(cx + r * math.cos(math.radians(start_deg + 90 * i / segs)),
             cy + r * math.sin(math.radians(start_deg + 90 * i / segs)))
            for i in range(segs + 1)]

def rounded_rect(x0, x1, y0, y1, r_front, r_back, back_inserts=()):
    """CCW outline, front = -Y. back_inserts: extra points spliced into the
    straight back edge, ordered from +X to -X."""
    pts = []
    pts += corner_arc(x1 - r_back, y1 - r_back, r_back, 0)
    pts += list(back_inserts)
    pts += corner_arc(x0 + r_back, y1 - r_back, r_back, 90)
    pts += corner_arc(x0 + r_front, y0 + r_front, r_front, 180)
    pts += corner_arc(x1 - r_front, y0 + r_front, r_front, 270)
    return pts

def to_global_yz(pts):
    return [(Y_AXIS + y, Z_AXIS + z) for y, z in pts]

# ----------------------------
# HINGE PROFILES (axis-relative, y back, z up)
# ----------------------------
def cam_tip():
    # The tip lands on the wall face (y = WALL_REL) after opening by STOP_DEG.
    # Opening rotates points clockwise (front goes up), so the tip's final
    # angle is its start angle minus STOP_DEG.
    final = -(180.0 - math.degrees(math.acos(-WALL_REL / CAM_R)))
    start = math.radians(final + STOP_DEG)
    assert CAM_R * math.sin(math.radians(final)) < RIM_REL, "cam lands above the rim"
    return (CAM_R * math.cos(start), CAM_R * math.sin(start))

def box_knuckle_profile():
    # Knuckle + web into the back wall. The web's underside follows the
    # knuckle's 45 deg tangent, so the box prints upright without supports.
    yw = WALL_REL - KN_EMBED
    bottom = (yw, yw - KN_R * math.sqrt(2))
    return convex_hull(circle(KN_R) + [(yw, 0.0), bottom])

def lid_knuckle_profile():
    # Knuckle + cam lobe, joined to the lid slab tab through a point inside
    # the slab that stays clear of the back wall.
    return convex_hull(circle(KN_R) + [cam_tip(), (WALL_REL + 0.4, RIM_REL + 1.0)])

def tab_profile():
    return rect(WALL_REL, RIM_REL, TAB_END, TOP_REL)

def slab_profile():
    return rect(WALL_REL - 40.0, RIM_REL, WALL_REL, TOP_REL)

def wall_profile():
    return rect(WALL_REL - WALL, RIM_REL - 60.0, WALL_REL, RIM_REL)

# ----------------------------
# HINGE KINEMATICS CHECK (2D)
# ----------------------------
EPS = 1e-6

def rotate_open(pts, deg):
    a = math.radians(-deg)
    c, s = math.cos(a), math.sin(a)
    return [(y * c - z * s, y * s + z * c) for y, z in pts]

def inside_convex(p, poly):
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        if (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) <= EPS:
            return False
    return True

def segments_cross(p1, p2, q1, q2):
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = orient(q1, q2, p1), orient(q1, q2, p2)
    d3, d4 = orient(p1, p2, q1), orient(p1, p2, q2)
    return (d1 > EPS and d2 < -EPS or d1 < -EPS and d2 > EPS) and \
           (d3 > EPS and d4 < -EPS or d3 < -EPS and d4 > EPS)

def polys_overlap(a, b):
    if any(inside_convex(p, b) for p in a) or any(inside_convex(p, a) for p in b):
        return True
    for i in range(len(a)):
        for j in range(len(b)):
            if segments_cross(a[i], a[(i + 1) % len(a)], b[j], b[(j + 1) % len(b)]):
                return True
    return False

def first_collision(lid_polys, box_polys, step=0.25):
    deg = 0.0
    while deg <= 180.0:
        moved = [rotate_open(p, deg) for p in lid_polys]
        if any(polys_overlap(m, b) for m in moved for b in box_polys):
            return deg
        deg += step
    return None

def check_hinge():
    # Lid-knuckle sections: lid knuckle + tab + slab vs back wall.
    # Box-knuckle sections: slab (tab cut away) vs back wall + box knuckle.
    at_lid = first_collision([lid_knuckle_profile(), tab_profile(), slab_profile()],
                             [wall_profile()])
    at_box = first_collision([slab_profile()],
                             [wall_profile(), box_knuckle_profile()])
    print(f"  hinge: lid-knuckle sections stop at {at_lid} deg, "
          f"box-knuckle sections first contact at {at_box} deg")
    if at_lid is None or abs(at_lid - STOP_DEG) > 3.0:
        raise RuntimeError(f"stop angle {at_lid}, expected ~{STOP_DEG}")
    if at_lid == 0.0 or (at_box is not None and at_box <= at_lid):
        raise RuntimeError("hinge parts collide before the stop")

def check_front():
    # Skirt (without the ridge) must swing clear of the front wall.
    def rel(y0, z0, y1, z1):
        return rect(y0 - Y_AXIS, z0 - Z_AXIS, y1 - Y_AXIS, z1 - Z_AXIS)
    skirt = rel(Y_SKIRT_IN - LID_WALL, RIM - SKIRT, Y_SKIRT_IN, RIM)
    wall = rel(Y_FRONT, 0.0, Y_FRONT + WALL, RIM)
    hit = first_collision([skirt], [wall])
    print(f"  front: skirt/wall contact at {hit}, snap overlap {SNAP_OVERLAP:.2f} mm")
    if hit is not None:
        raise RuntimeError("skirt hits the front wall while opening")

# ----------------------------
# MESH UTILITIES
# ----------------------------
def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for block in list(bpy.data.meshes):
        bpy.data.meshes.remove(block)

def prism(name, shells, axis):
    """One mesh object from closed 2D profiles, each extruded along axis
    from a0 to a1. Shells in one call must not overlap each other."""
    def place(u, v, a):
        return {"x": (a, u, v), "y": (u, a, v), "z": (u, v, a)}[axis]
    bm = bmesh.new()
    for pts, a0, a1 in shells:
        face = bm.faces.new([bm.verts.new(place(u, v, a0)) for u, v in pts])
        ext = bmesh.ops.extrude_face_region(bm, geom=[face])
        moved = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=moved, vec=place(0.0, 0.0, a1 - a0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj

def mesh_stats(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    vol = bm.calc_volume(signed=False)
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    return vol, nonmanifold

def boolean(target, cutter, operation, label):
    before, _ = mesh_stats(target)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = target
    mod = target.modifiers.new(name="bool", type='BOOLEAN')
    mod.operation = operation
    mod.object = cutter
    mod.solver = 'EXACT'
    bpy.context.view_layer.update()
    bpy.ops.object.modifier_apply(modifier="bool")
    bpy.data.objects.remove(cutter, do_unlink=True)
    after, nonmanifold = mesh_stats(target)
    print(f"  {label}: {before / 1000:.2f} -> {after / 1000:.2f} cm3, "
          f"non-manifold edges {nonmanifold}")
    grew = after > before
    if nonmanifold or grew != (operation == 'UNION'):
        raise RuntimeError(f"boolean '{label}' failed")

def clean_mesh(obj):
    """Merge coplanar faces and re-triangulate: drops the zero-area slivers
    the booleans leave behind, which break strict watertightness checks."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.05),
                             verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()

# ----------------------------
# PARTS
# ----------------------------
def snap_ridge(name, y_face, out, height, z):
    """Triangular ridge on a wall face at y_face, pointing along out (+-1)."""
    base = y_face - out * SNAP_EMBED
    h = height + SNAP_EMBED
    profile = [(base, z - h), (y_face + out * height, z), (base, z + h)]
    return prism(name, [(profile, -SNAP_LEN / 2, SNAP_LEN / 2)], "x")

def make_box():
    box = prism("box", [(rounded_rect(-OUT_L / 2, OUT_L / 2, -OUT_W / 2, OUT_W / 2,
                                      BOX_R, BOX_R), 0.0, RIM)], "z")

    inner_r = max(BOX_R - WALL, 0.5)
    cavity = prism("box_cavity",
                   [(rounded_rect(-INNER_L / 2, INNER_L / 2, -INNER_W / 2, INNER_W / 2,
                                  inner_r, inner_r), FLOOR, RIM + OVERSHOOT)], "z")
    boolean(box, cavity, 'DIFFERENCE', "box cavity")

    boolean(box, snap_ridge("box_snap", Y_FRONT, -1, SNAP_BOX, Z_SNAP_BOX),
            'UNION', "box snap ridge")

    knuckle = to_global_yz(box_knuckle_profile())
    knuckles = prism("box_knuckles", [(knuckle, a, b) for a, b, _ in BOX_SEGS], "x")
    boolean(box, knuckles, 'UNION', "box knuckles")

    pin = prism("box_pin_hole", [(to_global_yz(circle(PIN_HOLE_BOX / 2)),
                                  -HINGE_LEN / 2 + PIN_END,
                                  HINGE_LEN / 2 + OVERSHOOT)], "x")
    boolean(box, pin, 'DIFFERENCE', "box pin hole")

    clean_mesh(box)
    return box

def inlay_solid(name, polygons, z0, z1, inside=False):
    """Traced outlines (mm, origin in the lid centre) extruded from z0 to z1,
    built directly as a closed mesh. inside: for the underside, where up is
    towards the front edge and the origin is the box centre."""
    cy = 0.0 if inside else (LID_Y_FRONT + Y_WALL_OUT) / 2
    up = -1.0 if inside else 1.0
    bm = bmesh.new()
    for poly in polygons:
        rings = [poly["outer"]] + poly["holes"]
        rings = [[(x, cy + up * y) for x, y in r] for r in rings]
        flat = [p for r in rings for p in r]
        bottom = [bm.verts.new((x, y, z0)) for x, y in flat]
        topv = [bm.verts.new((x, y, z1)) for x, y in flat]
        for tri in tessellate_polygon([[(x, y, 0.0) for x, y in r] for r in rings]):
            bm.faces.new([bottom[i] for i in tri])
            bm.faces.new([topv[i] for i in tri])
        start = 0
        for r in rings:
            n = len(r)
            for i in range(n):
                a, b = start + i, start + (i + 1) % n
                bm.faces.new([bottom[a], bottom[b], topv[b], topv[a]])
            start += n
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj

def make_inlays(lid, path, inside=False):
    """Cut outlines from a JSON file into the lid; returns {colour: inlay}."""
    with open(path) as f:
        outlines = json.load(f)
    if inside:
        z0, z1 = RIM, RIM + INLAY_DEPTH
        cut0, cut1 = z0 - OVERSHOOT, z1
    else:
        z0, z1 = RIM + LID_T - INLAY_DEPTH, RIM + LID_T
        cut0, cut1 = z0, z1 + OVERSHOOT
    inlays = {}
    for colour, polygons in outlines.items():
        cutter = inlay_solid(f"{colour}_recess", polygons, cut0, cut1, inside)
        boolean(lid, cutter, 'DIFFERENCE', f"{colour} recess")
        inlays[colour] = inlay_solid(colour, polygons, z0, z1, inside)
        _, nonmanifold = mesh_stats(inlays[colour])
        if nonmanifold:
            raise RuntimeError(f"{colour} inlay is not manifold")
    clean_mesh(lid)
    return inlays

def make_lid():
    top = RIM + LID_T
    bottom = RIM - SKIRT
    tab_y = Y_AXIS + TAB_END

    # Outline = skirt outer + one tab across the lid knuckles; square back
    # corners so the side skirts end at full thickness.
    tab = [(TAB_X1, Y_WALL_OUT), (TAB_X1, tab_y), (TAB_X0, tab_y), (TAB_X0, Y_WALL_OUT)]
    outline = rounded_rect(-LID_X, LID_X, LID_Y_FRONT, Y_WALL_OUT,
                           LID_R_FRONT, 0.0, back_inserts=tab)
    lid = prism("lid", [(outline, bottom, top)], "z")

    # Cavity runs out through the back: no skirt along the hinge side, and
    # the tab is left as slab thickness only.
    cav_x = OUT_L / 2 + LID_CLR
    cavity = prism("lid_cavity",
                   [(rounded_rect(-cav_x, cav_x, -(OUT_W / 2 + LID_CLR),
                                  tab_y + OVERSHOOT, BOX_R + LID_CLR, 0.0),
                     bottom - OVERSHOOT, RIM)], "z")
    boolean(lid, cavity, 'DIFFERENCE', "lid cavity")

    boolean(lid, snap_ridge("lid_snap", Y_SKIRT_IN, 1, SNAP_LID, Z_SNAP_LID),
            'UNION', "lid snap ridge")

    # Slots in the tab where the inner box knuckles pass through.
    inner_box = [s for s in BOX_SEGS if TAB_X0 < s[0] and s[1] < TAB_X1]
    if inner_box:
        slots = prism("tab_slots",
                      [(rect(a - KN_CLR - TAB_INSET, Y_WALL_OUT,
                             b + KN_CLR + TAB_INSET, tab_y + OVERSHOOT),
                        RIM - OVERSHOOT, top + OVERSHOOT) for a, b, _ in inner_box], "z")
        boolean(lid, slots, 'DIFFERENCE', "tab slots")

    knuckle = to_global_yz(lid_knuckle_profile())
    knuckles = prism("lid_knuckles", [(knuckle, a, b) for a, b, _ in LID_SEGS], "x")
    boolean(lid, knuckles, 'UNION', "lid knuckles")

    pin = prism("lid_pin_hole", [(to_global_yz(circle(PIN_HOLE_LID / 2)),
                                  -HINGE_LEN / 2 - OVERSHOOT,
                                  HINGE_LEN / 2 + OVERSHOOT)], "x")
    boolean(lid, pin, 'DIFFERENCE', "lid pin hole")

    clean_mesh(lid)
    return lid

def open_matrix(deg):
    pivot = mathutils.Vector((0.0, Y_AXIS, Z_AXIS))
    return (mathutils.Matrix.Translation(pivot)
            @ mathutils.Matrix.Rotation(math.radians(-deg), 4, 'X')
            @ mathutils.Matrix.Translation(-pivot))

def print_copy(obj):
    """Copy flipped 180 deg about X (a rotation, not a mirror) and dropped
    onto z=0, lid top face down. The shift is the same for lid and inlays,
    so they stay seated."""
    flip = mathutils.Matrix.Rotation(math.pi, 4, 'X')
    min_z = -(RIM + LID_T)
    c = obj.copy()
    c.data = obj.data.copy()
    c.name = f"{obj.name}_print"
    bpy.context.collection.objects.link(c)
    c.data.transform(mathutils.Matrix.Translation((0.0, 0.0, -min_z)) @ flip)
    c.data.update()
    return c

# ----------------------------
# RENDER
# ----------------------------
def setup_lighting():
    bpy.ops.object.light_add(type='SUN', location=(200, -200, 400))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.data.angle = math.radians(5)
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    world = bpy.context.scene.world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.2, 0.2, 0.2, 1.0)
    bg.inputs["Strength"].default_value = 1.0

def setup_material(obj, rgba):
    mat = bpy.data.materials.new(f"{obj.name}_mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.5
    obj.data.materials.clear()
    obj.data.materials.append(mat)

def point_camera(cam_obj, target_pos, up=mathutils.Vector((0, 1, 0))):
    direction = (target_pos - cam_obj.location).normalized()
    right = direction.cross(up).normalized()
    true_up = right.cross(direction).normalized()
    rot = mathutils.Matrix((right, true_up, -direction)).transposed().to_4x4()
    cam_obj.matrix_world = mathutils.Matrix.Translation(cam_obj.location) @ rot

def scene_bounds(objs):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ mathutils.Vector(c) for o in objs for c in o.bound_box]
    lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (lo + hi) / 2, (hi - lo).length

# label -> (visible objects, camera direction)
def render_views(shots, render_dir):
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = RENDER_RES[0]
    scene.render.resolution_y = RENDER_RES[1]
    scene.render.image_settings.file_format = 'PNG'
    setup_lighting()

    bpy.ops.object.camera_add(location=(0, 0, 0))
    cam = bpy.context.active_object
    scene.camera = cam

    all_objs = {o for objs, _ in shots.values() for o in objs}
    os.makedirs(render_dir, exist_ok=True)
    for label, (objs, direction) in shots.items():
        for o in all_objs:
            o.hide_render = o not in objs
        center, size = scene_bounds(objs)
        dir_vec = mathutils.Vector(direction).normalized()
        cam.location = center + dir_vec * size * 2.2
        up = mathutils.Vector((0, 1, 0)) if abs(dir_vec.z) > 0.9 else mathutils.Vector((0, 0, 1))
        point_camera(cam, center, up=up)
        out = os.path.join(render_dir, f"{label}.png")
        scene.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print(f"  rendered -> {out}")

# ----------------------------
# EXPORT
# ----------------------------
def export_stl(obj, path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True)
    print(f"  exported -> {path}")

# Same 3MF writer as scout-name-tags/gear_name_tag.py
def export_3mf(parts, path):
    """A 3MF is just a zip of a few XML parts — no external library needed.
    Writes every part as its own named <object>, tagged with a color via the
    materials-extension <colorgroup> (not plain core-spec <basematerials> —
    tried that first; Anycubic Slicer Next split the parts correctly but
    showed every one as plain black, so whatever it uses to preview color on
    import isn't reading basematerials' displaycolor). `parts` is a list of
    (obj, (r, g, b, a), name) with r/g/b/a in 0..1."""
    os.makedirs(os.path.dirname(path), exist_ok=True)

    colors = []
    color_index = {}

    def color_id(rgba):
        key = tuple(round(c, 4) for c in rgba)
        if key not in color_index:
            color_index[key] = len(colors)
            colors.append(key)
        return color_index[key]

    objects_xml = []
    build_items = []
    next_id = 2   # id=1 is reserved for the colorgroup resource

    for obj, rgba, name in parts:
        mesh = obj.data
        mesh.calc_loop_triangles()
        mw = obj.matrix_world

        verts_xml = "".join(
            f'<vertex x="{co.x:.5f}" y="{co.y:.5f}" z="{co.z:.5f}"/>'
            for co in (mw @ v.co for v in mesh.vertices)
        )
        tris_xml = "".join(
            f'<triangle v1="{t.vertices[0]}" v2="{t.vertices[1]}" v3="{t.vertices[2]}"/>'
            for t in mesh.loop_triangles
        )

        obj_id = next_id
        next_id += 1
        objects_xml.append(
            f'<object id="{obj_id}" name="{name}" type="model" pid="1" pindex="{color_id(rgba)}">'
            f'<mesh><vertices>{verts_xml}</vertices>'
            f'<triangles>{tris_xml}</triangles></mesh></object>'
        )
        build_items.append(f'<item objectid="{obj_id}"/>')

    colors_xml = "".join(
        f'<m:color color="#{int(r*255):02X}{int(g*255):02X}{int(b*255):02X}{int(a*255):02X}"/>'
        for (r, g, b, a) in colors
    )

    model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:m="http://schemas.microsoft.com/3dmanufacturing/material/2015/02">'
        f'<resources><m:colorgroup id="1">{colors_xml}</m:colorgroup>'
        f'{"".join(objects_xml)}</resources>'
        f'<build>{"".join(build_items)}</build></model>'
    )

    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        '</Types>'
    )

    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        '</Relationships>'
    )

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("3D/3dmodel.model", model_xml)
    print(f"  exported -> {path}")

# ----------------------------
# MAIN
# ----------------------------
def export_drawing_lid():
    out_dir = os.path.dirname(DRAWING)
    lid = make_lid()
    inlays = make_inlays(lid, DRAWING)
    if MESSAGE:
        inlays.update(make_inlays(lid, MESSAGE, inside=True))
    parts = [(print_copy(lid), LID_RGBA, "lid")]
    parts += [(print_copy(o), INLAY_RGBA[c], c) for c, o in inlays.items()]
    export_3mf(parts, os.path.join(out_dir, "lid.3mf"))
    for o, _, _ in parts:
        bpy.data.objects.remove(o, do_unlink=True)
    setup_material(lid, LID_RGBA)
    for c, o in inlays.items():
        setup_material(o, INLAY_RGBA[c])
    objs = [lid, *inlays.values()]
    render_views({"lid_top": (objs, (0.001, -0.3, 1.0)),
                  "lid_iso": (objs, (0.4, -1.0, 1.0))}, out_dir)
    box = make_box()
    setup_material(box, BOX_RGBA)
    for o in objs:
        o.matrix_world = open_matrix(STOP_DEG)
    render_views({"open": ([box, *objs], (0.25, -1.0, 0.55))}, out_dir)
    print("Done.")

def main():
    print(f"{TRACK_LABEL}: box {OUT_L:.1f} x {OUT_W:.1f} x {RIM:.1f} mm, "
          f"lid top {2 * LID_X:.1f} x {Y_WALL_OUT - LID_Y_FRONT:.1f} mm, "
          f"closed {2 * LID_X:.1f} x {Y_AXIS + KN_R - LID_Y_FRONT:.1f} x {RIM + LID_T:.1f} mm, "
          f"pin {PIN_LEN:.0f} mm")
    check_hinge()
    check_front()

    clear_scene()
    if DRAWING:
        export_drawing_lid()
        return
    box = make_box()
    lid = make_lid()
    lid_print = print_copy(lid)

    if EXPORT_STL:
        export_stl(box, os.path.join(EXPORT_DIR, f"{TRACK_LABEL}_box.stl"))
        export_stl(lid_print, os.path.join(EXPORT_DIR, f"{TRACK_LABEL}_lid.stl"))

    if EXPORT_RENDER:
        lid_open = lid.copy()
        lid_open.name = "lid_open"
        bpy.context.collection.objects.link(lid_open)
        lid_open.matrix_world = open_matrix(STOP_DEG)
        setup_material(box, BOX_RGBA)
        for o in (lid, lid_print):   # lid_open shares lid's mesh data
            setup_material(o, LID_RGBA)
        render_views({
            "1_closed_iso": ([box, lid], (0.6, -1.0, 0.6)),
            "2_open_iso": ([box, lid_open], (0.6, -1.0, 0.7)),
            "3_open_side": ([box, lid_open], (1.0, 0.0, 0.05)),
            "4_closed_back": ([box, lid], (0.5, 1.0, 0.45)),
            "5_lid_print": ([lid_print], (0.6, -1.0, 0.8)),
        }, os.path.join(EXPORT_DIR, f"renders_{TRACK_LABEL}"))

    print("Done.")

if __name__ == "__main__":
    main()
