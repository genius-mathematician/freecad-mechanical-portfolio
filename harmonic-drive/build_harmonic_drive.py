import FreeCAD as App, Part, Sketcher, Draft, math, re, time, os
V=App.Vector; C=Sketcher.Constraint
doc=App.newDocument("HarmonicDrive"); t00=time.time()
par=doc.addObject("App::VarSet","Par"); par.Label="Parameters"
T={"L":"App::PropertyLength","A":"App::PropertyAngle","I":"App::PropertyInteger","F":"App::PropertyFloat","S":"App::PropertyString","P":"App::PropertyPressure","K":"App::PropertyStiffness"}
names=set()
def inp(n,t,v,d,g="1 Inputs"): par.addProperty(T[t],n,g,d); setattr(par,n,v); names.add(n)
def der(n,t,e,d,g="3 Derived"):
    e=re.sub(r"\bm\b","mdl",e); par.addProperty(T[t],n,g,d)
    try: par.setExpression(n,e); names.add(n)
    except Exception as x: print("EXPR",n,e,x); raise
inp("ratio_in","I",100,"Requested reduction ratio, 50 to 160")
inp("size_dia","L",60,"Flexspline pitch diameter, undeformed (fixes the frame size)")
inp("defl_coef","F",1.0,"Wave-generator radial deflection / module")
inp("add_fs","F",.55,"Flexspline addendum / module")
inp("add_cs","F",.55,"Circular-spline addendum / module")
inp("ded","F",.75,"Dedendum / module, both gears")
inp("flank","A",30,"Straight-flank pressure angle")
inp("backlash","F",.08,"Flexspline tooth thinning / module")
inp("rim_in","L",.8,"Flexspline rim thickness under the teeth")
inp("wall_in","L",.4,"Flexspline cup wall thickness")
inp("diaph_in","L",.6,"Flexspline diaphragm thickness")
inp("face","L",12,"Flexspline face width")
inp("cup_len_in","L",38,"Flexspline overall length")
inp("boss_dia","L",30,"Flexspline boss diameter"); inp("boss_thk","L",4,"Boss thickness")
inp("boss_bore","L",12,"Boss bore"); inp("boss_pcd","L",22,"Boss bolt circle"); inp("boss_n","I",6,"Boss bolt count"); inp("boss_hole","L",4.5,"Boss bolt hole")
inp("cs_od_in","L",85,"Circular spline outside diameter"); inp("cs_width","L",14,"Circular spline width")
inp("cs_pcd","L",75,"Circular spline bolt circle"); inp("cs_n","I",8,"Circular spline bolt count"); inp("cs_hole","L",4.5,"Circular spline bolt hole")
inp("ball_dia","L",4.762,"Bearing ball diameter (3/16 in)"); inp("ball_n_in","I",23,"Ball count")
inp("brg_sec","L",7.5,"Bearing radial section"); inp("brg_w","L",10,"Bearing and cam width"); inp("land","L",2.1,"Race land thickness")
inp("cam_bore_in","L",14,"Cam bore"); inp("key_w","L",5,"Cam keyway width"); inp("key_t","L",2.3,"Cam keyway depth in hub")
inp("explode","L",45,"Spacing of the exploded view"); inp("E_mod","P","206000 MPa","Flexspline Young's modulus"); inp("nu","F",.3,"Poisson's ratio")
G="2 Guarded values"
def grd(n,t,e,d): der(n,t,e,d,G)
grd("ratio","I","min(max(ratio_in; 50); 160)","Ratio used")
grd("k_w","F","min(max(defl_coef; 0.9); 1)","Deflection used. Above 1 the tooth flanks collide")
grd("ha_max","F","min((1 + k_w) / 2 - 0.1; ded - 0.1)","Largest addendum: teeth must clear on the minor axis and at the root")
grd("ha_f","F","min(max(add_fs; 0.3); ha_max)","Flexspline addendum used"); grd("ha_c","F","min(max(add_cs; 0.3); ha_max)","Circular spline addendum used")
grd("bl","F","min(max(backlash; 0.04); 0.2)","Tooth thinning used")
grd("pa","A","min(max(flank; 20 deg); 35 deg)","Flank angle used")
grd("t_rim","L","min(max(rim_in; 0.006 * size_dia); 0.02 * size_dia)","Rim thickness used")
grd("t_wall","L","min(max(wall_in; 0.004 * size_dia); t_rim)","Wall thickness used")
grd("t_dia","L","min(max(diaph_in; t_wall); 0.5 * boss_thk)","Diaphragm thickness used")
grd("cup_len","L","max(cup_len_in; 0.5 * size_dia)","Cup length used")
der("zf","I","2 * ratio","Flexspline teeth"); der("zc","I","zf + 2","Circular spline teeth")
der("mdl","L","size_dia / zf","Module"); der("w0","L","k_w * m","Radial deflection at the major axis")
der("rn","L","size_dia / 2 - ded * m - t_rim / 2","Rim neutral radius")
der("na","L","rn + w0","Neutral curve semi-major axis"); der("nb","L","2 * rn * (1 - (w0 / rn)^2 / 4) - na","Neutral curve semi-minor axis, constant perimeter")
der("rc","L","m * zc / 2","Circular spline pitch radius")
grd("cs_od","L","max(cs_od_in; max(2 * rc + 12 mm; cs_pcd + cs_hole + 4 mm))","Circular spline OD used")
der("wa","L","na - t_rim / 2","Wave generator semi-major axis"); der("wb","L","nb - t_rim / 2","Wave generator semi-minor axis")
der("ba","L","wa - brg_sec / 2","Ball path semi-major"); der("bb","L","wb - brg_sec / 2","Ball path semi-minor")
der("ca","L","wa - brg_sec","Cam semi-major"); der("cb","L","wb - brg_sec","Cam semi-minor")
grd("ball_n","I","min(ball_n_in; floor(pi * (ba + bb) / (1.08 * ball_dia)))","Ball count used")
grd("cam_bore","L","min(cam_bore_in; 2 * (cb - key_t - 6 mm))","Cam bore used")
der("z_tr","L","face + 1 mm","End of rim"); der("z_w","L","face + 4 mm","Start of cup wall")
der("r_out","L","3 mm","Outer corner radius"); der("z_c","L","cup_len - r_out","Start of corner radius")
der("lam","F","(z_c - z_w) / (z_c - z_tr)","Remaining deflection at start of cup wall")
K="4 Checks"
der("minor_gap","L","(rc - ha_c * m) - (nb + t_rim / 2 + (ded + ha_f) * m)","Tooth tip gap on the minor axis (must be positive)",K)
der("root_gap","L","(rc + ded * m) - (na + t_rim / 2 + (ded + ha_f) * m)","Root clearance on the major axis (must be positive)",K)
der("tip_land","L","m * ((pi / 2 - bl) / 2 - ha_f * tan(pa)) * 2","Flexspline tip land (must be positive)",K)
der("rim_stress","P","1.5 * E_mod * t_rim * w0 / rn^2","Rim bending stress from ovalising, nominal",K)
der("c_b","F","boss_dia / (2 * rn)","Boss radius / cup radius",K)
der("k_axial","K","4 * pi / 3 * E_mod * t_dia^3 / (1 - nu^2) / rn^2 / ((1 - c_b^2) - 4 * c_b^2 * log(c_b)^2 / (1 - c_b^2))","Axial stiffness estimate: diaphragm as thin annular plate, both edges without slope",K)
q=" + ".join(f"({a} == {b} ? 0 : 1)" for a,b in [("ratio","ratio_in"),("k_w","defl_coef"),("ha_f","add_fs"),("ha_c","add_cs"),("bl","backlash"),("pa","flank"),("t_rim","rim_in"),("t_wall","wall_in"),("t_dia","diaph_in"),("cup_len","cup_len_in"),("cs_od","cs_od_in"),("ball_n","ball_n_in"),("cam_bore","cam_bore_in")])
der("n_clamped","I",q,"Number of inputs overridden by a guard",K)
der("status","S","min(minor_gap; min(root_gap; tip_land)) <= 0 mm ? <<INTERFERENCE>> : (n_clamped > 0 ? <<INPUT LIMITED BY GUARD>> : <<OK>>)","Design status",K)
doc.recompute()
def g(e):
    r=par.evalExpression(X(e)); return float(getattr(r,"Value",r))
