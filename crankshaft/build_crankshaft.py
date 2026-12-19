import FreeCAD as App, Part, Sketcher, math, os
V=App.Vector
doc=App.newDocument("Crankshaft")
ss=doc.addObject("Spreadsheet::Sheet","Params")
P=[("stroke",86,"mm","Piston stroke"),("main_dia",55,"mm","Main journal diameter"),("main_width",24,"mm","Main journal width"),
("pin_dia",48,"mm","Crankpin diameter"),("pin_width",26,"mm","Crankpin width"),("web_thk",19,"mm","Web thickness, shoulders included"),
("shoulder",1,"mm","Thrust shoulder height"),("shoulder_w",6,"mm","Thrust shoulder radial width"),
("web_top_r",35,"mm","Web radius around crankpin"),("neck_x",38,"mm","Web half-width at the neck"),("neck_z",5,"mm","Neck distance below crank axis"),
("cw_radius",72,"mm","Counterweight outer radius"),("cw_z",18,"mm","Counterweight corner distance below axis"),
("fillet_r",2.5,"mm","Journal fillet radius"),("oil_dia",5,"mm","Oil drilling diameter"),
("gear_dia",40,"mm","Timing gear seat diameter"),("gear_len",30,"mm","Timing gear seat length"),
("nose_dia",32,"mm","Pulley seat diameter"),("nose_len",40,"mm","Pulley seat length"),
("key_w",10,"mm","Keyway width"),("key_t",5,"mm","Keyway depth in shaft"),("key_len",28,"mm","Keyway overall length"),
("flange_dia",92,"mm","Flywheel flange diameter"),("flange_thk",16,"mm","Flywheel flange thickness"),
("bolt_pcd",72,"mm","Flywheel bolt circle"),("bolt_n",8,"","Number of flywheel bolts"),
("pilot_dia",22,"mm","Pilot bearing bore"),("pilot_depth",18,"mm","Pilot bore depth")]
ss.set("A1","Parameter");ss.set("B1","Value");ss.set("C1","Description")
for i,(n,v,u,d) in enumerate(P,2):
    ss.set(f"A{i}",n);ss.set(f"B{i}",f"={v}{' '+u if u else ''}");ss.setAlias(f"B{i}",n);ss.set(f"C{i}",d)
i=len(P)+3
for n,e,d in [("throw","=stroke / 2","Crank radius (derived)"),("pitch","=main_width + pin_width + 2 * web_thk","Cylinder bore spacing (derived)")]:
    ss.set(f"A{i}",n);ss.set(f"B{i}",e);ss.setAlias(f"B{i}",n);ss.set(f"C{i}",d);i+=1
ss.setStyle("A1:C1","bold");ss.setColumnWidth("A",110);ss.setColumnWidth("C",300)
doc.recompute()
g=lambda n: float(getattr(ss,n).Value if hasattr(getattr(ss,n),'Value') else getattr(ss,n))
S=lambda e: __import__('re').sub(r'\b([a-z]\w*)\b(?!\()',lambda m:'Params.'+m[1] if m[1] in names else m[1],e)
names={p[0] for p in P}|{"throw","pitch"}
body=doc.addObject("PartDesign::Body","Body");body.Label="Crankshaft"
o={f.Role:f for f in body.Origin.OriginFeatures}
def sk(name,x="0 mm",plane="YZ_Plane"):
    s=body.newObject("Sketcher::SketchObject",name);s.AttachmentSupport=[(o[plane],"")];s.MapMode="FlatFace"
    s.setExpression(".AttachmentOffset.Base.z",S(x)) if x!="0 mm" else None
    return s
def con(s,name,expr,*a):
    k=s.addConstraint(Sketcher.Constraint(*a));s.renameConstraint(k,name);s.setExpression("Constraints."+name,S(expr));return k
def circ(s,dia,z=None):
    c=s.addGeometry(Part.Circle(V(0,g("throw") if z else 0,0),V(0,0,1),20),False)
    if z: s.addConstraint(Sketcher.Constraint("PointOnObject",c,3,-2)); con(s,"offset",z,"DistanceY",-1,1,c,3,g("throw"))
    else: s.addConstraint(Sketcher.Constraint("Coincident",c,3,-1,1))
    con(s,"dia",dia,"Diameter",c,40.0)
