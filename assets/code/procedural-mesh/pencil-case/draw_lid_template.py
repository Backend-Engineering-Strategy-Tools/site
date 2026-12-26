# Drawing template for the pencil case lid: A4 landscape, lid outline at 1:1.
# The four corner squares have known positions, so a scan or phone photo can
# be straightened and scaled before the drawing is traced.
#
# Lid dimensions follow pencil_case.py (LID_X, LID_Y_FRONT, LID_R_FRONT).
#
# Run: python3 draw_lid_template.py

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

PAGE_W, PAGE_H = 297.0, 210.0      # mm -- A4 landscape
LID_W, LID_D = 221.0, 87.9         # mm -- lid top face
LID_R = 9.1                        # mm -- front corner radius
DRAW_W, DRAW_D = 205.0, 72.0       # mm -- drawing area
MARK_DX, MARK_DY = 250.0, 112.0    # mm -- corner square centre spacing
MARK = 6.0                         # mm -- corner square side
CX, CY = PAGE_W / 2, 105.0         # mm -- lid centre on the page

GREY = "#9a9a9a"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "../../../../content/garage/pencil-case"))

fig = plt.figure(figsize=(PAGE_W / 25.4, PAGE_H / 25.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, PAGE_W)
ax.set_ylim(0, PAGE_H)
ax.axis("off")

def text(x, y, s, size=12, **kw):
    ax.text(x, y, s, fontsize=size, ha=kw.pop("ha", "center"), va="center", **kw)

# Lid outline: square corners at the hinge, rounded at the front
x0, x1 = CX - LID_W / 2, CX + LID_W / 2
y0, y1 = CY - LID_D / 2, CY + LID_D / 2
arc = lambda cx, cy, a: [(cx + LID_R * math.cos(math.radians(a + 9 * i)),
                          cy + LID_R * math.sin(math.radians(a + 9 * i))) for i in range(11)]
pts = ([(x1, y1), (x0, y1)] + arc(x0 + LID_R, y0 + LID_R, 180)
       + arc(x1 - LID_R, y0 + LID_R, 270) + [(x1, y1)])
ax.plot(*zip(*pts), color=GREY, lw=1.2)
ax.add_patch(Rectangle((CX - DRAW_W / 2, CY - DRAW_D / 2), DRAW_W, DRAW_D,
                       fill=False, ec=GREY, lw=0.8, ls=(0, (4, 4))))

for sx in (-1, 1):
    for sy in (-1, 1):
        ax.add_patch(Rectangle((CX + sx * MARK_DX / 2 - MARK / 2,
                                CY + sy * MARK_DY / 2 - MARK / 2), MARK, MARK,
                               fc="black", ec="none"))

text(CX, 195, "Rita locket till ditt pennskrin", 24, weight="bold")
text(CX, 182, "Rita innanför den streckade linjen. Använd tjocka tuschpennor, högst 3 färger.", 13)
text(CX, y1 + 5, "Baksida (gångjärn)", 10, color="#666666")
text(CX, y0 - 5, "Framsida (här öppnas locket)", 10, color="#666666")

text(CX, 38, "Fyll i formerna helt. Det du lämnar vitt får lockets egen färg.", 12)
text(CX, 30, "Rita inte på de svarta rutorna, och ha med alla fyra om du fotar pappret.", 12)
ax.plot([CX - 50, CX + 50], [17, 17], color="black", lw=1)
for x in (CX - 50, CX + 50):
    ax.plot([x, x], [15, 19], color="black", lw=1)
text(CX, 11.5, "Till dig som skriver ut: välj 100 % / verklig storlek. Linjen ska vara 10 cm.",
     9, color="#666666")

fig.savefig(os.path.join(OUT, "lid_template.pdf"))
fig.savefig(os.path.join(OUT, "lid_template.png"), dpi=130)
