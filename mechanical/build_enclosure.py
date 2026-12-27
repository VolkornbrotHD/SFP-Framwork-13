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
# status: [F] Framework, [K] KiCad footprint, [G] Gowin UG983, [R] repo, [?] unverified
W = 30.0                 # [R] maximum width in the slot
FLOOR_BOT, FLOOR = -2.0, -1.0   # [R] 2 mm downward extension, 1 mm floor
MAIN_Z, MAIN_T = 3.05, 0.8      # [F] board height, [R] thickness
DF40_STACK = 1.5                # [K] DF40C receptacle, 1.5 mm stack
DB_T = 0.8                      # daughterboard thickness (Rev 12 had 1.57)
DB_TOP = MAIN_Z - DF40_STACK    # daughterboard plugs straight into the mainboard
DB_BOT = DB_TOP - DB_T
FPGA_H = 1.35                   # [G] MG132 maximum height (1.27 nominal)
U1_H = 0.98                     # [?] ASM2464PD height, from footprint text only
U1_PAD = 0.7                    # compressed gap for a 1.0 mm thermal pad
CAGE_L, CAGE_OVER = 48.7, 7.1   # [K] cage length, overhang past the board edge
CAGE_W, CAGE_H = 15.1, 9.75     # [?] envelope from Rev 12, no drawing read yet
CAGE_REAR = -1.5
FRONT = -50.2
PIN_BELOW = 1.0                 # cage posts trimmed to this length below the board
TOP = DB_TOP + CAGE_H + 0.3     # underside of the outer lid
LID_T = 1.5
DB_FRONT = CAGE_REAR - (CAGE_L - CAGE_OVER)
USB_Z = 3.515                   # [F] USB-C opening centre
PLUG_TIP = 38.6                 # [?] plug tip position
# (x, y, screw) positions
M2 = [(3.4, -46.7), (26.6, -46.7), (3.3, -2.9), (26.7, -2.9)]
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
slots = Part.makeCompound([Part.makeBox(32, 2.5, 5, V(-1, -42.2 + i * 7, DB_TOP + 2)) for i in range(5)])
usb = capsule(29.6, 33, 8.49, 2.63, USB_Z).fuse(Part.makeBox(8.49, 3.4, 5, V(10.755, 29.6, USB_Z)))
hollow = fuse("Tub_cavity", [
    box("Slot_cavity_top", 1.5, 1.5, 1.5, 28.5, 30.5, 7),
    box("Slot_cavity_low", 1.5, 1.5, FLOOR, 28.5, 26.5, 1.6),
    box("Outer_cavity", 1.2, -49, FLOOR, 28.8, -1.2, TOP + 1),
    box("Board_passage", 6.1, -1.3, FLOOR, 23.9, 1.6, TOP + 1),
    box("Cage_mouth", 15 - CAGE_W / 2 - .3, FRONT - 1, DB_TOP - .3, 15 + CAGE_W / 2 + .3, -48.9, TOP + 1),
    box("Slot_end_step", -1, 28.8, -.01, 31, 33, 0.6),
    feat("USB_C_opening", usb),
    feat("Cooling_slots", slots)])

inside = fuse("Tub_supports", [
    box("Main_rail_L", 1.4, 8, FLOOR - .01, 2.95, 22, MAIN_Z),
    box("Main_rail_R", 27.05, 8, FLOOR - .01, 28.6, 22, MAIN_Z),
    box("Bridge_heat_block", 10, 12, FLOOR - .01, 20, 22, MAIN_Z - U1_H - U1_PAD),
    box("Daughter_ledge_L", 1.1, -42.9, FLOOR - .01, 2.35, -6.1, DB_BOT),
    box("Daughter_ledge_R", 27.65, -42.9, FLOOR - .01, 28.9, -6.1, DB_BOT),
    box("Connector_support", 8, 2.4, FLOOR - .01, 22, 6.0, DB_BOT),
    box("Card_lid_post_L", 1.4, 27.0, 0.61, 5.9, 30.6, 5.3),
    box("Card_lid_post_R", 24.1, 27.0, 0.61, 28.6, 30.6, 5.3),
    box("Boss_front_L", 1.1, -49.1, FLOOR - .01, 6.0, DB_FRONT - .2, TOP),
    box("Boss_front_R", 24.0, -49.1, FLOOR - .01, 28.9, DB_FRONT - .2, TOP),
    box("Boss_rear_L", 1.1, -5.7, FLOOR - .01, 6.0, -1.1, TOP),
    box("Boss_rear_R", 24.0, -5.7, FLOOR - .01, 28.9, -1.1, TOP)])

