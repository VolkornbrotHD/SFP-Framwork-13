"""SFP+ card for Framework 13: enclosure, boards and part envelopes.

Run in FreeCAD 1.1 (Macro > Execute, or freecadcmd build_enclosure.py).
Creates a NEW document SFP_Card_Enclosure and writes FCStd, STEP and STL next to
this file. It never touches other open documents.

Card coordinates in mm (same as Rev 12): x 0..30 width, y 0 = laptop side face,
+y towards the USB-C plug, z 0 = underside of a standard Framework card.

In-slot shape (rails, latch pockets, USB-C opening, card lid) follows Framework's
ExpansionCard.scad, (c) 2021 Nirav Patel / Framework Computer, CC BY 4.0, modified.
"""
import os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

try:
    OUT = os.path.dirname(os.path.abspath(__file__))
except NameError:
    OUT = "/home/leia/Cloude/SFP-Framwork-13/mechanical"

# ---------------------------------------------------------------- parameters
# status: [F] Framework, [K] KiCad footprint, [G] Gowin UG983, [H] HCTL drawings, [R] repo, [?] unverified
W = 30.0                 # [R] maximum width in the slot
FLOOR_BOT, FLOOR = -2.0, -1.0   # [R] 2 mm downward extension, 1 mm floor in the slot
FLOOR_OUT = 2.0                 # floor outside the laptop: thicker, so the pocket is less deep
MAIN_Z, MAIN_T = 3.05, 0.8      # [F] board height, [R] thickness
STACK = 1.5                     # DF40C-60 mated height: J2 on the mainboard's top, P2 on the daughterboard's underside
DB_T = 1.6                      # daughterboard thickness; HCTL cage asks for 1.57 or more
DB_BOT = MAIN_Z + MAIN_T + STACK   # daughterboard sits above a tongue of the mainboard, outside the laptop
DB_TOP = DB_BOT + DB_T
FPGA_H = 1.35                   # [G] MG132 maximum height (1.27 nominal); 0.5 mm Minus Pad Extreme 2 below it
FPGA_PAD = 0.30                 # gap to the heat block at maximum height
U1_H = 0.982                    # ASM2464PD maximum height, from the research notes
U1_PAD = 0.7                    # compressed gap for a 1.0 mm thermal pad
CAGE_L, CAGE_OVER = 48.7, 7.1   # [H] HCTL HC-SFP-01L (C2897292): length, overhang past the board edge
CAGE_W, CAGE_H = 14.6, 9.7      # [H] body; 15.6 x 10.55 over the springs
MOUTH_W, MOUTH_LOW, MOUTH_HIGH = 15.25, 0.4, 10.0   # [H] bezel opening, relative to the board top
CAGE_KEEPOUT = 16.25            # [H] no parts beside the cage within this width
CAGE_REAR = -3.0                # leaves 1.2 mm of board behind the last cage posts
FRONT = CAGE_REAR - CAGE_L
CAGE_POST = 3.0                 # [H] post length from the cage seat
PIN_BELOW = CAGE_POST - DB_T    # untrimmed
TOP = DB_TOP + MOUTH_HIGH     # underside of the outer lid
LID_T = 1.5
TOOL_R = 1.6                    # inside corner radius of the tub, for a 3 mm end mill
CORNER = 1.5                    # corner chamfer on boards and card lid to clear that radius
DB_FRONT = CAGE_REAR - (CAGE_L - CAGE_OVER)
USB_Z = 3.515                   # [F] USB-C opening centre
PLUG_TIP = 38.6                 # [?] plug tip position
# (x, y, screw) positions
M2 = [(3.4, FRONT + 3.5), (26.6, FRONT + 3.5), (3.3, -2.9), (26.7, -2.9)]
DB_SCREWS = [(3.6, -42.2), (26.4, -42.2), (3.6, -8.3), (26.4, -8.3)]   # M2x4 pan head, daughterboard
MB_SCREWS = [(4.1, 14.5), (25.9, 8.5), (25.9, 23.8)]                    # M2x3 pan head, mainboard
TONGUE = (9.0, 21.0, -19.4)     # mainboard tongue under the daughterboard: x from, x to, end
J2_BOX = (13.31, -18.85, 16.69, -4.25)   # DF40 envelope, long side along y, between the cage posts
HEAD_D, HEAD_H = 4.0, 1.6       # M2 pan head, ISO 7045
M16 = [(4.0, 28.4), (26.0, 28.4)]

