# Cycloidal robot joint actuator, 15:1, built in FreeCAD 1.x (Part workbench, script-generated).
# Axis = Z, output faces +Z. Units mm. Run as a macro in FreeCAD (do not paste into the console), or: freecadcmd build_actuator.py
import FreeCAD as App, Part, math, numpy as np, json, os, sys
V=App.Vector; 
try: OUT=os.path.dirname(os.path.abspath(__file__))
except NameError: OUT=os.path.expanduser("~")          # pasted into the Python console: save to the home folder
# ---------------- key parameters (the SolidWorks guide uses the same names)
P=dict(N=16, R=40.0, rp=3.0, e=1.4, prof_gap=0.03,           # pin count, pin circle radius, pin radius, eccentricity, profile clearance
       t_disc=7.0, disc_gap=0.5, Rh=26.0, d_opin=6.0,           # disc thickness, gap between discs, output pin circle radius, output pin dia
       hole_gap=0.05, n_opin=6, bore_disc=37.0,                 # radial clearance output pin/hole, output pins, disc bore (= 61805 OD)
       OD=110.0, z_motor=(0,33), z_red=(33,67), z_front=(67,70), bolt_r=50.0)
N,R,rp,e=P["N"],P["R"],P["rp"],P["e"]; I=N-1
CYL=lambda r,z0,z1,c=(0,0): Part.makeCylinder(r,z1-z0,V(c[0],c[1],z0))
def tube(ro,ri,z0,z1): return CYL(ro,z0,z1).cut(CYL(ri,z0-1,z1+1))
def polar(n,r,a0=0): return [(r*math.cos(math.radians(a0+360*k/n)),r*math.sin(math.radians(a0+360*k/n))) for k in range(n)]
def holes(sh,pts,r,z0,z1):
    for x,y in pts: sh=sh.cut(CYL(r,z0,z1,(x,y)))
    return sh
def csink(sh,pts,z_face,d_head=6.0,d_hole=3.4,depth=20,down=True):
    for x,y in pts:
        cone=Part.makeCone(d_head/2,d_hole/2,(d_head-d_hole)/2,V(x,y,z_face),V(0,0,1 if down else -1))
        sh=sh.cut(cone).cut(CYL(d_hole/2,z_face-depth,z_face+depth,(x,y)))
    return sh
def cyc_profile(phase_deg=0,n=720,gap=P["prof_gap"]):
    t=np.linspace(0,2*np.pi,n,endpoint=False); rpp=rp+gap
    psi=np.arctan2(np.sin((1-N)*t),R/(e*N)-np.cos((1-N)*t))
    x=R*np.cos(t)-rpp*np.cos(t+psi)-e*np.cos(N*t); y=-R*np.sin(t)+rpp*np.sin(t+psi)+e*np.sin(N*t)
    a=math.radians(phase_deg); c,s=math.cos(a),math.sin(a)
    return [V(c*xi-s*yi,s*xi+c*yi,0) for xi,yi in zip(x,y)]
# ================= PARTS (each in its own local frame)
parts={}
def add(name,shape,color,mat,qty=1,moving=None): parts[name]=dict(shape=shape,color=color,mat=mat,qty=qty,moving=moving)
AL=(0.78,0.80,0.83); ALD=(0.35,0.37,0.40); STEEL=(0.62,0.64,0.67); DARK=(0.18,0.19,0.21); CU=(0.80,0.45,0.20); MAG=(0.25,0.25,0.30); PCB=(0.05,0.35,0.15); DISC=(0.45,0.50,0.58)
# --- 1 motor housing (6061-T6)
mh=CYL(55,0,33)
mh=mh.cut(CYL(38,-1,3))                        # rear-cover recess
mh=mh.cut(CYL(10.5,2,4)).cut(CYL(12,4,9.01))    # encoder window (lip) + 61802 seat
mh=mh.cut(CYL(41.5,9,12.01)).cut(CYL(42.5,12,34))   # end-turn space + stator bore
mh=mh.cut(CYL(50,31,34))                       # spigot recess for the reducer housing
for k in range(24):                            # cooling grooves
    a=360*k/24+7.5; g=Part.makeBox(3,6,16,V(53,-1.5,10)); g.rotate(V(0,0,0),V(0,0,1),a); mh=mh.cut(g)