tools = fuse("Tub_finish_cuts", [
    feat("Framework_rail_L", rail),
    feat("Framework_rail_R", rail.mirror(V(15, 0, 0), V(1, 0, 0)))]
    + [cyl("Tap_M2_%d" % i, x, y, TOP - 7, TOP + 1, 1.6) for i, (x, y) in enumerate(M2)]
    + [cyl("Tap_M16_%d" % i, x, y, 1.6, 6, 1.25) for i, (x, y) in enumerate(M16)])
tub = cut("Tub", fuse("Tub_body", [cut("Tub_hollowed", solid, hollow), inside]), tools)

# ---------------------------------------------------------------------- lids
usb_lid = capsule(29, 33, 8.49, 2.63, USB_Z)
card_lid = cut("Card_lid", fuse("Card_lid_body", [
    box("Card_lid_plate", 1.75, 1.75, 5.3, 28.25, 30.25, 6.8),
    box("Card_lid_front_tab", 6.4, -1.1, 5.3, 23.6, 1.8, 6.8),
    box("Card_lid_usb_tab", 11.005, 30.2, USB_Z, 18.995, 32, 6.8),
    box("Card_lid_connector_rib", 8, 2.6, MAIN_Z + MAIN_T + .05, 22, 5.8, 5.31),
    box("Card_lid_rib_L", 1.75, 10, MAIN_Z + MAIN_T + .05, 2.55, 20, 5.31),
    box("Card_lid_rib_R", 27.45, 10, MAIN_Z + MAIN_T + .05, 28.25, 20, 5.31)]),
    fuse("Card_lid_cuts", [feat("USB_C_opening_lid", usb_lid)]
         + [csk("Csk_M16_%d" % i, x, y, 6.8, 1.5, 3.2, 1.8) for i, (x, y) in enumerate(M16)]))

top_lid = cut("Outer_lid", fuse("Outer_lid_body", [
    box("Outer_lid_plate", 0, FRONT, TOP, W, 0, TOP + LID_T),
    box("Outer_lid_flap", 6.4, -1.2, 6.85, 23.6, 0, TOP + .01)]),
    fuse("Outer_lid_cuts", [csk("Csk_M2_%d" % i, x, y, TOP + LID_T, LID_T, 4.0, 2.2)
                            for i, (x, y) in enumerate(M2)]))

# -------------------------------------------------------------------- boards
y0, ysh = 1.6, 28.5      # plug shoulder of the board, [R]
main_pts = [(2, y0), (28, y0), (28, 26.9), (23.9, 26.9), (23.9, 30.4), (19.7, 30.4), (19.7, ysh),
            (18.05, ysh), (18.05, ysh + .96), (11.95, ysh + .96), (11.95, ysh), (10.3, ysh),
            (10.3, 30.4), (6.1, 30.4), (6.1, 26.9), (2, 26.9)]
db_pts = [(1.3, DB_FRONT), (28.7, DB_FRONT), (28.7, -5.9), (23.7, -5.9), (23.7, 7), (6.3, 7), (6.3, -5.9), (1.3, -5.9)]


def plate(pts, z, t):
    return Part.Face(Part.makePolygon([V(a, b, z) for a, b in pts + pts[:1]])).extrude(V(0, 0, t))


# cage post positions in the KiCad SFP footprint: (distance from rear, offset, drill)
PINS = [(-37.1, -7.125), (-37.1, 1.45), (-32.1, 7.125), (-27.1, -7.125), (-22.1, 7.125), (-17.1, -7.125),
        (-17.1, -1.45), (-17.1, 3.95), (-14.3, -7.125), (-14.3, 7.125), (-12.1, 7.125), (-9.6, -7.125),
        (-9.6, 7.125), (-7.1, -7.125), (-4.6, -7.125), (-4.6, 7.125), (-2.1, 7.125), (0, -4.8), (0, 0), (0, 4.8)]
PINXY = [(15 - o, CAGE_REAR + d) for d, o in PINS]      # seen from above, mouth towards -y
posts = Part.makeCompound([Part.makeCylinder(.45, DB_T + PIN_BELOW, V(x, y, DB_BOT - PIN_BELOW)) for x, y in PINXY])
holes = Part.makeCompound([Part.makeCylinder(.525, DB_T + 1, V(x, y, DB_BOT - .5)) for x, y in PINXY]
                          + [Part.makeCylinder(.775, DB_T + 1, V(15 + o, CAGE_REAR - 6.2, DB_BOT - .5)) for o in (-4.8, 4.8)])

main_board = feat("PCB_main", plate(main_pts, MAIN_Z, MAIN_T))
db_board = feat("PCB_daughter", plate(db_pts, DB_BOT, DB_T).cut(holes))