DOC = "SFP_Card_Enclosure"
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)


# ------------------------------------------------------------------- helpers
def box(name, x0, y0, z0, x1, y1, z1):
    o = doc.addObject("Part::Box", name)
    o.Length, o.Width, o.Height = x1 - x0, y1 - y0, z1 - z0
    o.Placement.Base = V(x0, y0, z0)
    return o


def cyl(name, x, y, z0, z1, d):
    o = doc.addObject("Part::Cylinder", name)
    o.Radius, o.Height = d / 2.0, z1 - z0
    o.Placement.Base = V(x, y, z0)
    return o


def feat(name, shape):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    return o


def fuse(name, objs):
    o = doc.addObject("Part::MultiFuse", name)
    o.Shapes = objs
    return o


def cut(name, a, b):
    o = doc.addObject("Part::Cut", name)
    o.Base, o.Tool = a, b
    return o


def prism(points, y0, y1):
    w = Part.makePolygon([V(x, y0, z) for x, z in points + points[:1]])
    return Part.Face(w).extrude(V(0, y1 - y0, 0))


def csk(name, x, y, z_top, thick, d_head, d_hole):
    """Through hole with a 90 degree countersink, flush at z_top."""
    h = (d_head - d_hole) / 2.0
    s = Part.makeCylinder(d_hole / 2.0, thick + 1, V(x, y, z_top - thick - 0.5))
    s = s.fuse(Part.makeCone(d_hole / 2.0, d_head / 2.0, h, V(x, y, z_top - h)))
    s = s.fuse(Part.makeCylinder(d_head / 2.0, 0.5, V(x, y, z_top)))
    return feat(name, s)


def capsule(y0, y1, w, h, zc):
    r = h / 2.0
    s = Part.makeBox(w - h, y1 - y0, h, V(15 - (w - h) / 2, y0, zc - r))
    for x in (15 - (w - h) / 2, 15 + (w - h) / 2):
        s = s.fuse(Part.makeCylinder(r, y1 - y0, V(x, y0, zc), V(0, 1, 0)))
    return s.removeSplitter()


def rail_tool():
    """Framework side rail and latch pocket, left side."""
    s = prism([(.81, 3.93), (-.566, 2.479), (-2.017, 3.855), (-1.642, 4.25), (.81, 4.25)], 1.5, 32.0)
    s = s.fuse(Part.makeBox(1.75, 4.16, 1.75, V(.05, 27.94, 2.5)))
    s = s.fuse(Part.makeBox(1.9, 2.67, 2.85, V(-.1, 27.94, 1.4)))

    def sq(h, y):
        c = [(-h, -h), (h, -h), (h, h), (-h, h), (-h, -h)]
        return Part.makePolygon([V(.925 + a, y, 3.375 + b) for a, b in c])
    return s.fuse(Part.makeLoft([sq(.875, 31.0), sq(1.615, 32.0)], True))


# ----------------------------------------------------------------------- tub
solid = fuse("Tub_outside", [
    box("Slot_body", 0, 0, 0, W, 32, 6.8),
    box("Bottom_extension", 0, 0, FLOOR_BOT, W, 28, 0.01),
    box("Outer_body", 0, FRONT, FLOOR_BOT, W, 0.01, TOP)])

rail = rail_tool()
slots = Part.makeCompound([Part.makeBox(32, 2.5, 5, V(-1, -42.5 + i * 7, DB_TOP + 2)) for i in range(5)])
usb = capsule(29.6, 33, 8.49, 2.63, USB_Z).fuse(Part.makeBox(8.49, 3.4, 5, V(10.755, 29.6, USB_Z)))
hollow = fuse("Tub_cavity", [
    box("Slot_cavity_top", 1.5, 1.5, 1.5, 28.5, 30.5, 7),
    box("Slot_cavity_low", 1.5, 1.5, FLOOR, 28.5, 27.0, 1.6),
    box("Outer_cavity", 1.2, FRONT + 5, FLOOR_OUT, 28.8, -1.2, TOP + 1),
    box("Board_passage", 6.1, -1.3, FLOOR_OUT, 23.9, 1.6, TOP + 1),
    box("Cage_mouth", 15 - MOUTH_W / 2, FRONT - 1, DB_TOP - MOUTH_LOW, 15 + MOUTH_W / 2, FRONT + 5.1, TOP + 1),
    box("Slot_end_step", -1, 28.8, -.01, 31, 33, 0.6),
    feat("USB_C_opening", usb),
    feat("Cooling_slots", slots)])