mh=holes(mh,polar(8,P["bolt_r"],22.5),1.25,23,34)  # M3 tapped (drill 2.5), 10 deep
mh=holes(mh,polar(6,47,0),1.65,-1,7)              # M4 mounting, tapped (drill 3.3), 7 deep
mh=holes(mh,polar(4,33,45),1.05,-1,8)             # M2.5 for rear cover (drill 2.1)
mh=mh.cut(Part.makeCylinder(3,30,V(0,30,10.5),V(0,1,0)))  # phase-cable exit, radial at +Y
add("Motor housing",mh,AL,"Al 6061-T6")
# --- 2 rear cover
rc=CYL(37.9,0,3).cut(CYL(22,0.8,4)).cut(Part.makeBox(7,5,3,V(-3.5,16,-1)))   # PCB pocket + connector window
rc=csink(rc,polar(4,33,45),0,5.0,2.7,10,down=True)
add("Rear cover",rc,ALD,"Al 6061-T6, black anodised")
# --- 3 encoder PCB, chip, magnet
pcb=CYL(21.5,0.8,2.4).fuse(Part.makeBox(5,5,0.9,V(-2.5,-2.5,2.4))).fuse(Part.makeBox(6,4,2.6,V(-3,16.5,-1.8)))
add("Encoder PCB (AS5047P-type)",pcb,PCB,"FR-4")
add("Encoder magnet D6x2.5",CYL(3,4.0,6.5),(0.7,0.1,0.1),"NdFeB, diametric",moving="rot")
# --- 4 stator (24 slots) + windings
st=tube(42.5,26.25,12,28)
for k in range(24):
    b=Part.makeBox(11.5,3.6,16.2,V(27.0,-1.8,11.9)); b.rotate(V(0,0,0),V(0,0,1),360*k/24); st=st.cut(b)
    b2=Part.makeBox(1.0,1.6,16.2,V(26,-0.8,11.9)); b2.rotate(V(0,0,0),V(0,0,1),360*k/24); st=st.cut(b2)
add("Stator 85 x 52.5 x 16 (24 slot)",st,(0.30,0.32,0.35),"M19 laminations")
w=tube(39.5,28.5,9.5,30.5).cut(CYL(40,12,28))
add("Windings (simplified)",w.fuse(tube(39.0,28.5,12,28).cut(st)),CU,"Copper")
# --- 5 rotor (28 poles) on the shaft
ro=tube(23.5,20.5,12,28).fuse(tube(20.5,10,18,22)).fuse(tube(14,10,12,28))
for x,y in polar(6,17.2,0): ro=ro.cut(CYL(2.2,17,23,(x,y)))
add("Rotor back iron + hub",ro,(0.40,0.42,0.45),"1018 steel",moving="rot")
mags=None
for k in range(28):
    a0=360*k/28; seg=tube(25.5,23.5,12,28).common(Part.makeBox(30,30*math.tan(math.radians(5.6)),16,V(0,0,12)))
    seg=seg.common(Part.makeCylinder(30,16,V(0,0,12))); seg.rotate(V(0,0,0),V(0,0,1),a0+0.4)
    mags=seg if mags is None else mags.fuse(seg)
add("Rotor magnets (28 poles)",mags,MAG,"NdFeB N42SH",moving="rot")
# --- 6 eccentric input shaft (one piece, 42CrMo4)
sh=CYL(7.5,4,9.2).fuse(CYL(8.75,9,10)).fuse(CYL(10,10,34.5))
sh=sh.fuse(CYL(12.5,34.5,41.5,(e,0))).fuse(CYL(11,41.5,42)).fuse(CYL(12.5,42,49,(-e,0)))
sh=sh.fuse(CYL(9,49,50)).fuse(CYL(7.5,50,56))
sh=sh.cut(CYL(3.05,3,6.5))                       # magnet pocket
sh=sh.cut(Part.makeBox(4,2.5,14,V(-2,8.6,13)))   # rotor key seat  - shown as flat
add("Eccentric input shaft",sh,STEEL,"42CrMo4, cams ground",moving="rot")
# --- 7 bearings (simplified rings)
def ballbrg(d,D,B,z0):
    m=(d+D)/4; o=tube(D/2,m+0.9,z0,z0+B); i=tube(m-0.9,d/2,z0,z0+B)
    return o,i