# part envelopes: ref, x, y, w, d, h
MT = [("J3_debug", 2.7, 7, 6, 4, 1.4), ("U4_5V_switch", 3.5, 18, 4, 4, 1), ("Y1", 22, 12, 3.2, 2.5, 1), ("U6_flash", 21, 17, 5, 4, 1.4)]
MB = [("U1_ASM2464PD", 10, 12, 10, 10, U1_H), ("PS1_regulators", 3, 18.2, 6.5, 8, 1.5)]
DT = [("U21_3V3", 1.6, -43, 5.6, 15, 3), ("U20_rails", 1.6, -27, 5.6, 18, 3), ("J4_test", 23, -43, 5, 12, 3),
      ("U22", 23, -30.4, 5, 4, 1), ("U23", 23.2, -25.9, 4, 4, 1), ("U15", 23.7, -21.4, 3, 3, 1),
      ("U14", 23.2, -17.9, 4, 4, 1), ("U11", 22.95, -13.4, 5.4, 4, 1)]
DB = [("U2_GW5AT15", 11, -28, 8, 8, FPGA_H), ("U12_RP2040", 11.5, -36.5, 7, 7, .9),
      ("U3_flash", 10, -16.5, 5, 4, .8), ("Y2_156M25", 16.5, -16.5, 3.2, 2.5, 1)]
parts = {}
for lst, z, sgn in ((MT, MAIN_Z + MAIN_T, 1), (MB, MAIN_Z, -1), (DT, DB_TOP, 1), (DB, DB_BOT, -1)):
    for r, x, y, w, d, h in lst:
        parts[r] = box(r, x, y, z if sgn > 0 else z - h, x + w, y + d, z + h if sgn > 0 else z)

parts["J2_P2_DF40"] = box("J2_P2_DF40", 7.7, 2.76, DB_TOP, 22.3, 5.64, MAIN_Z)
cb = Part.makeBox(CAGE_W, CAGE_L, CAGE_H, V(15 - CAGE_W / 2, CAGE_REAR - CAGE_L, DB_TOP))
cb = cb.cut(Part.makeBox(13.9, 38.5, 8.7, V(15 - 6.95, FRONT - .1, DB_TOP + .5)))
parts["SFP_cage"] = feat("SFP_cage", cb)
parts["SFP_cage_posts"] = feat("SFP_cage_posts", posts)
parts["J1_USB_C_plug"] = feat("J1_USB_C_plug", capsule(ysh + .96, PLUG_TIP, 8.25, 2.4, MAIN_Z + MAIN_T / 2))
parts["Pad_FPGA"] = box("Pad_FPGA", 11, -28, FLOOR, 19, -20, DB_BOT - FPGA_H)
parts["Pad_bridge"] = box("Pad_bridge", 10, 12, MAIN_Z - U1_H - U1_PAD, 20, 22, MAIN_Z - U1_H)
parts["Pad_cage_top"] = box("Pad_cage_top", 9, -48, DB_TOP + CAGE_H, 21, -8, TOP)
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


D = [db_board.Shape] + [parts[n].Shape for n in [p[0] for p in DT + DB] + ["SFP_cage", "SFP_cage_posts"]]
M = [main_board.Shape] + [parts[n].Shape for n in [p[0] for p in MT + MB] + ["J1_USB_C_plug"]]
log.append("lower daughterboard into tub, worst overlap %.4f mm3" % sweep(D, [tub.Shape], 14))
log.append("lower mainboard onto daughterboard, worst overlap %.4f mm3" % sweep(M, [tub.Shape] + D, 8))
log.append("lower card lid, worst overlap %.4f mm3" % sweep([card_lid.Shape], [tub.Shape] + D + M, 8))
log.append("lower outer lid, worst overlap %.4f mm3" % sweep([top_lid.Shape], [tub.Shape, card_lid.Shape] + D + M, 8))


def gap(a, b):
    return a.Shape.distToShape(b.Shape)[0]


for a, b in ((main_board, tub), (db_board, tub), (parts["SFP_cage"], tub), (parts["SFP_cage"], top_lid),
             (parts["SFP_cage_posts"], tub), (parts["U2_GW5AT15"], tub), (parts["U1_ASM2464PD"], tub),
             (parts["J1_USB_C_plug"], tub), (parts["J1_USB_C_plug"], card_lid), (parts["J3_debug"], card_lid),
             (card_lid, tub), (top_lid, card_lid), (main_board, parts["SFP_cage"])):
    log.append("gap %-18s %-10s %.2f mm" % (a.Name, b.Name, gap(a, b)))
for n in [p[0] for p in DB]:
    log.append("gap %-18s cage posts %.2f mm" % (n, gap(parts[n], parts["SFP_cage_posts"])))
bb = tub.Shape.BoundBox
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