def pad(name,s,L,rev=False):
    f=body.newObject("PartDesign::Pad",name);f.Profile=s;f.Length=10;f.setExpression("Length",S(L));f.Reversed=rev
    s.Visibility=False;doc.recompute();chk(f);return f
def chk(f):
    sh=f.Shape
    print(f"{f.Name:18s} {f.getStatusString():8s} valid={sh.isValid()} solids={len(sh.Solids)} vol={sh.Volume/1e3:.2f} cm3",flush=True)
def cyl(name,dia,x,L,z=None,rev=False):
    s=sk("Sk_"+name,x);circ(s,dia,z);return pad(name,s,L,rev)
def web(name,x):
    s=sk("Sk_"+name,x)
    T,Rt,nx,nz,Rc,cz=map(g,("throw","web_top_r","neck_x","neck_z","cw_radius","cw_z"))
    bx=math.sqrt(Rc**2-cz**2)
    # tangent point from neck (nx,-nz) to circle centre (0,T)
    d=math.hypot(nx,T+nz);al=math.atan2(-nz-T,nx);be=math.acos(Rt/d);t=al+be
    tp=V(Rt*math.cos(t),T+Rt*math.sin(t),0);m=lambda p:V(-p.x,p.y,0)
    A=V(nx,-nz,0);B=V(bx,-cz,0)
    arc=lambda c,r,a,b:Part.ArcOfCircle(Part.Circle(c,V(0,0,1),r),a,b)
    a0=math.atan2(-cz,bx)
    ids=s.addGeometry([arc(V(0,T,0),Rt,t,math.pi-t),Part.LineSegment(m(tp),m(A)),Part.LineSegment(m(A),m(B)),
        arc(V(0,0,0),Rc,math.pi-a0,2*math.pi+a0),Part.LineSegment(B,A),Part.LineSegment(A,tp)],False)
    C=Sketcher.Constraint
    s.addConstraint([C("Tangent",0,2,1,1),C("Coincident",1,2,2,1),C("Coincident",2,2,3,1),C("Coincident",3,2,4,1),C("Coincident",4,2,5,1),C("Tangent",5,2,0,1),
       C("Coincident",3,3,-1,1),C("PointOnObject",0,3,-2),C("Symmetric",1,2,4,2,-2),C("Horizontal",2,2,4,1)])
    con(s,"throw","throw","DistanceY",-1,1,0,3,T);con(s,"top_r","web_top_r","Radius",0,Rt);con(s,"cw_r","cw_radius","Radius",3,Rc)
    con(s,"neck_x","neck_x","DistanceX",-1,1,4,2,nx);con(s,"neck_z","neck_z","DistanceY",4,2,-1,1,nz);con(s,"cw_z","cw_z","DistanceY",4,1,-1,1,cz)
    return pad(name,s,"web_thk - 2 * shoulder")
# ---- one throw
m1=cyl("Main_1","main_dia","0 mm","main_width")
s1=cyl("Shoulder_A1","main_dia + 2 * shoulder_w","main_width","shoulder")
w1=web("Web_A","main_width + shoulder")
s2=cyl("Shoulder_A2","pin_dia + 2 * shoulder_w","main_width + web_thk - shoulder","shoulder","throw")
p1=cyl("Crankpin","pin_dia","main_width + web_thk","pin_width","throw")
s3=cyl("Shoulder_B1","pin_dia + 2 * shoulder_w","main_width + web_thk + pin_width","shoulder","throw")
w2=web("Web_B","main_width + web_thk + pin_width + shoulder")
s4=cyl("Shoulder_B2","main_dia + 2 * shoulder_w","pitch - shoulder","shoulder")
m2=cyl("Main_2","main_dia","pitch","main_width")
# ---- pattern: 180 deg turn about main 2, then mirror about main 3
ax=sk("Sk_Main2_Turn_Axis","pitch + main_width / 2")
k=ax.addGeometry(Part.Point(V(0,0,0)),True);ax.addConstraint(Sketcher.Constraint("Coincident",k,1,-1,1));ax.Visibility=False
mp=body.newObject("PartDesign::Plane","Mid_Main3");mp.AttachmentSupport=[(o["YZ_Plane"],"")];mp.MapMode="FlatFace"
mp.setExpression(".AttachmentOffset.Base.z",S("2 * pitch + main_width / 2"))
doc.recompute()
print(ax.Placement.Base,"plane",mp.Placement.Base,mp.Placement.Rotation.multVec(V(0,0,1)))
def multi(name,orig):
    mt=body.newObject("PartDesign::MultiTransform",name);mt.Originals=orig
    pp=body.newObject("PartDesign::PolarPattern",name+"_Turn180");pp.Axis=(ax,["H_Axis"]);pp.Angle=360;pp.Occurrences=2
    mi=body.newObject("PartDesign::Mirrored",name+"_Mirror");mi.MirrorPlane=(mp,[""])
    mt.Transformations=[pp,mi];body.Tip=mt;doc.recompute();chk(mt);return mt
