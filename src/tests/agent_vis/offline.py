# offline geometry checks of cache/env/*.json vs track outline (approx: linear resample, SC~1)
import json,glob,math,os
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T={t['id']:t for t in json.loads(open(R+'/tracks.js').read().split('=',1)[1].rstrip().rstrip(';'))}
for f in sorted(glob.glob(R+'/cache/env/*.json')):
    d=json.load(open(f));t=T[d['id']];pts=t['pts'];L=LineString(pts+[pts[0]]);sc=t['len']/L.length
    WALL=9.4 if t['type']=='street' else 12 if t['type']=='park' else 15
    n=int(L.length/2);P=[L.interpolate(L.length*k/n) for k in range(n)]
    # PS: game uses z=-y; a = sum x_i*-z_j - x_j*-z_i  = sum x_i*y_j - x_j*y_i ; a>0 -> PS=-1
    a=sum(P[i].x*P[(i+4)%n].y-P[(i+4)%n].x*P[i].y for i in range(0,n,4));PS=-1 if a>0 else 1
    if d['id']=='jp-1962':PS=1
    def off(i,s,o):
        j=(i+1)%n;b=(i-1)%n;hx=P[j].x-P[b].x;hy=P[j].y-P[b].y;l=math.hypot(hx,hy);hx/=l;hy/=l
        # game right vector (rx,rz)=(-sin h, cos h) in x,z; z=-y => right in (x,y) = (hy, -hx)?? compute: h=atan2(dz,dx), dz=-dy
        rx=-(-hy);ry=-(hx)  # rz=cos h=hx -> y=-z => ry=-hx ; rx=-sin h=-dz=hy
        rx=hy
        return (P[i].x+rx*s*o,P[i].y+ry*s*o)
    def zone(i0,i1,s,o0,o1):
        A=[off(i%n,s,o0) for i in range(i0,i1,3)];B=[off(i%n,s,o1) for i in range(i0,i1,3)]
        return Polygon(A+B[::-1]).buffer(0)
    stands=unary_union([zone(-150,-110,-PS,WALL+5,WALL+27),zone(-95,-55,-PS,WALL+5,WALL+27),zone(-40,0,-PS,WALL+5,WALL+27)])
    pitb=zone(-90,35,PS,WALL+8,WALL+32)
    trk=L.buffer(WALL)
    W=[Polygon([(r[k],r[k+1]) for k in range(0,len(r),2)]).buffer(0) for r in d['w'] if len(r)>=6];Wu=unary_union(W) if W else Polygon()
    trkInWater=Wu.intersection(L.buffer(7.2)).area if W else 0
    bst=0
    for b in d['b']:
        r=b[3];p=Polygon([(r[k],r[k+1]) for k in range(0,len(r),2)]).buffer(0)
        if p.intersects(stands) and not p.intersects(L.buffer(WALL+2.5)):bst+=1
    tr=[Point(d['t'][k],d['t'][k+1]) for k in range(0,len(d['t']),2)]
    tp=sum(1 for q in tr if pitb.contains(q) or stands.contains(q));tw=sum(1 for q in tr if Wu.contains(q))
    F=unary_union([Polygon([(r[k],r[k+1]) for k in range(0,len(r),2)]).buffer(0) for r in d['f'] if len(r)>=6]) if d['f'] else Polygon()
    fw=F.intersection(Wu).area if W and d['f'] else 0
    print(f"{d['id']:8} PS{PS:+d} water_on_track_m2={trkInWater:7.0f} water_total_km2={Wu.area/1e6:5.2f} bldgs_in_generic_stands={bst:3d} mapped_trees_in_pit/stands={tp:3d} mapped_trees_in_water={tw:3d} forest∩water_m2={fw:7.0f}")