X=lambda e:re.sub(r'\b([A-Za-z]\w*)\b(?!\()',lambda k:"Par."+k[1] if k[1] in names else k[1],re.sub(r"\bm\b","mdl",e))
# ---------- helpers
def newbody(n,label): b=doc.addObject("PartDesign::Body",n); b.Label=label; return b
def org(b,r): return next(f for f in b.Origin.OriginFeatures if f.Role==r)
def sk(b,n,plane="XY_Plane",z=None):
    s=b.newObject("Sketcher::SketchObject",n); s.AttachmentSupport=[(org(b,plane),"")]; s.MapMode="FlatFace"
    if z: s.setExpression(".AttachmentOffset.Base.z",X(z))
    return s
def con(s,e,*a):
    k=s.addConstraint(C(*a)); s.setExpression(f"Constraints[{k}]",X(e)); return k
def ell(s,a,b):
    A,B=g(a),g(b); i=s.addGeometry(Part.Ellipse(V(A,0,0),V(0,B,0),V(0,0,0)),False); s.exposeInternalGeometry(i)
    s.addConstraint(C("Coincident",i,3,-1,1)); s.addConstraint(C("PointOnObject",i+1,1,-1))
    con(s,f"2 * ({a})","Distance",i+1,2*A); con(s,f"2 * ({b})","Distance",i+2,2*B)