inside = fuse("Tub_supports", [
    box("Main_rail_L", 1.4, 8, FLOOR - .01, 3.15, 22, MAIN_Z),
    box("Main_rail_R", 26.85, 6.2, FLOOR - .01, 28.6, 27.1, MAIN_Z),
    box("Main_screw_block_L", 1.4, 12.0, FLOOR - .01, 6.5, 17.0, MAIN_Z),
    box("Main_screw_block_R1", 23.9, 6.2, FLOOR - .01, 28.6, 10.9, MAIN_Z),
    box("Main_screw_block_R2", 24.1, 21.4, FLOOR - .01, 28.6, 27.1, MAIN_Z),
    box("Daughter_screw_block_FL", 1.1, DB_FRONT - .3, FLOOR_OUT - .01, 6.1, -39.7, DB_BOT),
    box("Daughter_screw_block_FR", 23.9, DB_FRONT - .3, FLOOR_OUT - .01, 28.9, -39.7, DB_BOT),
    box("Daughter_screw_block_RL", 1.1, -10.8, FLOOR_OUT - .01, 6.1, -5.6, DB_BOT),
    box("Daughter_screw_block_RR", 23.9, -10.8, FLOOR_OUT - .01, 28.9, -5.6, DB_BOT),
    box("Bridge_heat_block", 10, 12, FLOOR - .01, 20, 22, MAIN_Z - U1_H - U1_PAD),
    box("Daughter_ledge_L", 1.1, DB_FRONT - .3, FLOOR_OUT - .01, 2.35, -5.6, DB_BOT),
    box("Daughter_ledge_R", 27.65, DB_FRONT - .3, FLOOR_OUT - .01, 28.9, -5.6, DB_BOT),
    box("Tongue_support", 11, -29.5, FLOOR_OUT - .01, 19, 1.49, MAIN_Z),
    box("FPGA_heat_block", 11, -29.5, MAIN_Z - .01, 19, -21.5, DB_BOT - FPGA_H - FPGA_PAD),
    box("Card_lid_post_L", 1.4, 27.0, 0.61, 5.9, 30.6, 5.3),
    box("Card_lid_post_R", 24.1, 27.0, 0.61, 28.6, 30.6, 5.3),
    box("Boss_front_L", 1.1, FRONT + 1.1, FLOOR_OUT - .01, 6.1, DB_FRONT - .2, TOP),
    box("Boss_front_R", 23.9, FRONT + 1.1, FLOOR_OUT - .01, 28.9, DB_FRONT - .2, TOP),
    box("Boss_rear_L", 1.1, -5.7, FLOOR_OUT - .01, 6.1, -1.1, TOP),
    box("Boss_rear_R", 23.9, -5.7, FLOOR_OUT - .01, 28.9, -1.1, TOP)])

tools = fuse("Tub_finish_cuts", [
    feat("Framework_rail_L", rail),
    feat("Framework_rail_R", rail.mirror(V(15, 0, 0), V(1, 0, 0)))]
    + [cyl("Tap_M2_%d" % i, x, y, TOP - 7, TOP + 1, 1.6) for i, (x, y) in enumerate(M2)]
    + [cyl("Tap_M16_%d" % i, x, y, 1.6, 6, 1.25) for i, (x, y) in enumerate(M16)]
    + [cyl("Tap_board_DB_%d" % i, x, y, DB_BOT - 4, DB_BOT + .5, 1.6) for i, (x, y) in enumerate(DB_SCREWS)]
    + [cyl("Tap_board_MB_%d" % i, x, y, FLOOR_BOT - 1, MAIN_Z + .5, 1.6) for i, (x, y) in enumerate(MB_SCREWS)])
tub_body = fuse("Tub_body", [cut("Tub_hollowed", solid, hollow), inside])
tub_body.Refine = True
doc.recompute()


