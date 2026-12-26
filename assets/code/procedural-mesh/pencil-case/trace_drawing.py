# Traces a photographed lid drawing into per-colour outlines for
# pencil_case.py: straighten the photo from four known corners, split it into
# blue / black, drop pencil lines and smudges, trace and smooth.
#
# Output coordinates are mm on the lid top: x right, y towards the hinge,
# origin in the lid centre.
#
# Run: python3 trace_drawing.py <photo> <out_dir> x,y x,y x,y x,y
#   corners in photo pixels, in the order they have on the lid:
#   hinge-left hinge-right front-right front-left

import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage
from shapely.geometry import Polygon
from shapely.ops import unary_union
from skimage import color, measure, morphology, transform

LID_W, LID_D = 221.0, 87.9     # mm -- lid top face (pencil_case.py)
PX = 10                        # px per mm in the straightened image
MIN_AREA = 12.0                # mm2 -- smaller blobs are pencil marks
MIN_HOLE = 1.0                 # mm2 -- smaller holes are pen gaps
SMOOTH = 0.25                  # mm -- outline smoothing
MIN_FEATURE = 0.5              # mm -- thinner strokes and gaps are removed
GAP_W = 0.8                    # mm -- thin gaps in black are widened to this
GAP_LEN = 6.0                  # mm -- shorter light streaks are pen texture
RGB = {"blue": (21, 89, 183), "black": (25, 25, 28)}


def straighten(photo, corners):
    img = np.asarray(ImageOps.exif_transpose(Image.open(photo)).convert("RGB")) / 255.0
    w, h = int(LID_W * PX), int(LID_D * PX)
    dst = np.array([(0, 0), (w, 0), (w, h), (0, h)], float)
    tf = transform.ProjectiveTransform()
    tf.estimate(dst, np.array(corners, float))
    out = transform.warp(img, tf, output_shape=(h, w), order=1)
    # Even out the light: divide by the local paper brightness
    small = transform.resize(out, (h // 10, w // 10), anti_aliasing=True)
    paper = np.stack([ndimage.gaussian_filter(ndimage.percentile_filter(
        small[..., c], 90, size=45), 6) for c in range(3)], -1)
    return np.clip(out / transform.resize(paper, out.shape), 0, 1)


def masks(img):
    lab = color.rgb2lab(ndimage.gaussian_filter(img, (1.5, 1.5, 0)))
    L, b = lab[..., 0], lab[..., 2]
    blue = b < -18
    black = (L < 42) & ~blue
    # Dark pixels on or beside blue are pencil under the felt pen
    lbl, n = ndimage.label(black)
    big = ndimage.sum(black, lbl, range(1, n + 1)) / PX ** 2 >= MIN_AREA
    black_big = np.isin(lbl, np.flatnonzero(big) + 1)
    blue |= black & ~black_big & ndimage.binary_dilation(blue, iterations=4)
    return {"blue": blue, "black": black_big}


def thin_gaps(img, black):
    """Narrow paper-coloured lines inside a black shape: lighter than their
    surroundings, long, widened to a printable GAP_W around their centreline."""
    L = color.rgb2lab(ndimage.gaussian_filter(img, (0.7, 0.7, 0)))[..., 0]
    body = morphology.binary_closing(np.pad(black, 40), morphology.disk(12))[40:-40, 40:-40]
    ridge = morphology.white_tophat(L, morphology.disk(7)) > 13
    ridge = morphology.binary_closing(ridge & body, morphology.disk(2))
    # Pen strokes run across a gap here and there: bridge along the lid depth
    ridge = morphology.binary_closing(ridge, np.ones((25, 1), bool)) & body
    line = morphology.skeletonize(ridge)
    lbl, n = ndimage.label(line, np.ones((3, 3)))
    size = ndimage.sum(line, lbl, range(1, n + 1)) / PX
    line = np.isin(lbl, np.flatnonzero(size >= GAP_LEN) + 1)
    return ndimage.distance_transform_edt(~line) <= GAP_W * PX / 2


def clean(mask):
    disk = morphology.disk(3)
    mask = morphology.binary_closing(mask, disk)
    mask = morphology.binary_opening(mask, disk)
    mask = morphology.remove_small_objects(mask, int(MIN_AREA * PX ** 2))
    return morphology.remove_small_holes(mask, int(MIN_HOLE * PX ** 2))


def outlines(mask):
    field = ndimage.gaussian_filter(np.pad(mask, 5).astype(float), SMOOTH * PX)
    rings = [Polygon([((x - 4.5) / PX - LID_W / 2, LID_D / 2 - (y - 4.5) / PX)
                      for y, x in c]) for c in measure.find_contours(field, 0.5) if len(c) > 8]
    rings.sort(key=lambda p: -p.area)
    shape = Polygon()
    for r in rings:                      # nested rings alternate solid / hole
        shape = shape.symmetric_difference(r.buffer(0))
    r = MIN_FEATURE / 2
    shape = shape.buffer(-r).buffer(2 * r).buffer(-r).simplify(0.04)
    polys = getattr(shape, "geoms", [shape])
    return [p for p in polys if p.area >= MIN_AREA]


def main():
    photo, out_dir = sys.argv[1:3]
    corners = [tuple(map(float, a.split(","))) for a in sys.argv[3:7]]
    img = straighten(photo, corners)
    Image.fromarray((img * 255).astype("uint8")).save(os.path.join(out_dir, "straightened.png"))

    data, scale = {}, 8
    preview = Image.new("RGB", (int(LID_W * scale), int(LID_D * scale)), "white")
    d = ImageDraw.Draw(preview)
    px = lambda ring: [((x + LID_W / 2) * scale, (LID_D / 2 - y) * scale) for x, y in ring]
    shapes = {}
    layers = masks(img)
    gaps = thin_gaps(img, layers["black"])
    for name, mask in layers.items():
        mask = clean(mask)
        if name == "black":
            mask &= ~gaps
        polys = outlines(mask)
        shapes[name] = unary_union(polys)
        for p in polys:
            d.polygon(px(p.exterior.coords), fill=RGB[name])
            for h in p.interiors:
                d.polygon(px(h.coords), fill="white")
        data[name] = [{"outer": [list(c) for c in p.exterior.coords[:-1]],
                       "holes": [[list(c) for c in h.coords[:-1]] for h in p.interiors]}
                      for p in polys]
        b = shapes[name].bounds
        print(f"{name}: {len(polys)} shapes, holes {[len(p.interiors) for p in polys]}, "
              f"{shapes[name].area:.0f} mm2, bounds {[round(v, 1) for v in b]}")
    names = list(shapes)
    assert shapes[names[0]].intersection(shapes[names[1]]).area == 0, "colours overlap"
    preview.save(os.path.join(out_dir, "traced.png"))
    with open(os.path.join(out_dir, "drawing.json"), "w") as f:
        json.dump(data, f)


if __name__ == "__main__":
    main()