o,i=ballbrg(15,24,5,4);   add("61802 rear (15x24x5)",o.fuse(i),STEEL,"bearing")
o,i=ballbrg(15,24,5,50);  add("61802 front (15x24x5)",o.fuse(i),STEEL,"bearing",moving="out")
o,i=ballbrg(25,37,7,0);   add("61805 cam bearing",o.fuse(i),STEEL,"bearing",qty=2,moving="cam")
cro=tube(45,38.2,54,67).cut(Part.makeCone(38.2+3,38.2,3,V(0,0,57.5))); cri=tube(37.8,30,54,67)
add("Crossed roller bearing outer ring (60x90x13)",cro,STEEL,"bearing")
add("Crossed roller bearing inner ring",cri,STEEL,"bearing",moving="out")
# --- 8 reducer housing (pin ring + bearing seat)
rh=CYL(55,33,67).fuse(CYL(49.9,31,33))
rh=rh.cut(CYL(36,30,34)).cut(CYL(40,34,50)).cut(CYL(45,50,68))   # open to the front from z=34, so discs and pins can be inserted
rh=holes(rh,polar(N,R),rp+0.005,34,50)                 # 16 pin grooves (half-embedded)
rh=holes(rh,polar(8,P["bolt_r"],22.5),1.7,30,70)
add("Reducer housing / pin ring",rh,AL,"Al 7075-T6 (hard-anodised grooves) or 42CrMo4")
# --- 8b spacer ring: retains the ring pins, clamped by the crossed roller bearing outer ring
add("Pin retaining spacer ring",tube(45,36,50,54),ALD,"Al 7075-T6")
# --- 9 ring pins
pins=None
for x,y in polar(N,R): c=CYL(rp,34.05,49.95,(x,y)); pins=c if pins is None else pins.fuse(c)
add("Ring pins D6 x 16 (16 off)",pins,STEEL,"52100 dowel, h5",qty=1)
# --- 10 front cover ring
fc=tube(55,40,67,70); fc=holes(fc,polar(8,P["bolt_r"],22.5),1.7,66,71)
add("Front cover ring",fc,ALD,"Al 6061-T6, black anodised")
# --- 11 cycloid discs (local frame at disc centre)
def disc(phase):
    pts=cyc_profile(phase); bs=Part.BSplineCurve(); bs.interpolate(pts,PeriodicFlag=True)
    f=Part.Face(Part.Wire(bs.toShape())); d=f.extrude(V(0,0,P["t_disc"]))
    d=d.cut(CYL(P["bore_disc"]/2,-1,8))
    hr=P["d_opin"]/2+e+P["hole_gap"]
    for x,y in polar(P["n_opin"],P["Rh"]): d=d.cut(CYL(hr,-1,8,(x,y)))
    return d
add("Cycloid disc A",disc(0),DISC,"20CrMnTi carburised, profile ground",moving="discA")
add("Cycloid disc B",disc(-180.0/I),DISC,"20CrMnTi carburised, profile ground",moving="discB")
# --- 12 output carrier, output pins, output flange
ca=CYL(33,50,54).cut(CYL(12,49,55))
ca=holes(ca,polar(6,P["Rh"]),P["d_opin"]/2,49,55)
ca=csink(ca,polar(6,19,30),50,6.0,3.4,10,down=True)
add("Output pin carrier",ca,STEEL,"42CrMo4, QT",moving="out")
op=None
for x,y in polar(6,P["Rh"]): c=CYL(P["d_opin"]/2,34.2,64,(x,y)); op=c if op is None else op.fuse(c)
add("Output pins D6 x 30 (6 off)",op,STEEL,"52100 dowel, m6 press fit in carrier, close slide fit in flange",moving="out")
fl=CYL(30,54,67).fuse(CYL(37,67,74))                 # face at z=74, 1 mm above the M3 screw heads (z=73)
fl=fl.cut(CYL(12,53,55)).cut(CYL(10.5,53,57))         # D21 relief: touches the 61802 outer ring only
fl=holes(fl,polar(6,19,30),1.25,53,62)            # M3 for the carrier screws
fl=holes(fl,polar(6,P["Rh"]),P["d_opin"]/2,53,64.2)  # output pins supported 10 mm deep in the flange
fl=holes(fl,polar(6,25,30),1.65,65,75)            # M4 output interface on PCD 50, 9 deep, blind
fl=fl.cut(CYL(15,73,75))                            # 1 mm pilot recess D30
fl=fl.cut(CYL(4,60,75))                             # centre vent / cable hole
add("Output flange",fl,AL,"Al 7075-T6",moving="out")
# --- 13 fasteners
def shcs(L,d=3,dk=5.5,k=3):
    return CYL(d/2*0.92,0,L).fuse(CYL(dk/2,L,L+k)).cut(Part.makeCylinder(1.3,2,V(0,0,L+k-2)))
