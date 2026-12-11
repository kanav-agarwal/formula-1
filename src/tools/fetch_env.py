"""Fetch each circuit's surroundings from OpenStreetMap (Overpass) and elevation (OpenTopoData),
and write compact environment data in the same local frame as tracks.js (metres, x east, y north from the outline centroid).
Usage: python3 fetch_env.py [id,id,...]    Downloads are cached in src/cache/ (elevation for every circuit is already there)."""
import json,math,os,sys,time,urllib.request,urllib.parse
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # folder that holds vegas-f1.html, tracks.js, vend/, fnt/, dist/
from shapely.geometry import Polygon,LineString,MultiPolygon,box,Point
from shapely.ops import unary_union,linemerge,split
from shapely.validation import make_valid
RAW=R+'/cache';OUT=R+'/cache/env';os.makedirs(RAW,exist_ok=True);os.makedirs(OUT,exist_ok=True)
T={t['id']:t for t in json.loads(open(R+'/tracks.js').read().split('=',1)[1].rstrip().rstrip(';'))}
PAD=900  # metres of surroundings beyond the circuit
def get(url,data=None,tries=4):
    for k in range(tries):
        try:
            req=urllib.request.Request(url,data=data,headers={'User-Agent':'GrandPrix26-game/1.0 (fan project)'})
            return urllib.request.urlopen(req,timeout=300).read()
        except Exception as e:
            print('   retry',k,e);time.sleep(10*(k+1))
    raise SystemExit('download failed: '+url)
def frame(t):
    lo0,la0=t['o'];kx=111320*math.cos(math.radians(la0));ky=110540
    return (lambda lon,lat:((lon-lo0)*kx,(lat-la0)*ky)),(lambda x,y:(lo0+x/kx,la0+y/ky))
def overpass(t):
    f=f"{RAW}/{t['id']}.osm.json"
    if os.path.exists(f):return json.load(open(f))
    toL,toG=frame(t);xs=[p[0] for p in t['pts']];ys=[p[1] for p in t['pts']]
    lo1,la1=toG(min(xs)-PAD,min(ys)-PAD);lo2,la2=toG(max(xs)+PAD,max(ys)+PAD);bb=f'{la1},{lo1},{la2},{lo2}'
    q=f'''[out:json][timeout:240];(
way["building"]({bb});relation["building"]["type"="multipolygon"]({bb});
way["building:part"]({bb});
way["natural"~"^(water|wood|scrub|sand|beach|bare_rock|heath|grassland)$"]({bb});relation["natural"~"^(water|wood|scrub|sand|beach)$"]({bb});
way["natural"="coastline"]({bb});
way["water"]({bb});way["waterway"="riverbank"]({bb});
way["landuse"~"^(forest|grass|meadow|farmland|residential|commercial|industrial|retail|recreation_ground|orchard|vineyard|construction|railway|basin|reservoir|cemetery|village_green|allotments)$"]({bb});
relation["landuse"~"^(forest|grass|meadow|farmland|residential|commercial|industrial|retail)$"]({bb});
way["leisure"~"^(park|golf_course|pitch|stadium|marina|garden|sports_centre)$"]({bb});relation["leisure"~"^(park|golf_course|marina)$"]({bb});
way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|service|pedestrian)$"]({bb});
way["railway"~"^(rail|light_rail|monorail)$"]({bb});
way["man_made"~"^(pier|breakwater|bridge|tower)$"]({bb});
node["natural"="tree"]({bb});
);out geom qt;'''
    print('  overpass',t['id'],bb);d=json.loads(get(os.environ.get('OVP','https://overpass-api.de/api/interpreter'),urllib.parse.urlencode({'data':q}).encode()))
    json.dump(d,open(f,'w'));time.sleep(3);return d