def concave_vertical(shape):
    """Edges parallel to z between two flat walls that meet in an inside corner."""
    out = []
    for i, e in enumerate(shape.Edges, 1):
        if len(e.Vertexes) != 2 or e.Curve.TypeId != "Part::GeomLine" or e.Length < .3:
            continue
        d = e.Vertexes[1].Point - e.Vertexes[0].Point
        if abs(d.x) + abs(d.y) > 1e-6:
            continue
        f = [a for a in shape.Faces if any(e.isSame(b) for b in a.Edges)]
        if len(f) != 2 or any(a.Surface.TypeId != "Part::GeomPlane" for a in f):
            continue
        m, n = e.CenterOfMass, f[0].normalAt(0, 0) + f[1].normalAt(0, 0)
        if n.Length > .1 and not shape.isInside(m + n * .05, 1e-6, False) and shape.isInside(m + (f[0].normalAt(0, 0) - f[1].normalAt(0, 0)) * .05, 1e-6, False):
            out.append(i)
    return out


rounded = doc.addObject("Part::Fillet", "Tub_tool_radii")
rounded.Base = tub_body
rounded.Edges = [(i, TOOL_R, TOOL_R) for i in concave_vertical(tub_body.Shape)]
tub = cut("Tub", rounded, tools)

# ---------------------------------------------------------------------- lids
usb_lid = capsule(29, 33, 8.49, 2.63, USB_Z)
corner_cuts = feat("Card_lid_corner_cuts", Part.makeCompound([
    Part.Face(Part.makePolygon([V(x, y, 3), V(x + sx * CORNER, y, 3), V(x, y + sy * CORNER, 3), V(x, y, 3)])).extrude(V(0, 0, 5))
    for x, sx in ((1.75, 1), (28.25, -1)) for y, sy in ((1.75, 1), (30.25, -1))]))
card_lid = cut("Card_lid", fuse("Card_lid_body", [
    box("Card_lid_plate", 1.75, 1.75, 5.3, 28.25, 30.25, 6.8),
    box("Card_lid_front_tab", 6.4, -0.8, 5.3, 23.6, 1.8, 6.8),
    box("Card_lid_usb_tab", 11.005, 30.2, USB_Z, 18.995, 32, 6.8)]),
    fuse("Card_lid_cuts", [feat("USB_C_opening_lid", usb_lid), corner_cuts]
         + [cyl("Tool_relief_%d" % i, x + sx * .7 * TOOL_R, y + sy * .7 * TOOL_R, 3, 8, 2 * TOOL_R) for i, (x, y, sx, sy) in enumerate(
             [(6.4, 1.75, -1, -1), (23.6, 1.75, 1, -1), (11.005, 30.25, -1, 1), (18.995, 30.25, 1, 1)])]
         + [cyl("Screw_head_pocket_%d" % i, x, y, 5.0, MAIN_Z + MAIN_T + HEAD_H + .3, HEAD_D + .8) for i, (x, y) in enumerate(MB_SCREWS)]
         + [csk("Csk_M16_%d" % i, x, y, 6.8, 1.5, 3.2, 1.8) for i, (x, y) in enumerate(M16)]))

top_lid = cut("Outer_lid", fuse("Outer_lid_body", [
    box("Outer_lid_plate", 0, FRONT, TOP, W, 0, TOP + LID_T),
    box("Outer_lid_flap", 6.4, -0.85, 6.85, 23.6, 0, TOP + .01)]),
    fuse("Outer_lid_cuts", [csk("Csk_M2_%d" % i, x, y, TOP + LID_T, LID_T, 4.0, 2.2)
                            for i, (x, y) in enumerate(M2)]))

# -------------------------------------------------------------------- boards
y0, ysh = 1.6, 28.5      # plug shoulder of the board, [R]
main_pts = [(2, y0), (TONGUE[0], y0), (TONGUE[0], TONGUE[2]), (TONGUE[1], TONGUE[2]), (TONGUE[1], y0), (28, y0), (28, 26.9), (23.9, 26.9), (23.9, 30.4), (19.7, 30.4), (19.7, ysh),
            (18.05, ysh), (18.05, ysh + .96), (11.95, ysh + .96), (11.95, ysh), (10.3, ysh),
            (10.3, 30.4), (6.1, 30.4), (6.1, 26.9), (2, 26.9)]
