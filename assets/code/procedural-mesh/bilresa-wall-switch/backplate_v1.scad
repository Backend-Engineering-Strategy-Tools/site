// BILRESA wall switch — backplate v1
// Merges the designer's enclosure and base (MakerWorld 2712956, MatejB) into
// one screw-mounted part — NOT a from-scratch part. The original is two
// pieces: a tray (85.2 square, r4 corners, 80.4 pocket, 0.4 mm floor lip
// around a 60.4 square opening) and an 80.2 square base that drops into it,
// carrying both PCBs and the fulcrum rib the caps clip onto. This version:
//   1. places the base in the tray unrotated (rib horizontal on the wall)
//      and fills the 0.4 mm opening under it and the 0.1 mm gap around it,
//      so the result is one solid part with a flat back
//   2. cuts two horizontal slots at the flush-box screw spacing (DIN 49073-1,
//      60 mm c/c), slotted ±SLOT_TRAVEL along the rib for box tolerance
//   3. counterbores each slot from the front down through the rib to a seat
//      just above the wall face; the screw is driven with the caps off
// At the screw points the rib (y ±1.75, 9.9 high) and its shoulders (4.4
// high, out to y ±8) are solid; the counterbore stays inside that zone and
// clear of the PCB pockets. The caps' jaws straddle the rib at y ±2.5..5.5
// and hang above the shoulders, so they clear the screw heads.
//
// Source STLs live in input/bilresa/ (gitignored, Standard Digital File
// License); the rendered STL is gitignored for the same reason.
//
// Render: openscad --backend Manifold -o backplate_v1.stl backplate_v1.scad

$fn = 64;

// ----------------------------
// CONFIG (all mm)
// ----------------------------
SRC_DIR = "../../../../input/bilresa/";
ENCLOSURE_SRC    = str(SRC_DIR, "IKEA BILRESA wall enclosure.stl");
ENCLOSURE_CENTER = [10.0, -22.95];   // measured XY center of the source STL
ENCLOSURE_BOTTOM = -9.4;             // measured Z of its wall-side face
BASE_SRC         = str(SRC_DIR, "IKEA BILRESA Wall four Base.stl");
BASE_CENTER      = [-1.0, -22.95];
BASE_BOTTOM      = -9.4;

OUTER       = 85.2;   // enclosure outer square
CORNER_R    = 4.0;    // enclosure outer corner radius
POCKET      = 80.4;   // enclosure inner pocket
LIP         = 0.4;    // enclosure floor lip; base sits on top of it
BASE_EDGE_H = 4.4;    // base height at its outer edge (rib excepted)

C2C         = 60.0;   // DIN 49073-1 device screw spacing
SLOT_TRAVEL = 2.0;    // each slot spans C2C ± this, along the rib

SHANK_D     = 3.8;    // clearance for M3.5
CBORE_D     = 7.8;    // ISO 7045 M3.5 pan head dk 7.0 / DIN 965 dk 7.3, + clearance
SEAT_Z      = 1.6;    // material under the screw head, from the wall face

SOLID_HALF_Y = 8.0;   // rib + shoulders are solid out to this |y| at the screw points
MIN_FLOOR    = 0.63;  // thinnest base floor (battery cradle bottom)
// ~1.75 square through-holes in the base floor, one per PCB pocket; purpose
// unknown (PCB push-out or component clearance), kept open through the back fill
BASE_HOLES   = [[-9.5, 23.0], [-9.5, -23.0]];
BASE_HOLE    = 1.8;

// battery cradle ribs, 4 per PCB pocket: 44.0 long (x -21..+23), 1.5 wide,
// 7.85 high. The BILRESA PCB is not flat and its ends bear on the rib ends,
// so each rib is cut down to the shoulder for RIB_TRIM at both ends.
RIB_Y        = [8.0, 19.25, 27.0, 38.25, -8.0, -19.25, -27.0, -38.25];
RIB_X        = [-21.0, 23.0];
RIB_W        = 1.5;
RIB_TRIM     = 5.0;
OVERLAP      = 0.2;   // fills reach this far into neighbours — coincident faces leave cracks

// ----------------------------
// SANITY CHECKS
// ----------------------------
assert(OVERLAP < MIN_FLOOR, "back fill would show through the thinnest base floor");
assert(SEAT_Z >= 1.2,"under 1.2 mm of material under the screw head");
assert(CBORE_D / 2 < SOLID_HALF_Y - 2, "counterbore leaves under 2 mm before the PCB pockets");
assert(C2C / 2 + SLOT_TRAVEL + CBORE_D / 2 < POCKET / 2 - 1, "counterbore runs into the enclosure wall");

// ----------------------------
// GEOMETRY
// ----------------------------
module rounded_square(size, r) {
    offset(r) square(size - 2 * r, center = true);
}

module slot_x(x0, x1) {
    hull() {
        translate([x0, 0, 0]) children();
        translate([x1, 0, 0]) children();
    }
}

module enclosure() {
    translate([-ENCLOSURE_CENTER[0], -ENCLOSURE_CENTER[1], -ENCLOSURE_BOTTOM])
        import(ENCLOSURE_SRC);
}

module base() {
    translate([-BASE_CENTER[0], -BASE_CENTER[1], LIP - BASE_BOTTOM])
        import(BASE_SRC);
}

// flat back: fills the 60.4 opening under the base
module back_fill() {
    linear_extrude(LIP + OVERLAP)
        difference() {
            rounded_square(OUTER, CORNER_R);
            for (p = BASE_HOLES) translate(p) square(BASE_HOLE, center = true);
        }
}

// fills the 0.1 mm clearance between base and pocket wall
module gap_fill() {
    translate([0, 0, LIP]) linear_extrude(BASE_EDGE_H)
        difference() {
            square(POCKET + 2 * OVERLAP, center = true);
            square(POCKET - 1, center = true);
        }
}

// above the shoulder, the cut box only meets the rib: the neighbouring
// cradle walls and flat zones are all lower
module rib_trim() {
    for (y = RIB_Y, x = RIB_X) {
        inward = (x < 0) ? 1 : -1;
        x0 = min(x - inward, x + inward * RIB_TRIM);
        translate([x0, y - RIB_W / 2 - 0.5, LIP + BASE_EDGE_H])
            cube([RIB_TRIM + 1, RIB_W + 1, 10]);
    }
}

module screw_cut(side) {
    x0 = side * (C2C / 2 - SLOT_TRAVEL);
    x1 = side * (C2C / 2 + SLOT_TRAVEL);
    // separate hulls — one hull over both profiles would taper the shank
    slot_x(x0, x1) translate([0, 0, -1]) cylinder(d = SHANK_D, h = SEAT_Z + 2);
    slot_x(x0, x1) translate([0, 0, SEAT_Z]) cylinder(d = CBORE_D, h = 20);
}

difference() {
    union() {
        enclosure();
        base();
        back_fill();
        gap_fill();
    }
    screw_cut(-1);
    screw_cut(1);
    rib_trim();
}