def circ(s,r,x=None):
    i=s.addGeometry(Part.Circle(V(g(x) if x else 0,0,0),V(0,0,1),g(r)),False)
    if x: s.addConstraint(C("PointOnObject",i,3,-1)); con(s,x,"DistanceX",-1,1,i,3,g(x))
    else: s.addConstraint(C("Coincident",i,3,-1,1))
    con(s,r,"Radius",i,g(r))
def prof(s,pts,arcs={}):
    """closed profile; pts=[(x,y) expressions]; arcs={edge index:(radius expr, cx, cy)}"""
    P=[V(g(x),g(y),0) for x,y in pts]; n=len(P); geo=[]; cw={}
    for i in range(n):
        a,b=P[i],P[(i+1)%n]
        if i in arcs:
            c=V(g(arcs[i][1]),g(arcs[i][2]),0); u=((a-c).normalize()+(b-c).normalize()).normalize()
            md=c+u*g(arcs[i][0]); ccw=(a-c).cross(b-c).z>0; geo.append(Part.Arc(a,md,b) if ccw else Part.Arc(b,md,a)); cw[i]=not ccw
        else: geo.append(Part.LineSegment(a,b))
    s.addGeometry(geo,False)
    flip=cw
    def end(i,which): return 3-which if flip.get(i) else which
    for i in range(n): s.addConstraint(C("Coincident",i,end(i,2),(i+1)%n,end((i+1)%n,1)))
    skipx,skipy=set(),set()
    for i in range(n-1):
        if i in arcs: continue
        if pts[i][0]==pts[i+1][0]: s.addConstraint(C("Vertical",i)); skipx.add(i+1)
        elif pts[i][1]==pts[i+1][1]: s.addConstraint(C("Horizontal",i)); skipy.add(i+1)
    for i,(x,y) in enumerate(pts):
        e=end(i,1)
        if i not in skipx:
            if x=="0 mm": s.addConstraint(C("PointOnObject",i,e,-2))
            else: con(s,x,"DistanceX",-1,1,i,e,g(x))
        if i not in skipy:
            if y=="0 mm": s.addConstraint(C("PointOnObject",i,e,-1))
            else: con(s,y,"DistanceY",-1,1,i,e,g(y))
    for i,(r,_,cy) in arcs.items(): con(s,cy,"DistanceY",-1,1,i,3,g(cy))  # centre, not radius: one solution only, so arcs cannot flip