db_pts = [(1.3, DB_FRONT), (28.7, DB_FRONT), (28.7, -5.9), (23.7, -5.9), (23.7, -1.3), (6.3, -1.3), (6.3, -5.9), (1.3, -5.9)]


def chamfer(pts, corners, c):
    """Cut the listed convex corners of an axis-parallel outline."""
    out = []
    for i, p in enumerate(pts):
        if p not in corners:
            out.append(p)
            continue
        for q in (pts[i - 1], pts[(i + 1) % len(pts)]):
            k = c / max(abs(q[0] - p[0]), abs(q[1] - p[1]))
            out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
    return out


main_pts = chamfer(main_pts, [(2, y0), (28, y0), (TONGUE[0], TONGUE[2]), (TONGUE[1], TONGUE[2]), (28, 26.9), (2, 26.9), (23.9, 30.4), (6.1, 30.4)], CORNER)
db_pts = chamfer(db_pts, [(1.3, DB_FRONT), (28.7, DB_FRONT), (28.7, -5.9), (1.3, -5.9)], CORNER)


def plate(pts, z, t):
    return Part.Face(Part.makePolygon([V(a, b, z) for a, b in pts + pts[:1]])).extrude(V(0, 0, t))


# cage post positions in the KiCad SFP footprint: (distance from rear, offset, drill)
PINS = [(-37.1, -7.125), (-37.1, 1.45), (-32.1, 7.125), (-27.1, -7.125), (-22.1, 7.125), (-17.1, -7.125),
        (-17.1, -1.45), (-17.1, 3.95), (-14.3, -7.125), (-14.3, 7.125), (-12.1, 7.125), (-9.6, -7.125),
        (-9.6, 7.125), (-7.1, -7.125), (-4.6, -7.125), (-4.6, 7.125), (-2.1, 7.125), (0, -4.8), (0, 0), (0, 4.8)]
PINXY = [(15 + o, CAGE_REAR + d) for d, o in PINS]      # seen from above, mouth towards -y
posts = Part.makeCompound([Part.makeCylinder(.45, DB_T + PIN_BELOW, V(x, y, DB_BOT - PIN_BELOW)) for x, y in PINXY])
holes = Part.makeCompound([Part.makeCylinder(.525, DB_T + 1, V(x, y, DB_BOT - .5)) for x, y in PINXY]
                          + [Part.makeCylinder(.775, DB_T + 1, V(15 + o, CAGE_REAR - 6.2, DB_BOT - .5)) for o in (-4.8, 4.8)])



def screw_holes(pos, z):
    return Part.makeCompound([Part.makeCylinder(1.1, 4, V(x, y, z - .5)) for x, y in pos])


def m2_screws(name, pos, z_top, length):
    return feat(name, Part.makeCompound([Part.makeCylinder(.79, length, V(x, y, z_top - length)).fuse(
        Part.makeCylinder(HEAD_D / 2, HEAD_H, V(x, y, z_top))) for x, y in pos]))


main_board = feat("PCB_main", plate(main_pts, MAIN_Z, MAIN_T).cut(screw_holes(MB_SCREWS, MAIN_Z)).cut(
    # room for the three rear cage posts, which end just above the tongue
    Part.makeCompound([Part.makeCylinder(.95, 2, V(x, y, MAIN_Z - .5)) for x, y in PINXY if y == CAGE_REAR])))
db_board = feat("PCB_daughter", plate(db_pts, DB_BOT, DB_T).cut(holes).cut(screw_holes(DB_SCREWS, DB_BOT)))

# part envelopes: ref, x, y, w, d, h
MT = [("J3_debug", 2.7, 7, 6, 4, 1.4), ("U4_5V_switch", 3.5, 18, 4, 4, 1), ("Y1", 22, 12, 3.2, 2.5, 1), ("U6_flash", 21, 17, 5, 4, 1.4)]
MB = [("U1_ASM2464PD", 10, 12, 10, 10, U1_H), ("PS1_regulators", 3.4, 18.2, 6.5, 8, 1.5)]
DT = [("U21_3V3", 1.6, -39.7, 5.2, 15, 3), ("U20a_rail", 1.6, -23, 5.2, 9, 3), ("J4_test", 23.3, -39.7, 5, 12, 3),
      ("U23", 23.4, -27.3, 4, 4, 1), ("U20b_rail", 23.2, -22.9, 5.2, 9, 3)]
