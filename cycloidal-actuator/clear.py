import os,sys,json; os.environ["NOSAVE"]="1"
HERE=os.path.dirname(os.path.abspath(__file__)); BUILD=os.path.join(HERE,"build_actuator.py")
exec(compile(open(BUILD,encoding="utf-8").read(),BUILD,"exec"))
os.environ.pop("NOSAVE",None)     # so build_actuator.py can save again in the same FreeCAD session
pairs=[("Cycloid disc A","Ring pins D6 x 16 (16 off)"),("Cycloid disc B","Ring pins D6 x 16 (16 off)"),("Cycloid disc A","Output pins D6 x 30 (6 off)"),("Cycloid disc B","Output pins D6 x 30 (6 off)"),
 ("Cycloid disc A","Reducer housing / pin ring"),("Cycloid disc B","Output pin carrier"),("Cycloid disc A","Cycloid disc B"),("Output pin carrier","Reducer housing / pin ring"),("Rotor magnets (28 poles)","Stator 85 x 52.5 x 16 (24 slot)"),("Output flange","Front cover ring"),("Eccentric input shaft","Output pins D6 x 30 (6 off)")]
res={}
for phi in [0,8,23,45,90,170]:
    for a,b in pairs:
        d=world(a,phi).distToShape(world(b,phi))[0]; res[(a,b)]=min(res.get((a,b),9),d)
for k,v in res.items(): print(f"{v:7.3f} mm  {k[0]} / {k[1]}")
rho={"Al":2.70e-6,"st":7.85e-6,"cu":8.9e-6,"nd":7.5e-6,"fr":1.9e-6}
def dens(m):
    m=m.lower()
    return rho["Al"] if m.startswith("al") else rho["cu"] if "copper" in m else rho["nd"] if "ndfeb" in m else rho["fr"] if "fr-4" in m else rho["st"]
tot=0; rows=[]
for n,p in parts.items():
    v=p["shape"].Volume*(2 if p["moving"]=="cam" else 1); m=v*dens(p["mat"]); tot+=m; rows.append((n,round(m*1000,1)))
for r in sorted(rows,key=lambda x:-x[1]): print(r)
print("TOTAL kg",round(tot,3))
