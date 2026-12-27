"""Draws the finished card in Blender, see render.sh. Arguments after --: width height samples views..."""
import bpy, sys, math, os
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__))+"/"; S=HERE+"parts/"; args=sys.argv[sys.argv.index("--")+1:]; W,H,SAMP=int(args[0]),int(args[1]),int(args[2]); views=args[3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; K=.1   # 1 unit = 10 mm
def mat(name,col,metal=0,rough=.5,bevel=0,coat=0,noise=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
    if coat: b.inputs["Coat Weight"].default_value=coat
    nrm=None
    if bevel:
        e=n.nodes.new("ShaderNodeBevel"); e.inputs["Radius"].default_value=bevel; e.samples=6; nrm=e.outputs[0]
    if noise:
        t=n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=220; tc=n.nodes.new("ShaderNodeTexCoord"); n.links.new(tc.outputs["Object"],t.inputs["Vector"])
        u=n.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value=noise; u.inputs["Distance"].default_value=.002; n.links.new(t.outputs[0],u.inputs["Height"])
        if nrm: n.links.new(nrm,u.inputs["Normal"])
        nrm=u.outputs[0]
    if nrm: n.links.new(nrm,b.inputs["Normal"])
    return m
alu=mat("alu",(.60,.61,.63),1,.36,.018,noise=.25); lid=mat("lid",(.50,.51,.535),1,.30,.012,noise=.12)
steel=mat("steel",(.62,.62,.64),1,.2,.008); black=mat("black",(.012,.012,.014),0,.38,.01); dark=mat("dark",(.03,.03,.033),.9,.35,.006)
pad=mat("pad",(.42,.44,.50),0,.8,.01); tin=mat("tin",(.7,.7,.7),1,.28,.006)
M={"Tub":alu,"Card_lid":lid,"Outer_lid":lid,"J2_P2_connector":black,"SFP_cage":steel,"SFP_cage_posts":steel,"J1_USB_C_plug":steel,"Pad_FPGA":pad,"Pad_bridge":pad,"Pad_cage_top":pad,"DB_Y2":tin}
O={}
for f in sorted(os.listdir(S)):
    if not f.endswith(".stl"): continue
    n=f[:-4]; bpy.ops.wm.stl_import(filepath=S+f,global_scale=K); o=bpy.context.object; o.name=n
    o.data.materials.clear(); o.data.materials.append(M.get(n, dark if n.startswith("Screws") else black))
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(28)); O[n]=[o]
def board(tag,zb,t):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=S+tag+".glb"); new=[o for o in bpy.data.objects if o not in old]
    roots=[o for o in new if o.parent is None]; bpy.context.view_layer.update()
    big=max((o for o in new if o.type=="MESH"),key=lambda o:o.dimensions.x*o.dimensions.y*(o.dimensions.z>1e-4*.5)*(o.dimensions.z<.0022))
    zs=[(big.matrix_world@Vector(c)).z for c in big.bound_box]; xs=[(big.matrix_world@Vector(c)).x for c in big.bound_box]; ys=[(big.matrix_world@Vector(c)).y for c in big.bound_box]
    print("BOARD",tag,big.name,"x",min(xs),max(xs),"y",min(ys),max(ys),"z",min(zs),max(zs),len(new),sorted({m.name for o in new if o.type=="MESH" for m in o.data.materials if m})[:40])
    e=bpy.data.objects.new(tag,None); sc.collection.objects.link(e)
    for r in roots: r.parent=e
    e.scale=(1000*K,)*3; e.location=(0,0,zb*K-min(zs)*1000*K); O[tag]=[e]
board("mb",3.05,.8); board("db",5.35,1.6)
G={"mb":["mb","MB_D1","MB_D2","MB_D3","MB_D4","MB_U1","J1_USB_C_plug"],"db":[n for n in ("db","DB_U2","DB_Y2","DB_J3_SFP_connector") if n in O],"cage":["SFP_cage","SFP_cage_posts"]}
# stage
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.80,.84,.90,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
def light(loc,size,power,target=(1.5,-1,.8),col=(1,1,1)):
    d=bpy.data.lights.new("l","AREA"); d.size=size; d.energy=power; d.color=col; o=bpy.data.objects.new("l",d); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
light((-9,-9,13),6,1500); light((13,-7,8),5,700,col=(1,.96,.9)); light((4,14,10),7,900,col=(.9,.95,1))
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,0)); floor=bpy.context.object
fm=mat("floor",(.86,.87,.89),0,.6); floor.data.materials.append(fm)
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=SAMP; sc.cycles.use_denoising=True; r.image_settings.file_format="JPEG"; r.image_settings.quality=90; r.resolution_x=W; r.resolution_y=H; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
base={n:[tuple(o.location) for o in l] for n,l in O.items()}
def setup(off,hide=()):
    for n,l in O.items():
        for o,b in zip(l,base[n]):
            dz=off.get(n,(0,0,0)); o.location=Vector(b)+Vector(dz)*K
            for q in [o]+list(o.children_recursive): q.hide_render=n in hide
def look(target,dist,az,el,lens,zfloor):
    t=Vector(target)*K; a,e=math.radians(az),math.radians(el); d=dist*K
    co.location=t+Vector((math.cos(e)*math.sin(a),-math.cos(e)*math.cos(a),math.sin(e)))*d
    co.rotation_euler=(t-co.location).to_track_quat("-Z","Y").to_euler(); cam.lens=lens; cam.clip_end=1000; floor.location.z=zfloor*K
def shot(n): r.filepath=HERE+n+".jpg"; bpy.ops.render.render(write_still=True)
if "front" in views: setup({}); look((15,-9,6),240,38,27,85,-1.05); shot("assembled_front")
if "back" in views: setup({}); look((15,-9,7),245,142,30,85,-1.05); shot("assembled_back")
if "open" in views:
    setup({},("Card_lid","Outer_lid","Screws_outer_lid","Screws_card_lid","SFP_cage","SFP_cage_posts","Pad_cage_top")); look((15,-9,4),265,38,40,85,-1.05); shot("open")
if "exploded" in views:
    off={}
    def g(names,z):
        for n in names: off[n]=(0,0,z)
    g(["Pad_bridge","Pad_FPGA"],12); g(G["mb"],24); g(["Screws_main_M2x3"],34); g(["J2_P2_connector"],33); g(G["db"],44); g(["Screws_daughter_M2x4"],54); g(G["cage"],62); g(["Pad_cage_top"],70); g(["Card_lid"],52); g(["Screws_card_lid"],60); g(["Outer_lid"],82); g(["Screws_outer_lid"],91)
    setup(off); look((15,-9,49),410,38,20,85,-1.05); shot("exploded")
