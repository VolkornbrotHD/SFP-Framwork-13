"""Put the three printable parts, already turned the right way up, into one 3MF.

Run after build_enclosure.py:  python3 make_print_file.py
Tub stands on its floor; both lids lie on their flat outer face. Units are mm.
"""
import collections
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
# name, turned over, x and y of the lower left corner on the plate
PARTS = [("Tub", False, 60, 60), ("Card_lid", True, 100, 60), ("Outer_lid", True, 136, 60)]


def load(name, flip):
    verts, index, tris, cur = [], {}, [], []
    for line in open(os.path.join(HERE, name + ".stl")):
        p = line.split()
        if p and p[0] == "vertex":
            x, y, z = (float(v) for v in p[1:])
            v = (x, -y, -z) if flip else (x, y, z)
            key = tuple(round(c, 4) for c in v)
            if key not in index:
                index[key] = len(verts)
                verts.append(key)
            cur.append(index[key])
            if len(cur) == 3:
                if len(set(cur)) == 3:
                    tris.append(tuple(cur))
                cur = []
    low = [min(v[i] for v in verts) for i in range(3)]
    return [tuple(v[i] - low[i] for i in range(3)) for v in verts], tris


def open_edges(tris):
    n = collections.Counter()
    for a, b, c in tris:
        for e in ((a, b), (b, c), (c, a)):
            n[e] += 1
    return sum(1 for (a, b), k in n.items() if n[(b, a)] != k)


objects, items = [], []
for i, (name, flip, px, py) in enumerate(PARTS, 1):
    verts, tris = load(name, flip)
    size = [max(v[k] for v in verts) for k in range(3)]
    print("%-10s %.1f x %.1f x %.1f mm, %d triangles, open edges: %d"
          % (name, *size, len(tris), open_edges(tris)))
    objects.append('<object id="%d" name="%s" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (
        i, name,
        "".join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % v for v in verts),
        "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % t for t in tris)))
    items.append('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %g %g 0"/>' % (i, px, py))

HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n'
model = HEAD + ('<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
                "<resources>%s</resources><build>%s</build></model>" % ("".join(objects), "".join(items)))
types = HEAD + ('<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
rels = HEAD + ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
with zipfile.ZipFile(os.path.join(HERE, "SFP_Card_print.3mf"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", types)
    z.writestr("_rels/.rels", rels)
    z.writestr("3D/3dmodel.model", model)
