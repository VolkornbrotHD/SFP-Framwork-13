"""Step 1 of the renderings. Run inside FreeCAD, after build_enclosure.py, with SFP_Card_Enclosure open.

Writes every part as STL into render/parts/ (not kept in git). The boards come from KiCad, see render.sh.
The six countersunk lid screws are drawn here only for the pictures.
"""
import math
import os

import FreeCAD as App
import Part

V = App.Vector
DOC = App.getDocument("SFP_Card_Enclosure")
OUT = os.path.join(os.path.dirname(DOC.FileName), "render", "parts")
os.makedirs(OUT, exist_ok=True)
NAMES = ["Tub", "Card_lid", "Outer_lid", "J2_P2_connector", "Screws_daughter_M2x4", "Screws_main_M2x3", "SFP_cage", "SFP_cage_posts",
         "J1_USB_C_plug", "DB_J3_SFP_connector", "Pad_FPGA", "Pad_bridge", "Pad_cage_top",
         "MB_U1", "MB_D1", "MB_D2", "MB_D3", "MB_D4", "DB_U2", "DB_Y2"]     # the last ones have no KiCad 3D model
for n in NAMES:
    DOC.getObject(n).Shape.exportStl(os.path.join(OUT, n + ".stl"), 0.01)


def screw(x, y, top, d_head, d, length, socket):
    h = (d_head - d) / 2.0
    s = Part.makeCone(d / 2.0, d_head / 2.0, h, V(x, y, top - h)).fuse(Part.makeCylinder(d / 2.0, length - h + .01, V(x, y, top - length)))
    p = [V(x + socket / 2.0 * math.cos(math.pi * k / 3), y + socket / 2.0 * math.sin(math.pi * k / 3), top + .1) for k in range(7)]
    return s.cut(Part.Face(Part.makePolygon(p)).extrude(V(0, 0, -.7)))


def holes(name):
    """Centres of the countersinks in a lid."""
    s = DOC.getObject(name).Shape
    return sorted({(round(f.Surface.Center.x, 3), round(f.Surface.Center.y, 3)) for f in s.Faces
                   if f.Surface.TypeId == "Part::GeomCone"}), s.BoundBox.ZMax


for lid, size in (("Outer_lid", (3.8, 2.0, 6.0, 1.5)), ("Card_lid", (3.0, 1.6, 4.0, 1.2))):
    places, top = holes(lid)
    Part.makeCompound([screw(x, y, top - .03, *size) for x, y in places]).exportStl(os.path.join(OUT, "Screws_%s.stl" % lid.lower()), 0.01)
    print(lid, len(places), "screws")
