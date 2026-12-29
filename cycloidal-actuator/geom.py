import os, numpy as np
N=16; R=40.0; rp=3.0; e=1.4; d=0.03   # pins, pin circle R, pin radius, eccentricity, profile clearance
def profile(n=4000,rpp=rp+d):
    t=np.linspace(0,2*np.pi,n,endpoint=False)
    psi=np.arctan2(np.sin((1-N)*t), R/(e*N)-np.cos((1-N)*t))
    x=R*np.cos(t)-rpp*np.cos(t+psi)-e*np.cos(N*t)
    y=-R*np.sin(t)+rpp*np.sin(t+psi)+e*np.sin(N*t)
    return np.c_[x,y]
P=profile()
r=np.hypot(*P.T); print("profile r min/max",r.min().round(3),r.max().round(3))
# curvature check (undercut / cusps)
dx=np.gradient(P[:,0]); dy=np.gradient(P[:,1]); ddx=np.gradient(dx); ddy=np.gradient(dy)
k=(dx*ddy-dy*ddx)/(dx*dx+dy*dy)**1.5; print("min radius of curvature (concave side) mm",(1/np.abs(k[k<0])).min().round(2) if (k<0).any() else None, "convex",(1/k[k>0]).min().round(2))
pins=np.array([[R*np.cos(2*np.pi*i/N),R*np.sin(2*np.pi*i/N)] for i in range(N)])
from matplotlib.path import Path
worst=9; minc=[]
for phi in np.linspace(0,2*np.pi/ (N-1)*1,40):   # one lobe period covers all cases
    for crank in [phi]:
        a=-crank/(N-1)
        Rm=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        Q=P@Rm.T+np.array([e*np.cos(crank),e*np.sin(crank)])
        dist=np.array([np.min(np.hypot(*(Q-p).T)) for p in pins])
        inside=Path(Q).contains_points(pins)
        gap=np.where(inside,-dist,dist)-rp
        minc.append(gap.min()); worst=min(worst,gap.min())
        if crank==0: print("gaps at 0:",np.round(gap,3))
print("min clearance over cycle mm",round(worst,4),"max",round(max(minc),4))
print("K1 =",e*N/R, " ratio",N-1)
np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),"profile.npy"),profile(720))