def trap(s,y0,x0,y1,x1,axis="y"):
    """trapezoid symmetric about a sketch axis"""
    Y0,X0,Y1,X1=map(g,(y0,x0,y1,x1)); f=(lambda a,b:V(a,b,0)) if axis=="y" else (lambda a,b:V(b,a,0))
    p=[f(-X0,Y0),f(X0,Y0),f(X1,Y1),f(-X1,Y1)]; s.addGeometry([Part.LineSegment(p[i],p[(i+1)%4]) for i in range(4)],False)
    for i in range(4): s.addConstraint(C("Coincident",i,2,(i+1)%4,1))
    ax=-2 if axis=="y" else -1; D1,D2=("DistanceX","DistanceY") if axis=="y" else ("DistanceY","DistanceX")
    s.addConstraint(C("Symmetric",0,1,0,2,ax)); s.addConstraint(C("Symmetric",2,1,2,2,ax))
    con(s,f"2 * ({x0})",D1,0,1,0,2,2*X0); con(s,f"2 * ({x1})",D1,2,2,2,1,2*X1)
    con(s,y0,D2,-1,1,0,1,Y0); con(s,y1,D2,-1,1,2,1,Y1)
def chk(f):
    if not f.isValid() or f.Shape.isNull(): raise RuntimeError(f.Name+" "+f.getStatusString())
    print(f"{time.time()-t00:6.1f}s {f.Name:22s} valid={f.Shape.isValid()} solids={len(f.Shape.Solids)} {f.Shape.Volume/1e3:.3f} cm3",flush=True); return f
def ft(b,kind,n,s,**k):
    f=b.newObject("PartDesign::"+kind,n); f.Profile=s; s.Visibility=False
    for a,v in k.items():
        if a=="L": f.Length=5; f.setExpression("Length",X(v))
        elif a=="axis": f.ReferenceAxis=v
        else: setattr(f,a,v)
    b.Tip=f; doc.recompute(); return chk(f)
def polar(b,n,orig,count):
    p=b.newObject("PartDesign::PolarPattern",n); p.Originals=[orig]; p.Axis=(org(b,"Z_Axis"),[""]); p.Angle=360; p.Occurrences=2; p.setExpression("Occurrences",X(count)); b.Tip=p; doc.recompute(); return chk(p)
def rev(b,n,s): return ft(b,"Revolution",n,s,axis=(s,["V_Axis"]),Angle=360)
HF="((pi / 2 - bl) * m / 2)"   # flexspline half thickness at pitch line
# ---------- circular spline
b=newbody("CircularSpline","Circular Spline"); zo="(face - cs_width) / 2"
s=sk(b,"Sk_CS_Ring","XZ_Plane"); ri="rc - ha_c * m"; ro="cs_od / 2"
h="cs_width / 2"; mid="face / 2"
prof(s,[(ri,f"{mid} - {h}"),(f"{ro} - 1 mm",f"{mid} - {h}"),(ro,f"{mid} - {h} + 1 mm"),(ro,f"{mid} + {h} - 1 mm"),(f"{ro} - 1 mm",f"{mid} + {h}"),(ri,f"{mid} + {h}")])
rev(b,"CS_Ring",s)
s=sk(b,"Sk_CS_Bolt",z=f"{mid} - {h}"); circ(s,"cs_hole / 2","cs_pcd / 2"); f=ft(b,"Pocket","CS_Bolt_Hole",s,L="cs_width",Reversed=True); polar(b,"CS_Bolt_Pattern",f,"cs_n")
s=sk(b,"Sk_CS_ToothSpace",z=f"{mid} - {h}")
trap(s,"rc - (ha_c + 0.2) * m","m * (pi / 4 + (ha_c + 0.2) * tan(pa))","rc + ded * m","m * (pi / 4 - ded * tan(pa))","x")
f=ft(b,"Pocket","CS_ToothSpace",s,L="cs_width",Reversed=True); polar(b,"CS_Teeth",f,"zc")
# ---------- flexspline profile pieces (shared by both states)
ci="r_out - t_dia"; rwo="rn + t_wall / 2"; rwi="rn - t_wall / 2"
def endcap():   # corner, diaphragm and boss from the wall outwards
    pts=[(rwo,"z_c"),(f"{rwo} - r_out","cup_len"),("boss_bore / 2","cup_len"),("boss_bore / 2","cup_len - boss_thk"),("boss_dia / 2","cup_len - boss_thk"),("boss_dia / 2","cup_len - t_dia - 1.5 mm"),
         ("boss_dia / 2 + 1.5 mm","cup_len - t_dia"),(f"{rwi} - ({ci})","cup_len - t_dia"),(rwi,"z_c")]
    return pts,{0:("r_out",f"{rwo} - r_out","z_c"),5:("1.5 mm","boss_dia / 2 + 1.5 mm","cup_len - t_dia - 1.5 mm"),7:(ci,f"{rwi} - ({ci})","z_c")}