mt=multi("Throws_2_to_4",[m1,s1,w1,s2,p1,s3,w2,s4,m2])
# ---- nose and flange
cyl("Gear_Seat","gear_dia","0 mm","gear_len",rev=True)
cyl("Pulley_Seat","nose_dia","-gear_len","nose_len",rev=True)
fl=cyl("Flywheel_Flange","flange_dia","4 * pitch + main_width","flange_thk")
# ---- fillets
def edges(f,test): return [f"Edge{i}" for i,e in enumerate(f.Shape.Edges,1) if test(e)]
def isc(e,r): return isinstance(e.Curve,Part.Circle) and abs(e.Curve.Radius-r)<1e-4 and abs(abs(e.Curve.Axis.x)-1)<1e-6
def dress(kind,name,f,ed,val,prop):
    d=body.newObject("PartDesign::"+kind,name);d.Base=(f,ed);setattr(d,prop,1.0)
    if isinstance(val,str): d.setExpression(prop,S(val))
    else: setattr(d,prop,val)
    f.Visibility=False;body.Tip=d;doc.recompute();print(len(ed),"edges",end=" ");chk(d);return d
def vert(e,y,z):
    return isinstance(e.Curve,Part.Line) and abs(e.tangentAt(e.FirstParameter).x)>.999 and abs(abs(e.Vertexes[0].Y)-y)<1e-3 and abs(abs(e.Vertexes[0].Z)-z)<1e-3
bx=math.sqrt(g("cw_radius")**2-g("cw_z")**2)
f=dress("Fillet","Web_Neck_Fillets",fl,edges(fl,lambda e:vert(e,g("neck_x"),g("neck_z"))),10,"Radius")
f=dress("Fillet","Counterweight_Corners",f,edges(f,lambda e:vert(e,bx,g("cw_z"))),6,"Radius")
xe=4*g("pitch")+g("main_width")
f=dress("Fillet","Journal_Fillets",f,edges(f,lambda e:(isc(e,g("main_dia")/2) and e.Curve.Center.x>1) or isc(e,g("pin_dia")/2)),"fillet_r","Radius")
f=dress("Fillet","Nose_Fillets",f,edges(f,lambda e:(isc(e,g("gear_dia")/2) and abs(e.Curve.Center.x)<1e-3) or (isc(e,g("nose_dia")/2) and abs(e.Curve.Center.x+g("gear_len"))<1e-3)),1.0,"Radius")
xn=-g("gear_len")-g("nose_len")
f=dress("Chamfer","End_Chamfers",f,edges(f,lambda e:(isc(e,g("nose_dia")/2) and abs(e.Curve.Center.x-xn)<1e-3) or (isc(e,g("main_dia")/2) and abs(e.Curve.Center.x)<1e-3) or (isc(e,g("gear_dia")/2) and abs(e.Curve.Center.x+g("gear_len"))<1e-3) or isc(e,g("flange_dia")/2)),1.0,"Size")
def pocket(name,s,L,rev=False):
    k=body.newObject("PartDesign::Pocket",name);k.Profile=s;k.Length=5;k.setExpression("Length",S(L));k.Reversed=rev;s.Visibility=False
    body.Tip=k;doc.recompute();chk(k);return k
