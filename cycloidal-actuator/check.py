import os,sys,itertools,math; os.environ["NOSAVE"]="1"
HERE=os.path.dirname(os.path.abspath(__file__)); BUILD=os.path.join(HERE,"build_actuator.py")
exec(compile(open(BUILD,encoding="utf-8").read(),BUILD,"exec"))
os.environ.pop("NOSAVE",None)     # so build_actuator.py can save again in the same FreeCAD session
bad=[]
for n,p in parts.items():
    s=p["shape"]
    if not s.isValid() or s.Volume<=0: bad.append(n)
print("invalid:",bad)
THREAD={("M3x45 SHCS, ISO 4762 (8 off)","Motor housing"),("M3x12 countersunk, ISO 10642 (6 off)","Output flange"),("M2.5x6 countersunk (4 off)","Motor housing")}
names=list(parts); worst={}
for phi in [0,5,11,17,33,61,90,137,180,233,301,347]:
    W={n:world(n,phi) for n in names}
    bb={n:W[n].BoundBox for n in names}
    for a,b in itertools.combinations(names,2):
        if (a,b) in THREAD or (b,a) in THREAD: continue
        if not bb[a].intersect(bb[b]): continue
        v=W[a].common(W[b]).Volume
        if v>1e-3: worst[(a,b)]=max(worst.get((a,b),0),v)
for k,v in sorted(worst.items(),key=lambda x:-x[1]): print(f"{v:9.3f} mm3  {k[0]}  <->  {k[1]}")
# ---- assembly check: slide each part straight out of the front (+Z) past the parts already fitted
def slides_out(name,fixed,dist=45,step=1.0):
    s=world(name,0); top=0.0; z=0.0
    while z<=dist:
        m=s.copy(); m.translate(V(0,0,z))
        for f in fixed: top=max(top,m.common(world(f,0)).Volume)
        z+=step
    return top
H=[n for n in parts if n.startswith("Reducer housing")][0]; PINS=[n for n in parts if n.startswith("Ring pins")][0]
for n,fixed in (("Cycloid disc A",[H,PINS]),("Cycloid disc B",[H,PINS]),(PINS,[H])):
    v=slides_out(n,fixed); print("assembly:",n,"OK" if v<1e-3 else f"BLOCKED (overlap up to {v:.0f} mm3)")
# ---- rubbing check: parts that turn at different speeds must not touch
inner=min(parts["61802 front (15x24x5)"]["shape"].Solids,key=lambda s:s.BoundBox.XLength)
d=inner.distToShape(parts["Output flange"]["shape"])[0]; print(f"rubbing: front 61802 inner ring / output flange gap {d:.3f} mm","OK" if d>0.1 else "TOUCHING")
print("done")
