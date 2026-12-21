# Measured car positions from OpenF1 (api.openf1.org, free, no key): python tools/fetch_gps.py  -> cache/gps/<id>.json
# per circuit, from its latest race: one pit stop per team (45 s before the pit lane to 45 s after) and several racing laps of three drivers. x, y, z are tenths of a metre in the timing system's own frame.
import json,os,time,urllib.request,urllib.error
from datetime import datetime,timedelta
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=S+'/cache/gps';os.makedirs(O,exist_ok=True)
K={'au-1953':11234,'cn-2004':9998,'jp-1962':11253,'bh-2002':10014,'sa-2021':10022,'us-2022':11280,'ca-1978':11291,'mc-1929':9979,'es-1991':11307,'at-1969':11315,'gb-1948':11326,'be-1925':11334,'hu-1986':9928,'nl-1948':11353,'it-1922':11361,'es-2026':11369,'az-2016':9904,'sg-2008':11388,'us-2012':11396,'mx-1962':11404,'br-1940':11412,'us-2023':11420,'qa-2004':11428,'ae-2009':11436}
# China, Hungary, Baku and Monaco use 2025 (positions missing in the pit lane, or too few real stops, in 2026), Bahrain and Jeddah too (no 2026 data)
last=[0]
def g(u):
    for k in range(8):
        time.sleep(max(0,2.1-(time.time()-last[0])));last[0]=time.time()
        try:return json.load(urllib.request.urlopen(urllib.request.Request('https://api.openf1.org/v1/'+u,headers={'User-Agent':'track-data-fetch/1.0'}),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code==404:return []
            time.sleep(8+8*k)
        except Exception:time.sleep(5)
    return []
iso=lambda d:d.strftime('%Y-%m-%dT%H:%M:%S.%f')
def loc(k,n,a,b):
    t0=None;out=[]
    for q in g(f'location?session_key={k}&driver_number={n}&date>{iso(a)}&date<{iso(b)}'):
        t=datetime.fromisoformat(q['date']);t0=t0 or t;out.append([round((t-t0).total_seconds(),2),q['x'],q['y'],q['z']])
    return out
for i,k in K.items():
    f=f'{O}/{i}.json'
    if os.path.exists(f):continue
    T={d['driver_number']:d['team_name'] for d in g(f'drivers?session_key={k}')};P=[p for p in g(f'pit?session_key={k}') if p.get('lane_duration') and p['lane_duration']<60];out={'key':k,'stops':[],'laps':[]};seen={}
    P.sort(key=lambda p:p['lane_duration']);md=P[len(P)//2]['lane_duration'] if P else 0;P=[p for p in P if p['lane_duration']>md*.93 and p['lap_number']>1]# no drive-throughs
    for p in P:
        n=p['driver_number'];t=T.get(n)
        if not t or seen.get(t):continue
        d=datetime.fromisoformat(p['date']);q=loc(k,n,d-timedelta(seconds=p['lane_duration']+45),d+timedelta(seconds=p['lane_duration']+45))
        if len(q)<60:continue
        seen[t]=1;out['stops'].append({'team':t,'n':n,'lap':p['lap_number'],'dur':p['lane_duration'],'date':p['date'],'q':q})
    for n in list(T)[:12]:
        if len(out['laps'])>=3:break
        L=[l for l in g(f'laps?session_key={k}&driver_number={n}') if l.get('lap_duration') and l.get('date_start') and not l.get('is_pit_out_lap') and l['lap_number']>3]
        if len(L)<12:continue
        m=sorted(l['lap_duration'] for l in L)[len(L)//3]
        for a,b,c in zip(L,L[1:],L[2:]):
            if max(a['lap_duration'],b['lap_duration'],c['lap_duration'])<m*1.04:
                s=datetime.fromisoformat(a['date_start']);q=loc(k,n,s,s+timedelta(seconds=a['lap_duration']+b['lap_duration']+c['lap_duration']+3))
                if len(q)>200:out['laps'].append({'n':n,'start':a['date_start'],'durs':[a['lap_duration'],b['lap_duration'],c['lap_duration']],'q':q})
                break
    json.dump(out,open(f,'w'));Z=[q[3] for l in out['laps'] for q in l['q']];print(i,len(out['stops']),'stops',len(out['laps']),'laps','z range m',(max(Z)-min(Z))/10 if Z else None,flush=True)