# ---- oil drilling: pin 1 surface (top) -> main 2 surface (bottom)
s=body.newObject("Sketcher::SketchObject","Sk_Oil_Drilling");s.AttachmentSupport=[(o["XY_Plane"],"")];s.MapMode="FlatFace"
H="(throw + pin_dia / 2 + main_dia / 2)"
s.setExpression(".AttachmentOffset.Base.x",S(f"(pitch + main_width) / 2 - 3 mm * (pitch / 2) / {H}"))
s.setExpression(".AttachmentOffset.Base.z",S("throw + pin_dia / 2 + 3 mm"))
s.setExpression(".AttachmentOffset.Rotation.Axis.x","0");s.setExpression(".AttachmentOffset.Rotation.Axis.y","1");s.setExpression(".AttachmentOffset.Rotation.Axis.z","0")
s.setExpression(".AttachmentOffset.Rotation.Angle",S(f"-atan(pitch / 2 / {H})"))
circ(s,"oil_dia")
oil=pocket("Oil_Drilling",s,f"sqrt((pitch / 2)^2 + {H}^2) + 6 mm")
oilm=multi("Oil_Drillings_2_to_4",[oil])
# ---- keyway (round-ended) on top of pulley seat
s=body.newObject("Sketcher::SketchObject","Sk_Keyway");s.AttachmentSupport=[(o["XY_Plane"],"")];s.MapMode="FlatFace"
s.setExpression(".AttachmentOffset.Base.z",S("nose_dia / 2"));s.setExpression(".AttachmentOffset.Base.x",S("-gear_len - nose_len / 2"))
h=(g("key_len")-g("key_w"))/2;r=g("key_w")/2;hp=math.pi/2
s.addGeometry([Part.ArcOfCircle(Part.Circle(V(h,0,0),V(0,0,1),r),-hp,hp),Part.LineSegment(V(h,r,0),V(-h,r,0)),
 Part.ArcOfCircle(Part.Circle(V(-h,0,0),V(0,0,1),r),hp,3*hp),Part.LineSegment(V(-h,-r,0),V(h,-r,0))],False)
C=Sketcher.Constraint
s.addConstraint([C("Tangent",0,2,1,1),C("Tangent",1,2,2,1),C("Tangent",2,2,3,1),C("Tangent",3,2,0,1),C("Equal",0,2),C("Symmetric",0,3,2,3,-1,1),C("PointOnObject",0,3,-1)])
con(s,"half_w","key_w / 2","Radius",0,r);con(s,"centres","key_len - key_w","DistanceX",2,3,0,3,2*h)
pocket("Keyway",s,"key_t")
# ---- threaded holes, pilot bore
def hole(name,s,size,depth,drill,rev,thr):
    k=body.newObject("PartDesign::Hole",name);k.Profile=s;k.Threaded=True;k.ThreadType="ISOMetricProfile";k.ThreadSize=size
    k.DepthType="Dimension";k.Depth=drill;k.DrillPoint="Angled";k.DrillPointAngle=118
    try:k.ThreadDepthType="Dimension";k.ThreadDepth=thr
    except Exception as e:print("thr",e)
    k.Reversed=rev;s.Visibility=False;body.Tip=k;doc.recompute()
    print("tap drill",k.Diameter,k.ThreadSize,end=" ");chk(k);return k
s=sk("Sk_Pulley_Bolt","-gear_len - nose_len");circ(s,"oil_dia * 2");hole("Pulley_Bolt_M12",s,"M12x1.75",45,45,True,36)
s=sk("Sk_Pilot","4 * pitch + main_width + flange_thk");circ(s,"pilot_dia");pocket("Pilot_Bore",s,"pilot_depth")
s=sk("Sk_Flywheel_Bolt","4 * pitch + main_width + flange_thk")
c=s.addGeometry(Part.Circle(V(0,36,0),V(0,0,1),4),False);s.addConstraint(C("PointOnObject",c,3,-2));con(s,"pcr","bolt_pcd / 2","DistanceY",-1,1,c,3,36.0);s.addConstraint(C("Diameter",c,8.5))
h=hole("Flywheel_Bolt_M10",s,"M10x1.5",16,16,False,16);h.DepthType="Dimension";h.DrillPoint="Flat";h.setExpression("Depth",S("flange_thk"));doc.recompute()
pp=body.newObject("PartDesign::PolarPattern","Flywheel_Bolt_Circle");pp.Originals=[h];pp.Axis=(o["X_Axis"],[""]);pp.Angle=360;pp.Occurrences=8;pp.setExpression("Occurrences",S("bolt_n"));body.Tip=pp
doc.recompute();chk(pp)
for q in doc.Objects:
    if q.TypeId=="Sketcher::SketchObject": print(q.Name,"DoF",q.solve(),q.FullyConstrained)
    if not q.isValid(): print("BAD",q.Name,q.getStatusString())
doc.saveAs(os.path.expanduser("~/Crankshaft_rebuilt.FCStd"))
b=body.Shape.BoundBox;print(b,"CoG",body.Shape.Solids[0].CenterOfMass,"mass",body.Shape.Volume*7.85e-6)