b=None
for x,y in polar(8,P["bolt_r"],22.5):
    s=shcs(45); s.translate(V(x,y,70-45)); b=s if b is None else b.fuse(s)
add("M3x45 SHCS, ISO 4762 (8 off)",b,DARK,"12.9 steel")
b=None
for x,y in polar(6,19,30):
    s=Part.makeCone(3.0,1.5,1.3,V(x,y,50),V(0,0,1)).fuse(CYL(1.38,50,62,(x,y)))
    b=s if b is None else b.fuse(s)
add("M3x12 countersunk, ISO 10642 (6 off)",b,DARK,"10.9 steel",moving="out")
b=None
for x,y in polar(4,33,45):
    s=Part.makeCone(2.5,1.25,1.25,V(x,y,0),V(0,0,1)).fuse(CYL(1.2,0,6,(x,y))); b=s if b is None else b.fuse(s)
add("M2.5x6 countersunk (4 off)",b,DARK,"steel")
if not os.environ.get("NOSAVE"): json.dump({k:{kk:vv for kk,vv in v.items() if kk!="shape"} for k,v in parts.items()},open(os.path.join(OUT,"parts.json"),"w"),indent=1)
# ================= placement for a given input angle phi (deg)
def placement(kind,phi):
    out=-phi/I
    if kind=="rot": return App.Placement(V(0,0,0),App.Rotation(V(0,0,1),phi))
    if kind=="out": return App.Placement(V(0,0,0),App.Rotation(V(0,0,1),out))
    if kind=="discA": a=math.radians(phi); return App.Placement(V(e*math.cos(a),e*math.sin(a),34.5),App.Rotation(V(0,0,1),out))
    if kind=="discB": a=math.radians(phi+180); return App.Placement(V(e*math.cos(a),e*math.sin(a),42.0),App.Rotation(V(0,0,1),out))
    return App.Placement()
def cam_shapes(phi):
    s=parts["61805 cam bearing"]["shape"]; a=math.radians(phi); r=[]
    for zz,sg in ((34.5,1),(42.0,-1)):
        c=s.copy(); c.translate(V(sg*e*math.cos(a),sg*e*math.sin(a),zz)); r.append(c)
    return r
def world(name,phi):
    p=parts[name]
    if p["moving"]=="cam": return Part.makeCompound(cam_shapes(phi))
    s=p["shape"].copy(); s.Placement=placement(p["moving"],phi); return s
if not os.environ.get("NOSAVE"):
    phi=float(os.environ.get("PHI","0"))
    for d in list(App.listDocuments().values()):          # close the model from an earlier run
        if d.Name.startswith(("CycloidActuator","Cycloid_Actuator")): App.closeDocument(d.Name)
    doc=App.newDocument("CycloidActuator")
    for n,p in parts.items():
        o=doc.addObject("Part::Feature",n.replace(" ","_")[:40]); o.Label=n; o.Shape=world(n,phi)
        try: o.ViewObject.ShapeColor=p["color"]
        except Exception: pass
    doc.recompute(); doc.saveAs(os.path.join(OUT,"Cycloid_Actuator.FCStd"))
    import Import; Import.export([o for o in doc.Objects],os.path.join(OUT,"Cycloid_Actuator.step"))
    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
    print("saved",len(parts),"parts to",OUT)