DB = [("U2_GW5AT15", 11, -29.5, 8, 8, FPGA_H), ("U12_RP2040", 11.5, -38, 7, 7, .9),
      ("U3_flash", 8.8, -18, 4, 5, .8), ("Y2_156M25", 17.4, -17.5, 2.5, 3.2, 1),
      ("U11", 2.5, -37, 4, 5.4, 1), ("U22", 2.5, -31, 4, 5, 1), ("U14", 23.5, -37, 4, 4, 1), ("U15", 23.5, -32.5, 3, 3, 1)]
parts = {}
for lst, z, sgn in ((MT, MAIN_Z + MAIN_T, 1), (MB, MAIN_Z, -1), (DT, DB_TOP, 1), (DB, DB_BOT, -1)):
    for r, x, y, w, d, h in lst:
        parts[r] = box(r, x, y, z if sgn > 0 else z - h, x + w, y + d, z + h if sgn > 0 else z)

parts["J2_P2_connector"] = box("J2_P2_connector", J2_BOX[0], J2_BOX[1], MAIN_Z + MAIN_T, J2_BOX[2], J2_BOX[3], DB_BOT)
cb = Part.makeBox(CAGE_W, CAGE_L, CAGE_H, V(15 - CAGE_W / 2, CAGE_REAR - CAGE_L, DB_TOP))
cb = cb.cut(Part.makeBox(14.0, 38.5, 8.95, V(15 - 7.0, FRONT - .1, DB_TOP + .5)))
parts["Screws_daughter_M2x4"] = m2_screws("Screws_daughter_M2x4", DB_SCREWS, DB_TOP, 4)
parts["Screws_main_M2x3"] = m2_screws("Screws_main_M2x3", MB_SCREWS, MAIN_Z + MAIN_T, 3)
parts["SFP_cage"] = feat("SFP_cage", cb)
parts["SFP_cage_posts"] = feat("SFP_cage_posts", posts)
parts["J1_USB_C_plug"] = feat("J1_USB_C_plug", capsule(ysh + .96, PLUG_TIP, 8.25, 2.4, MAIN_Z + MAIN_T / 2))
parts["Pad_FPGA"] = box("Pad_FPGA", 11, -29.5, DB_BOT - FPGA_H - FPGA_PAD, 19, -21.5, DB_BOT - FPGA_H)
parts["Pad_bridge"] = box("Pad_bridge", 10, 12, MAIN_Z - U1_H - U1_PAD, 20, 22, MAIN_Z - U1_H)
parts["Pad_cage_top"] = box("Pad_cage_top", 9, -49.5, DB_TOP + CAGE_H, 21, -8, TOP)
doc.recompute()

# -------------------------------------------------------------------- groups
g = doc.addObject("App::DocumentObjectGroup", "Enclosure")
g.Group = [tub, card_lid, top_lid]
g = doc.addObject("App::DocumentObjectGroup", "Electronics_reference")
g.Group = [main_board, db_board] + list(parts.values())
FINAL = [tub, card_lid, top_lid, main_board, db_board] + list(parts.values())
if App.GuiUp:
    import FreeCADGui as Gui
    for o in doc.Objects:
        if hasattr(o, "Shape") and not o.isDerivedFrom("App::DocumentObjectGroup"):
            o.ViewObject.Visibility = o in FINAL
    for o, c, t in ((tub, (.72, .74, .77), 0), (card_lid, (.35, .37, .42), 60), (top_lid, (.35, .37, .42), 60),
                    (main_board, (.05, .45, .2), 0), (db_board, (.05, .45, .2), 0)):
        o.ViewObject.ShapeColor = c
        o.ViewObject.Transparency = t
    for n, o in parts.items():
        o.ViewObject.ShapeColor = (.95, .55, .7) if n.startswith("Pad") else (.8, .8, .82) if n.startswith(("SFP", "J1")) else (.15, .15, .17)
    Gui.getDocument(DOC).activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")

# -------------------------------------------------------------------- checks
import itertools
log = []
for o in (tub, card_lid, top_lid):
    s = o.Shape
    log.append("%-10s valid=%s solids=%d volume=%.0f mm3 (%.1f g aluminium)" % (o.Name, s.isValid(), len(s.Solids), s.Volume, s.Volume * 2.7e-3))
