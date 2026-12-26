# Text outlines for the inside of the pencil case lid, same JSON format as
# trace_drawing.py: mm, x right, y up, origin in the text centre.
#
# Run: python3 draw_message.py "<text>" <colour> <out.json>

import json
import sys

from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely.affinity import scale, translate
from shapely.geometry import Polygon

FONT = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
WIDTH = 165.0      # mm

text, colour, out = sys.argv[1:4]
shape = Polygon()
for ring in sorted((Polygon(r) for r in TextPath((0, 0), text, size=100,
                    prop=FontProperties(fname=FONT)).to_polygons() if len(r) > 3),
                   key=lambda p: -p.area):
    shape = shape.symmetric_difference(ring.buffer(0))
x0, y0, x1, y1 = shape.bounds
k = WIDTH / (x1 - x0)
shape = scale(translate(shape, -(x0 + x1) / 2, -(y0 + y1) / 2), k, k, origin=(0, 0)).simplify(0.02)
polys = list(getattr(shape, "geoms", [shape]))
with open(out, "w") as f:
    json.dump({colour: [{"outer": [list(c) for c in p.exterior.coords[:-1]],
                         "holes": [[list(c) for c in h.coords[:-1]] for h in p.interiors]}
                        for p in polys]}, f)
print(f"{len(polys)} shapes, {WIDTH:.0f} x {(y1 - y0) * k:.1f} mm")
