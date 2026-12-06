# Teapot silhouette for the tea-stand lid inlay, drawn from primitives:
# body ellipse on a foot, lid brim + dome + knob (separated from the body by
# a gap line), curved tapering spout, ring handle. Writes the outline as
# contours normalized to the ink bounding box, plus a preview PNG.
#
# Runs in a regular Python with shapely + matplotlib (not inside Blender):
#   python3 draw_teapot.py
#
# Output format: {"aspect": w/h, "polygons": [{"outer": [[x, y], ...],
# "holes": [[[x, y], ...], ...]}]}, x and y in 0..1 of the ink bbox, y up,
# rings without a repeated closing point.

import json
import math
import os

from shapely.geometry import LineString, Polygon, box
from shapely.affinity import scale, translate
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(HERE, "teapot_contours.json")
OUT_PNG = os.path.join(HERE, "teapot_preview.png")

# All shape coordinates in teapot units: about 1.0 tall, y up.
SMOOTH = 0.012        # round-off radius for the unioned outline
SIMPLIFY = 0.002      # outline simplification tolerance

def ellipse(cx, cy, rx, ry, n=128):
    pts = [(cx + rx * math.cos(2 * math.pi * i / n),
            cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return Polygon(pts)

def bezier(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts

def tapered_stroke(centerline, w_start, w_end):
    """Polygon around a polyline, width blending linearly from w_start to
    w_end, with square ends."""
    left, right = [], []
    n = len(centerline)
    for i, (x, y) in enumerate(centerline):
        x0, y0 = centerline[max(i - 1, 0)]
        x1, y1 = centerline[min(i + 1, n - 1)]
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        half = (w_start + (w_end - w_start) * i / (n - 1)) / 2
        left.append((x + nx * half, y + ny * half))
        right.append((x - nx * half, y - ny * half))
    return Polygon(left + right[::-1])

def teapot():
    body = ellipse(0.0, 0.40, 0.40, 0.34).intersection(box(-1, 0.10, 1, 1))
    foot = box(-0.20, 0.04, 0.20, 0.12).buffer(0.015)

    spout = tapered_stroke(bezier((0.26, 0.30), (0.55, 0.28), (0.58, 0.58), (0.78, 0.68)),
                           0.17, 0.055)

    ring = ellipse(-0.42, 0.44, 0.20, 0.19).difference(ellipse(-0.42, 0.44, 0.13, 0.12))
    handle = ring.intersection(box(-1, 0, -0.25, 1))

    pot = unary_union([body, foot, spout, handle])

    brim = box(-0.26, 0.79, 0.26, 0.83).buffer(0.015)
    dome = ellipse(0.0, 0.83, 0.20, 0.11).intersection(box(-1, 0.83, 1, 2))
    knob = ellipse(0.0, 0.975, 0.045, 0.045)
    lid = unary_union([brim, dome, knob])

    shape = unary_union([pot, lid]).buffer(SMOOTH).buffer(-SMOOTH)
    return shape.simplify(SIMPLIFY)

def normalize(shape):
    x0, y0, x1, y1 = shape.bounds
    w, h = x1 - x0, y1 - y0
    shape = scale(translate(shape, -x0, -y0), 1 / w, 1 / h, origin=(0, 0))
    return shape, w / h

def ring_pts(ring):
    return [[round(x, 6), round(y, 6)] for x, y in list(ring.coords)[:-1]]

def main():
    shape = teapot()
    assert shape.is_valid, "teapot outline is not a valid polygon set"
    shape, aspect = normalize(shape)
    polys = list(shape.geoms) if shape.geom_type == "MultiPolygon" else [shape]

    data = {"aspect": round(aspect, 6), "polygons": [
        {"outer": ring_pts(p.exterior), "holes": [ring_pts(r) for r in p.interiors]}
        for p in polys]}
    with open(OUT_JSON, "w") as f:
        json.dump(data, f)
    print(f"  {len(polys)} polygons, "
          f"{sum(len(p.interiors) for p in polys)} holes, aspect {aspect:.3f}")
    print(f"  wrote -> {OUT_JSON}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6, 6 / aspect))
    def xy(ring):
        xs, ys = ring.xy
        return [x * aspect for x in xs], list(ys)
    for p in polys:
        ax.fill(*xy(p.exterior), color="#2f5d50")
        for r in p.interiors:
            ax.fill(*xy(r), color="white")
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(OUT_PNG, dpi=150, bbox_inches="tight")
    print(f"  wrote -> {OUT_PNG}")

if __name__ == "__main__":
    main()