soldered = {"SFP_cage_posts"}
for a, b in itertools.combinations(FINAL, 2):
    v = a.Shape.common(b.Shape).Volume
    if v > 1e-3:
        log.append("OVERLAP %s / %s: %.3f mm3" % (a.Name, b.Name, v))


def sweep(shapes, fixed, dz):
    hit = 0
    for i in range(0, int(dz * 4) + 1):
        for s in shapes:
            m = s.copy()
            m.translate(V(0, 0, i / 4.0))
            hit = max([hit] + [m.common(f).Volume for f in fixed])
    return hit


D = [db_board.Shape] + [parts[n].Shape for n in [p[0] for p in DT + DB] + ["SFP_cage", "SFP_cage_posts", "Screws_daughter_M2x4"]]
M = [main_board.Shape] + [parts[n].Shape for n in [p[0] for p in MT + MB] + ["J1_USB_C_plug", "Screws_main_M2x3", "J2_P2_connector"]]
log.append("outer lid flap is %.2f mm behind the HCTL cage; Amphenol U77-A111x is 0.28 mm longer" % (-0.85 - CAGE_REAR))
for r, x, y, w, d, h in DT:
    if min(abs(x + w - 15), abs(x - 15)) < CAGE_KEEPOUT / 2:
        log.append("KEEPOUT %s is inside the cage keep-out" % r)
log.append("lower mainboard into tub, worst overlap %.4f mm3" % sweep(M, [tub.Shape], 19))
log.append("lower daughterboard onto mainboard, worst overlap %.4f mm3" % sweep(D, [tub.Shape] + M, 14))
log.append("lower card lid, worst overlap %.4f mm3" % sweep([card_lid.Shape], [tub.Shape] + D + M, 8))
log.append("lower outer lid, worst overlap %.4f mm3" % sweep([top_lid.Shape], [tub.Shape, card_lid.Shape] + D + M, 8))


def gap(a, b):
    return a.Shape.distToShape(b.Shape)[0]


for a, b in ((main_board, tub), (db_board, tub), (parts["SFP_cage"], tub), (parts["SFP_cage"], top_lid),
             (parts["SFP_cage_posts"], tub), (parts["U2_GW5AT15"], tub), (parts["U1_ASM2464PD"], tub),
             (parts["J1_USB_C_plug"], tub), (parts["J1_USB_C_plug"], card_lid), (parts["J3_debug"], card_lid),
             (card_lid, tub), (top_lid, card_lid), (parts["SFP_cage_posts"], main_board), (parts["SFP_cage_posts"], parts["J2_P2_connector"]), (db_board, card_lid), (db_board, top_lid),
             (parts["Screws_main_M2x3"], card_lid), (parts["Screws_daughter_M2x4"], parts["SFP_cage"])):
    log.append("gap %-18s %-10s %.2f mm" % (a.Name, b.Name, gap(a, b)))
for n in [p[0] for p in DB]:
    log.append("gap %-18s tongue %.2f mm, connector %.2f mm" % (n, gap(parts[n], main_board), gap(parts[n], parts["J2_P2_connector"])))
    log.append("gap %-18s cage posts %.2f mm" % (n, gap(parts[n], parts["SFP_cage_posts"])))
bb = tub.Shape.BoundBox
log.append("daughterboard %.1f mm, connector %.1f mm: board %.2f to %.2f, screw tips at %.2f, tub bottom at %.2f" % (DB_T, STACK, DB_BOT, DB_TOP, DB_TOP - 4, FLOOR_BOT))
log.append("tub %.1f x %.1f mm, total height with lid %.2f mm, slot part %.1f mm wide" % (bb.XLength, bb.YLength, TOP + LID_T - FLOOR_BOT, W))
print("\n".join(log))
with open(os.path.join(OUT, "fit_check.txt"), "w") as f:
    f.write("\n".join(log) + "\n")

# ------------------------------------------------------------------- exports
doc.saveAs(os.path.join(OUT, "SFP_Card_Enclosure.FCStd"))
for o in (tub, card_lid, top_lid):
    Part.export([o], os.path.join(OUT, o.Name + ".step"))
    o.Shape.exportStl(os.path.join(OUT, o.Name + ".stl"), 0.02)
Part.export(FINAL, os.path.join(OUT, "SFP_Card_Assembly.step"))