def elevation(t,pts):
    f=f"{RAW}/{t['id']}.elev.json"
    if os.path.exists(f):return json.load(open(f))
    out=[]
    for k in range(0,len(pts),100):
        loc='|'.join(f'{la:.6f},{lo:.6f}' for lo,la in pts[k:k+100])
        r=json.loads(get('https://api.opentopodata.org/v1/srtm30m?locations='+urllib.parse.quote(loc,safe='|,.-')))
        out+= [x['elevation'] if x['elevation'] is not None else 0 for x in r['results']];time.sleep(1.1)
    json.dump(out,open(f,'w'));return out
def despike(z,G):
    # replace SRTM voids and spikes: a point higher than ALL its neighbours, or lower than all of them, by more than 20 m.
    # (Comparing with the neighbours' median instead would also flatten real steep ground such as Monaco's hillside.)
    z=list(z);o=list(z)
    for j in range(G):
        for i in range(G):
            nb=[z[b*G+a] for b in range(max(0,j-1),min(G,j+2)) for a in range(max(0,i-1),min(G,i+2)) if (a,b)!=(i,j)]
            v=z[j*G+i]
            if v>max(nb)+20 or v<min(nb)-20:o[j*G+i]=sorted(nb)[len(nb)//2]
    return o
def num(v):
    try:return float(str(v).split(';')[0].replace('m','').strip())
    except:return None
BTYPE={'house':1,'detached':1,'semidetached_house':1,'terrace':1,'bungalow':1,'residential':2,'apartments':2,'dormitory':2,'commercial':3,'office':3,'retail':3,'hotel':3,'supermarket':3,'industrial':4,'warehouse':4,'hangar':4,'garage':5,'garages':5,'shed':5,'carport':5,'grandstand':6,'stadium':6,'church':7,'cathedral':7,'mosque':7,'temple':7,'roof':8,'canopy':8,'service':5,'train_station':3,'school':3,'university':3,'hospital':3,'civic':3,'public':3,'government':3,'sports_hall':4,'construction':4,'ruins':5}
DEFH={0:9,1:7,2:16,3:14,4:10,5:3.5,6:15,7:18,8:6}
def poly_of(el,toL):
    if el['type']=='way' and 'geometry' in el:
        c=[toL(g['lon'],g['lat']) for g in el['geometry']]
        if len(c)>=4 and c[0]==c[-1]:return make_valid(Polygon(c))
        return None
    if el['type']=='relation':
        outer=[];inner=[]
        for m in el.get('members',[]):
            if 'geometry' not in m:continue
            c=[toL(g['lon'],g['lat']) for g in m['geometry']];(inner if m.get('role')=='inner' else outer).append(LineString(c))
        try:
            from shapely.ops import polygonize
            O=unary_union(list(polygonize(linemerge(outer)))) if outer else None
            if O is None or O.is_empty:return None
            if inner:
                I=unary_union(list(polygonize(linemerge(inner))));O=O.difference(I)
            return make_valid(O)
        except Exception:return None
    return None
def polys(g):
    if g is None or g.is_empty:return []
    if g.geom_type=='Polygon':return [g]
    if hasattr(g,'geoms'):
        r=[]
        for x in g.geoms:r+=polys(x)
        return r
    return []
def ring(p,tol):
    p=p.simplify(tol,preserve_topology=True)
    if p.is_empty or p.geom_type!='Polygon':return None
    c=list(p.exterior.coords)[:-1]
    if len(c)<3:return None
    return [v for xy in c for v in (round(xy[0]),round(xy[1]))]
def process(id):
    t=T[id];toL,toG=frame(t);d=overpass(t);E=d['elements']
    xs=[p[0] for p in t['pts']];ys=[p[1] for p in t['pts']];BB=box(min(xs)-PAD,min(ys)-PAD,max(xs)+PAD,max(ys)+PAD)
    track=LineString([tuple(p) for p in t['pts']]+[tuple(t['pts'][0])])
    env={'id':id,'b':[],'w':[],'f':[],'g':[],'s':[],'u':[],'r':[],'rl':[],'t':[],'lm':[]}
    LAND={'forest':'f','wood':'f','scrub':'f','orchard':'f','vineyard':'g','grass':'g','meadow':'g','grassland':'g','heath':'g','recreation_ground':'g','village_green':'g','park':'g','garden':'g','golf_course':'g','pitch':'g','cemetery':'g','farmland':'g','allotments':'g',
          'sand':'s','beach':'s','bare_rock':'s','construction':'s','residential':'u','commercial':'u','industrial':'u','retail':'u','railway':'u','stadium':'u','sports_centre':'u'}
    coast=[];nb=0
    for el in E:
        tg=el.get('tags',{})
        if tg.get('natural')=='coastline' and 'geometry' in el:coast.append(LineString([toL(g['lon'],g['lat']) for g in el['geometry']]));continue
        if el['type']=='node':
            if tg.get('natural')=='tree':
                x,y=toL(el['lon'],el['lat'])
                if BB.contains(Point(x,y)):env['t']+= [round(x),round(y)]
            continue
        if 'building' in tg or 'building:part' in tg:
            if 'building:part' in tg and 'building' not in tg and tg.get('building:part') in ('no',):continue
            P=poly_of(el,toL)
            for p in polys(P):
                if p.area<12 or not BB.intersects(p):continue
                bt=tg.get('building') if tg.get('building') not in (None,'yes') else tg.get('building:part','yes')
                k=BTYPE.get(bt,0)
                if tg.get('leisure')=='stadium' or tg.get('building')=='grandstand':k=6
                h=num(tg.get('height'));lv=num(tg.get('building:levels'));mh=num(tg.get('min_height'));ml=num(tg.get('building:min_level'))
                if h is None:h=lv*3.2+1.5 if lv else DEFH[k]
                if mh is None:mh=ml*3.2 if ml else 0
                if k==8 and mh==0:mh=max(0,h-1.5)
                r=ring(p,.6)
                if r:env['b'].append([k,round(h,1),round(mh,1),r]);nb+=1
            continue
        key=None
        if tg.get('natural')=='water' or 'water' in tg or tg.get('waterway')=='riverbank' or tg.get('landuse') in ('basin','reservoir') or tg.get('leisure')=='marina':key='w'
        else:
            for kk in ('natural','landuse','leisure'):
                if tg.get(kk) in LAND:key=LAND[tg[kk]];break
        if key:
            for p in polys(poly_of(el,toL)):
                p=p.intersection(BB)
                for q in polys(p):
                    if q.area<150:continue
                    r=ring(q,2.5)
                    if r:env[key].append(r)
            continue
        if 'highway' in tg and 'geometry' in el:
            hw=tg['highway'];wd={'motorway':16,'trunk':13,'primary':11,'secondary':9,'tertiary':8,'residential':6,'unclassified':6,'service':4,'pedestrian':5}.get(hw,6)
            L=LineString([toL(g['lon'],g['lat']) for g in el['geometry']]).intersection(BB)
            for l in ([L] if L.geom_type=='LineString' else list(getattr(L,'geoms',[]))):
                if l.geom_type!='LineString' or l.length<10:continue
                # skip roads that are the circuit itself
                if l.hausdorff_distance(track)<25 or l.buffer(14).intersection(track).length>l.length*.6:continue
                c=list(l.simplify(1.5).coords);env['r'].append([wd]+[v for xy in c for v in (round(xy[0]),round(xy[1]))])
            continue
        if 'railway' in tg and 'geometry' in el:
            c=[toL(g['lon'],g['lat']) for g in el['geometry']];env['rl'].append([v for xy in LineString(c).simplify(2).coords for v in (round(xy[0]),round(xy[1]))])
    # sea: split the area by the coastline; land is on the left of the coastline's direction, water on the right
    if coast:
        lines=unary_union([c.intersection(BB.buffer(5)) for c in coast])
        if lines.geom_type=='MultiLineString':lines=linemerge(lines)
        try:
            parts=split(BB,lines)
            for p in polys(unary_union(list(parts.geoms))) if False else list(parts.geoms):
                c=p.representative_point();best=None;bd=1e18
                for l in (lines.geoms if hasattr(lines,'geoms') else [lines]):
                    dd=l.distance(c)
                    if dd<bd:bd=dd;best=l
                pr=best.project(c);a=best.interpolate(max(0,pr-1));b=best.interpolate(min(best.length,pr+1))
                cross=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
                if cross<0:
                    r=ring(p,3)
                    if r:env['w'].append(r)
        except Exception as e:print('   coastline split failed',e)
    # elevation: a 36x36 grid over the area plus the circuit itself every ~40 m
    x0,y0,x1,y1=BB.bounds;G=36;gp=[toG(x0+(x1-x0)*i/(G-1),y0+(y1-y0)*j/(G-1)) for j in range(G) for i in range(G)]
    n=max(60,int(track.length/40));tp=[track.interpolate(track.length*k/n) for k in range(n)];tpg=[toG(p.x,p.y) for p in tp]
    el=elevation(t,gp+tpg);gridE=despike(el[:G*G],G);trkE=el[G*G:];base=sorted(trkE)[len(trkE)//2]
    # water is flat: grid points inside water take the lowest shoreline height
    W=unary_union([Polygon([(r[k],r[k+1]) for k in range(0,len(r),2)]).buffer(0) for r in env['w']]) if env['w'] else None
    if W is not None and not W.is_empty:
        lv=min([gridE[j*G+i] for j in range(G) for i in range(G) if not W.contains(Point(x0+(x1-x0)*i/(G-1),y0+(y1-y0)*j/(G-1)))] or [0])
        for j in range(G):
            for i in range(G):
                if W.contains(Point(x0+(x1-x0)*i/(G-1),y0+(y1-y0)*j/(G-1))):gridE[j*G+i]=min(gridE[j*G+i],max(lv,min(trkE)-3))
    env['e']={'x0':round(x0),'y0':round(y0),'x1':round(x1),'y1':round(y1),'n':G,'z':[round(v-base,1) for v in gridE],'tz':[round(v-base,1) for v in trkE],'alt':round(base)}
    json.dump(env,open(f'{OUT}/{id}.json','w'),separators=(',',':'))
    sz=os.path.getsize(f'{OUT}/{id}.json')
    print(f"{id:8} buildings {nb:5} water {len(env['w']):3} forest {len(env['f']):4} green {len(env['g']):4} sand {len(env['s']):3} urban {len(env['u']):4} roads {len(env['r']):4} trees {len(env['t'])//2:5}  elev {min(env['e']['tz']):+.0f}..{max(env['e']['tz']):+.0f} m  {sz//1024} KB")
def elev_only(id):
    t=T[id];toL,toG=frame(t);xs=[p[0] for p in t['pts']];ys=[p[1] for p in t['pts']];BB=box(min(xs)-PAD,min(ys)-PAD,max(xs)+PAD,max(ys)+PAD)
    track=LineString([tuple(p) for p in t['pts']]+[tuple(t['pts'][0])])
    x0,y0,x1,y1=BB.bounds;G=36;gp=[toG(x0+(x1-x0)*i/(G-1),y0+(y1-y0)*j/(G-1)) for j in range(G) for i in range(G)]
    n=max(60,int(track.length/40));tp=[track.interpolate(track.length*k/n) for k in range(n)]
    el=elevation(t,gp+[toG(p.x,p.y) for p in tp]);print(id,'elevation',len(el),'pts',round(min(el)),'..',round(max(el)),'m')
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')]
    ids=a[0].split(',') if a else [k for k in T if k!='us-2023']
    bad=[]
    for i in ids:
        try:(elev_only if '--elev' in sys.argv else process)(i)
        except BaseException as e:print('FAILED',i,repr(e)[:300]);bad.append(i)
    if bad:print('failed:',','.join(bad))