def bosshole(b,p):
    s=sk(b,f"Sk_{p}_Bolt",z="cup_len"); circ(s,"boss_hole / 2","boss_pcd / 2"); f=ft(b,"Pocket",p+"_Bolt_Hole",s,L="boss_thk"); return polar(b,p+"_Bolt_Pattern",f,"boss_n")
# as manufactured (round)
b=newbody("FlexsplineMade","Flexspline, as manufactured")
pts,ar=endcap(); pre=[("rn + t_rim / 2","0 mm"),("rn + t_rim / 2","z_tr"),(rwo,"z_w")]; post=[(rwi,"z_w"),("rn - t_rim / 2","z_tr"),("rn - t_rim / 2","0 mm")]
s=sk(b,"Sk_FM_Cup","XZ_Plane"); prof(s,pre+pts+post,{k+3:v for k,v in ar.items()}); rev(b,"FM_Cup",s); bosshole(b,"FM")
s=sk(b,"Sk_FM_Tooth"); R0="rn + t_rim / 2"
trap(s,f"{R0} - 0.15 * t_rim",f"{HF} + ded * m * tan(pa)","size_dia / 2 + ha_f * m",f"{HF} - ha_f * m * tan(pa)","x"); f=ft(b,"Pad","FM_Tooth",s,L="face"); polar(b,"FM_Teeth",f,"zf")
# installed (ovalised by the wave generator)
b=newbody("FlexsplineCup","Flexspline cup, installed")
sa="rn + lam * w0"; sb="rn - lam * (rn - nb)"
def E_(n,z,d): s=sk(b,n,z=z); ell(s,*d); return s
def loft(kind,n,s1,s2):
    f=b.newObject("PartDesign::"+kind,n); f.Profile=s1; f.Sections=[s2]; f.Ruled=True; s1.Visibility=s2.Visibility=False; b.Tip=f; doc.recompute(); return chk(f)
o1=("na + t_rim / 2","nb + t_rim / 2"); i1=("na - t_rim / 2","nb - t_rim / 2"); o2=(f"{sa} + t_wall / 2",f"{sb} + t_wall / 2"); i2=(f"{sa} - t_wall / 2",f"{sb} - t_wall / 2")
ft(b,"Pad","FC_Rim",E_("Sk_FC_Rim",None,o1),L="z_tr")
loft("AdditiveLoft","FC_Transition",E_("Sk_FC_T1","z_tr",o1),E_("Sk_FC_T2","z_w",o2))
sc=sk(b,"Sk_FC_W2",z="z_c"); circ(sc,rwo); loft("AdditiveLoft","FC_Wall",E_("Sk_FC_W1","z_w",o2),sc)
s=sk(b,"Sk_FC_End","XZ_Plane"); prof(s,[("0 mm","z_c"),(rwo,"z_c"),(f"{rwo} - r_out","cup_len"),("0 mm","cup_len")],{1:("r_out",f"{rwo} - r_out","z_c")}); rev(b,"FC_End",s)
ft(b,"Pocket","FC_Rim_Bore",E_("Sk_FC_RimBore",None,i1),L="z_tr",Reversed=True)
loft("SubtractiveLoft","FC_Transition_Bore",E_("Sk_FC_T1B","z_tr",i1),E_("Sk_FC_T2B","z_w",i2))
sc=sk(b,"Sk_FC_W2B",z="z_c"); circ(sc,rwi); loft("SubtractiveLoft","FC_Wall_Bore",E_("Sk_FC_W1B","z_w",i2),sc)
s=sk(b,"Sk_FC_EndBore","XZ_Plane"); prof(s,[("0 mm","z_c"),(rwi,"z_c"),(f"{rwi} - ({ci})","cup_len - t_dia"),("0 mm","cup_len - t_dia")],{1:(ci,f"{rwi} - ({ci})","z_c")})
ft(b,"Groove","FC_End_Bore",s,axis=(s,["V_Axis"]),Angle=360)
s=sk(b,"Sk_FC_Boss","XZ_Plane"); bz="cup_len - t_dia / 2"
prof(s,[("0 mm","cup_len - boss_thk"),("boss_dia / 2","cup_len - boss_thk"),("boss_dia / 2","cup_len - t_dia - 1.5 mm"),("boss_dia / 2 + 1.5 mm","cup_len - t_dia"),("boss_dia / 2 + 1.5 mm",bz),("0 mm",bz)],{2:("1.5 mm","boss_dia / 2 + 1.5 mm","cup_len - t_dia - 1.5 mm")}); rev(b,"FC_Boss",s)
s=sk(b,"Sk_FC_BossBore",z="cup_len"); circ(s,"boss_bore / 2"); ft(b,"Pocket","FC_Boss_Bore",s,L="boss_thk"); bosshole(b,"FC")
# teeth along the deformed neutral curve, equal arc length
tb=newbody("FlexTooth","Flexspline tooth (array seed)"); s=sk(tb,"Sk_Tooth","XZ_Plane")
trap(s,"0.35 * t_rim",f"{HF} + ded * m * tan(pa)","t_rim / 2 + (ded + ha_f) * m",f"{HF} - ha_f * m * tan(pa)"); ft(tb,"Pad","Tooth",s,L="face",Reversed=True)
def path(n,a,b_,z=None):
    e=doc.addObject("Part::Ellipse",n); e.MajorRadius=99; e.setExpression("MajorRadius",X(a)); e.setExpression("MinorRadius",X(b_))
    if z: e.setExpression(".Placement.Base.z",X(z))
    e.Visibility=False; doc.recompute(); return e
