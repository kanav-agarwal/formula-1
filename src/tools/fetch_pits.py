# Real pit lanes from OpenStreetMap (highway=raceway lines round each circuit): python tools/fetch_pits.py
# writes cache/<id>.race.json: every raceway line as [x,y] metres in the frame of tracks.js
import json,math,os,sys,time,urllib.request,urllib.parse
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T=open(S+'/tracks.js',encoding='utf-8').read();T=json.loads(T[T.index('window.F1TRACKS=')+16:].strip().rstrip(';'))
EP=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']
def q(bb):
    Q=f'[out:json][timeout:90];(way["highway"="raceway"]({bb});way["service"="pit_lane"]({bb});way["raceway"]({bb});way["name"~"pit ?lane|boxes|pit road|boxengasse|stands",i]["highway"]({bb}););out tags geom;'
    for k in range(6):
        try:
            r=urllib.request.Request(EP[k%2],data=urllib.parse.urlencode({'data':Q}).encode(),headers={'User-Agent':'track-env-fetch/1.0'})
            return json.load(urllib.request.urlopen(r,timeout=120))['elements']
        except Exception as e:print('  retry',e);time.sleep(8+8*k)
for t in T:
    f=f"{S}/cache/{t['id']}.race.json"
    if os.path.exists(f) and len(sys.argv)<2:continue
    lo,la=t['o'];kx=111320*math.cos(math.radians(la));ky=110540
    xs=[p[0] for p in t['pts']];ys=[p[1] for p in t['pts']]
    bb=f"{la+(min(ys)-200)/ky:.5f},{lo+(min(xs)-200)/kx:.5f},{la+(max(ys)+200)/ky:.5f},{lo+(max(xs)+200)/kx:.5f}"
    E=q(bb)
    if E is None:print(t['id'],'FAILED');continue
    out=[{'id':e['id'],'tags':e.get('tags',{}),'pts':[[round((g['lon']-lo)*kx,1),round((g['lat']-la)*ky,1)] for g in e.get('geometry',[])]} for e in E]
    json.dump(out,open(f,'w',encoding='utf-8'),ensure_ascii=False)
    print(t['id'],len(out),[ (e['tags'].get('name') or e['tags'].get('raceway') or e['tags'].get('service') or e['tags'].get('highway'),len(e['pts'])) for e in out if 'pit' in json.dumps(e['tags']).lower() or 'box' in json.dumps(e['tags']).lower()][:5],flush=True);time.sleep(3)
