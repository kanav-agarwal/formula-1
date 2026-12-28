# Rain history of every circuit from OpenF1 (all sessions since 2023, one weather reading a minute) -> src/cache/wx/*.json (raw) and a table for WXH in vegas-f1.html
# python tools/wx_data.py      Facts used: which minutes had rain, air/track temperature, humidity.
import json,os,time,urllib.request,collections,statistics as st
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C=R+'/cache/wx';os.makedirs(C,exist_ok=True)
def get(path,f):
    f=C+'/'+f
    if os.path.exists(f):return json.load(open(f))
    for k in range(5):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request('https://api.openf1.org/v1/'+path,headers={'User-Agent':'python'}),timeout=30));break
        except Exception as e:
            if '404' in str(e):d=[];break
            time.sleep(2+3*k)
    else:return None
    json.dump(d,open(f,'w'));time.sleep(.36);return d
ID={'Sakhir':'bh-2002','Jeddah':'sa-2021','Melbourne':'au-1953','Suzuka':'jp-1962','Shanghai':'cn-2004','Miami':'us-2022','Monte Carlo':'mc-1929','Montreal':'ca-1978','Catalunya':'es-1991','Spielberg':'at-1969','Silverstone':'gb-1948','Hungaroring':'hu-1986','Spa-Francorchamps':'be-1925','Zandvoort':'nl-1948','Monza':'it-1922','Madring':'es-2026','Baku':'az-2016','Singapore':'sg-2008','Austin':'us-2012','Mexico City':'mx-1962','Interlagos':'br-1940','Las Vegas':'us-2023','Lusail':'qa-2004','Yas Marina Circuit':'ae-2009'}
S=[s for y in range(2023,2027) for s in get(f'sessions?year={y}',f's{y}.json') or []]
W=collections.defaultdict(list);seen={};fail=0
for s in S:
    id=ID.get(s['circuit_short_name'])
    if not id or s.get('is_cancelled'):continue
    m=s['meeting_key']
    if m not in seen:seen[m]=get(f'weather?meeting_key={m}',f'w{m}.json')
    if seen[m] is None:fail+=1;continue
    r=[q for q in seen[m] if q['session_key']==s['session_key'] and s['date_start']<=q['date']<=s['date_end']]
    if len(r)>20:
        on=[bool(q['rainfall']) for q in r];W[id].append(dict(y=s['year'],n=s['session_name'],w=sum(on)/len(on),starts=sum(b and not a for a,b in zip([False]+on,on)),first=on[0],last=on[-1],t=st.mean(q['track_temperature'] for q in r),a=st.mean(q['air_temperature'] for q in r),h=st.mean(q['humidity'] for q in r)))
json.dump(W,open(C+'/table.json','w'))
print('weekends',len(seen),'failed',fail)
for id in ID.values():
    q=W[id];wet=[x for x in q if x['w']>.04]
    print(id,'sessions',len(q),'rain in',len(wet),'mostly wet',sum(x['w']>.4 for x in q),'races',[f"{x['y']}:{x['w']:.0%}" for x in q if x['n']=='Race'],'hum %.0f'%st.mean([x['h'] for x in q] or [0]))
# The table: chance of rain in a race, share of it that is heavy/long, chance of a grey dry day. 15-20 sessions is a small sample, so each circuit's
# longer reputation (PRI: rough share of wet races since about 2010, our estimate) counts as eight more sessions.
PRI={'au-1953':.12,'cn-2004':.15,'jp-1962':.25,'bh-2002':.02,'sa-2021':.01,'us-2022':.15,'ca-1978':.3,'mc-1929':.2,'es-1991':.1,'at-1969':.2,'gb-1948':.3,'be-1925':.4,'hu-1986':.2,'nl-1948':.3,'it-1922':.12,'es-2026':.06,'az-2016':.06,'sg-2008':.3,'us-2012':.15,'mx-1962':.12,'br-1940':.4,'us-2023':.04,'qa-2004':.02,'ae-2009':.01}
T=[]
for id,pr in PRI.items():
    q=W[id];r=sum(x['w']>.04 for x in q);m=sum(x['w']>.4 for x in q);h=st.mean(x['h'] for x in q)
    T.append(f"'{id}':[{(r+8*pr)/(len(q)+8):.2f},{(m+1)/(r+3):.2f},{min(.7,max(.08,(h-25)/70)):.2f}]")
print('const WXH={'+','.join(T).replace('0.','.')+'};')