def parr(n,label,base,p,count):
    a=Draft.make_path_array(base,p,count=4,align=True); a.Label=label; a.setExpression("Count",X(count)); base.Visibility=False; doc.recompute(); return chk(a)
ta=parr("FS_Teeth","Flexspline teeth",tb,path("NeutralCurve","na","nb"),"zf")
fs=doc.addObject("Part::MultiFuse","Flexspline"); fs.Label="Flexspline"; fs.Shapes=[b,ta]; fs.Refine=True; doc.recompute(); chk(fs)
# thin slice of the round part on the XZ plane: source for clean wall-thickness details on the drawing
for t,(x0,z0,w,h) in {"B":("rn - 5.5 mm","cup_len - 5.5 mm","7 mm","7 mm"),"C":("rn - 3.5 mm","face - 2.5 mm","7 mm","7 mm")}.items():
    bx_=doc.addObject("Part::Box","SliceBox"+t); bx_.Width=.02; bx_.setExpression("Length",X(w)); bx_.setExpression("Height",X(h))
    bx_.setExpression(".Placement.Base.x",X(x0)); bx_.Placement.Base.y=-.02; bx_.setExpression(".Placement.Base.y","-0.02 mm"); bx_.setExpression(".Placement.Base.z",X(z0)); bx_.Visibility=False
    sl=doc.addObject("Part::Common","WallSlice"+t); sl.Base=doc.FlexsplineMade; sl.Tool=bx_; doc.recompute(); chk(sl); sl.Visibility=False
# ---------- wave generator
zb="face / 2 - brg_w / 2"; rg="0.52 * ball_dia"
b=newbody("Cam","Wave Generator Cam"); ft(b,"Pad","Cam_Blank",E_("Sk_Cam",zb,("ca","cb")),L="brg_w")
s=sk(b,"Sk_Cam_Bore",z=zb); circ(s,"cam_bore / 2"); ft(b,"Pocket","Cam_Bore",s,L="brg_w",Reversed=True)
s=sk(b,"Sk_Cam_Key",z=zb); trap(s,"0.3 * cam_bore","key_w / 2","cam_bore / 2 + key_t","key_w / 2"); ft(b,"Pocket","Cam_Keyway",s,L="brg_w",Reversed=True)
def race(n,label,outer,inner,off):
    global b
    b=newbody(n,label); ft(b,"Pad",n+"_Blank",E_("Sk_"+n,zb,outer),L="brg_w"); ft(b,"Pocket",n+"_Bore",E_(f"Sk_{n}_Bore",zb,inner),L="brg_w",Reversed=True)
    sp=E_(f"Sk_{n}_Spine","face / 2",("ba","bb")); p=sk(b,f"Sk_{n}_Groove","XZ_Plane")
    cx,cz,R=g("ba"+off),g("face / 2"),g(rg); sg=1 if "Outer" in n else -1; h_=math.pi/2
    p.addGeometry([Part.ArcOfCircle(Part.Circle(V(cx,cz,0),V(0,0,1),R),-h_ if sg>0 else h_,h_ if sg>0 else 3*h_),Part.LineSegment(V(cx,cz+sg*R,0),V(cx,cz-sg*R,0))],False)
    p.addConstraint([C("Coincident",0,2,1,1),C("Coincident",1,2,0,1),C("PointOnObject",0,3,1),C("Vertical",1)])
    con(p,"ba"+off,"DistanceX",-1,1,0,3,cx); con(p,"face / 2","DistanceY",-1,1,0,3,cz); con(p,rg,"Radius",0,R)
    f=b.newObject("PartDesign::SubtractivePipe",n+"_Groove"); f.Profile=p; f.Spine=sp; f.Mode="Standard"; p.Visibility=sp.Visibility=False; b.Tip=f; doc.recompute(); return chk(f)
race("InnerRace","Flexible Bearing Inner Race",("ca + land","cb + land"),("ca","cb")," + 0.02 * ball_dia")
race("OuterRace","Flexible Bearing Outer Race",("wa","wb"),("wa - land","wb - land")," - 0.02 * ball_dia")
bl=doc.addObject("Part::Sphere","Ball"); bl.Radius=2; bl.setExpression("Radius",X("ball_dia / 2")); doc.recompute()
balls=parr("Balls","Bearing balls",bl,path("BallPath","ba","bb","face / 2"),"ball_n")
# ---------- assembly and exploded copy
parts=[("CircularSpline",0),("FlexSpline",0)]
def asm(n,label,ks):
    a=doc.addObject("App::Part",n); a.Label=label
    for (o,lab),k in zip([(doc.FlexsplineCup and fs,"Flexspline"),(doc.CircularSpline,"Circular Spline"),(doc.OuterRace,"Bearing Outer Race"),(balls,"Bearing Balls"),(doc.InnerRace,"Bearing Inner Race"),(doc.Cam,"Cam")],ks):
        l=a.newObject("App::Link",n+"_"+o.Name); l.LinkedObject=o; l.Label=lab if not ks[0] else lab+" (exploded)"; l.LinkTransform=True
        if any(ks): l.setExpression(".Placement.Base.z",X(f"{k} * explode"))
    return a
asm("Assembly","Harmonic Drive Assembly",[0]*6); asm("Exploded","Exploded View",[1.6,.6,-.1,-.55,-1.0,-1.5])
bom=doc.addObject("Spreadsheet::Sheet","BOM")
rows=[("Item","Part","Qty","Material (proposed)"),("1","Flexspline","1","34CrNiMo6, Q+T"),("2","Circular spline","1","42CrMo4, Q+T"),("3","Bearing outer race, flexible","1","100Cr6"),("4","Ball, 3/16 in","=Par.ball_n","100Cr6"),("5","Bearing inner race, flexible","1","100Cr6"),("6","Wave generator cam","1","C45")]
for i,r in enumerate(rows,1):
    for c,v in zip("ABCD",r): bom.set(f"{c}{i}",v)
bom.setStyle("A1:D1","bold"); bom.setAlignment(f"A1:A{len(rows)}","center"); bom.setAlignment(f"C1:C{len(rows)}","center")
for c,w in zip("ABCD",(45,190,40,150)): bom.setColumnWidth(c,w)
doc.recompute()
bad=[o.Name for o in doc.Objects if not o.isValid()]; sks=[o for o in doc.Objects if o.TypeId.startswith("Sketcher")]
print("invalid:",bad,"| sketches",len(sks),"not fully constrained:",[o.Name for o in sks if not o.FullyConstrained])
print({k:str(getattr(par,k)) for k in("ratio","zf","zc","mdl","na","nb","minor_gap","root_gap","tip_land","rim_stress","k_axial","c_b","n_clamped","status")})
doc.saveAs(os.path.expanduser("~/Harmonic_Drive_rebuilt.FCStd")); print("total",time.time()-t00)
