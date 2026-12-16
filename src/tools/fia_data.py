# builds fia.js (per-circuit data transcribed from FIA 2026 event documents). Positions below are copied from each event's official
# "Circuit Map" sheet (Competition Notes); "T14+50" = 50 m after Turn 14, "E"/"X" = entry/exit of the turn (taken as 30 m before / 25 m after it).
# Japan and China come from the FIA "Power Unit Information" sheets, which give plain lap distances; their straight-mode zones are not listed there.
# qualifying: python tools/fia_data.py <folder of "final qualifying classification" PDFs as text (pdftotext -table)>
import re,sys,json,glob,os,statistics
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tr=json.loads(re.search(r'window\.F1TRACKS=(\[.*\])',open(R+'/tracks.js',encoding='utf-8').read(),re.S).group(1));TR={t['id']:t for t in tr}
# id: (centreline m, S1 m, S2 m, detection, activation, speed trap, [straight mode zones: normal grip start], pit limit, turns where a track-limits breach also costs the next lap)
D={
'au-1953':(5278,1753,1413,'T13+15','T14E','T1-120',['T14+50','T2+20','T5+85','T8+35','T10+60'],80,[]),
'cn-2004':(5451,None,None,5130,5250,None,None,80,[]),
'jp-1962':(5807,None,None,5480,5562,None,None,80,['17']),
'us-2022':(5412,1866,1730,'T17+20','T18+10','T17-150',['T19X','T8+165','T16+90'],80,[]),
'ca-1978':(4361,1092,1396,'T13E','T13+70','T13-250',['T14+100','T7+50','T9+60','T11+30'],80,[]),
'mc-1929':(3337,1051,1419,'T16+80','T18+40','T10-190',[],60,[]),
'es-1991':(4657,1619,1765,'T13','T14E','T1-220',['T14+45','T3-15','T5+90','T9+40'],80,['14']),
'at-1969':(4326,1215,1697,'T10-50','T10+110','T4-170',['T10+110','T1+110','T3+90','T8+10'],80,[]),
'gb-1948':(5891,1823,2464,'T17X','T17+95','T15-140',['T18+65','T5+55','T7+155','T14+65'],80,['18']),
'be-1925':(7004,2254,2820,'T19E','T19+130','T4+30',['T19+190','T1+140','T4+60','T15+140','T17+80'],80,[]),
'hu-1986':(4381,1736,1542,'T14E','T14-5','T1-310',['T14+40','T1A+0','T3+50','T11+60'],80,['14']),
'nl-1948':(4259,1483,1452,'T13-10','T14+15','T1-95',['T14+20','T10+50'],80,[]),
'it-1922':(5793,1909,1823,'T11E','T11','T1-190',['T11+30','T3+70','T7+170','T10+130'],80,['11']),
'es-2026':(5414,1839,2049,None,None,None,None,80,[]),
'az-2016':(6003,2033,2025,'T16+90','T17-20','T20+210',['T19+45','T2+110'],80,[]),
'sg-2008':(4927,1639,1782,'T17E','T17+30','T1-150',['T19+30','T5+50','T9+70','T13+115','T15+70'],80,[]),
'us-2012':(5513,1658,1941,'T20+30','T20+120','T12-180',['T20+120','T11+110'],80,['20']),
'mx-1962':(4304,1914,1494,'T15','T17','T1-230',['T17+70','T3+150','T11+70'],80,['17']),
'br-1940':(4309,1236,1943,'T12+20','T13+30','T1-90',['T14+40','T3+10'],80,[]),
'us-2023':(6201,1693,1735,'T16X','T16+40','T14-140',['T4+40','T12+110','T16+45'],80,[]),
'qa-2004':(5419,2073,1594,'T16X','T16+40','T1-210',['T16+40','T3+60','T10+70','T15+70'],80,['16']),
'ae-2009':(5281,1203,2349,'T16E','T16+75','T6-150',['T16+70','T4-75','T5+90','T8+40'],80,[]),
}
# which event each text file is: pole time -> circuit (checked against the circuit name printed on the sheet or cover)
KEY=[('SUZUKA','jp-1962'),('MARINA','sg-2008'),('BUDAPEST','hu-1986'),('HUNGARIAN','hu-1986'),('LAS VEGAS','us-2023'),('MIAMI','us-2022'),('SHANGHAI','cn-2004'),('CHINESE','cn-2004'),('UNITED STATES','us-2012'),('PAULO','br-1940'),('BAKU','az-2016'),('ABU DHABI','ae-2009'),('AUSTRALIAN','au-1953'),('BARCELONA','es-1991'),('ZANDVOORT','nl-1948'),('CANADIAN','ca-1978'),('MONTR','ca-1978'),('MONACO','mc-1929'),('MONZA','it-1922'),('ITALIA','it-1922'),('MADR','es-2026'),('SPANISH','es-2026'),('QATAR','qa-2004'),('LUSAIL','qa-2004'),('SPIELBERG','at-1969'),('AUSTRIAN','at-1969'),('SILVERSTONE','gb-1948'),('BRITISH','gb-1948'),('SPA-F','be-1925'),('BELGIAN','be-1925'),('MEXICO','mx-1962')]
TM=[('Mercedes','MER'),('Red Bull Racing','RBR'),('Ferrari HP','FER'),('McLaren','MCL'),('Alpine','ALP'),('Racing Bulls','RB'),('Williams','WIL'),('Audi','AUD'),('Haas','HAA'),('Cadillac','CAD'),('Aston','AST')]
sec=lambda s:int(s.split(':')[0])*60+float(s.split(':')[1]);Q={}
def ident(f,U,n):
    # the circuit name in the sheet, else the average speed on the pole line gives the lap length
    for a,b in KEY:
        if a in U[:2500]: return b
    m=re.search(r'POLE POSITION LAP.*?(\d:\d\d\.\d{3})\s+([\d.]+)\s*KM/H',U,re.S);L=sec(m.group(1))*float(m.group(2))/3.6
    b=min(D,key=lambda k:abs(D[k][0]-L));assert abs(D[b][0]-L)<6,(f,L);return b
for f in sorted(glob.glob(sys.argv[1]+'/*.txt')):
    t=open(f,encoding='latin1').read();U=t.upper()
    if 'POLE POSITION' not in U: continue
    q={};first=None
    for l in t.splitlines():
        tm=next((b for a,b in TM if a in l),None);ts=[sec(x) for x in re.findall(r'(?<![\d:])\d:\d\d\.\d{3}',l)];m=re.match(r'\s*\d+\s+\d+\s+(?:\S+ )*?([A-Z]{3,})',l)
        if not tm or not ts or not m: continue
        first=first or m.group(1)[:3];q.setdefault(tm,[]).append(ts)
    k=ident(f,U,0);assert k not in Q,k
    b=[min(x[i] for v in q.values() for x in v if len(x)>i) for i in range(3)];p=re.search(r'POLE POSITION LAP.*?(\d:\d\d\.\d{3})',t,re.S).group(1)
    Q[k]=(p,first,{a:round((min(x[-1]/b[len(x)-1] for x in v if len(x)==max(map(len,v)))-1)*100,2) for a,v in q.items()})
# cornering grip scale from tests/agent_drive/tgrip.py (a perfect simulated lap = the real pole), capped at 1.45
GS={'au-1953': 1.45, 'cn-2004': 1.212, 'jp-1962': 1.302, 'us-2022': 1.12, 'ca-1978': 1.202, 'mc-1929': 1.234, 'es-1991': 1.151, 'at-1969': 1.334, 'gb-1948': 1.399, 'be-1925': 1.162, 'hu-1986': 1.326, 'nl-1948': 1.331, 'it-1922': 1.288, 'es-2026': 1.45, 'az-2016': 1.45, 'sg-2008': 1.435, 'us-2012': 1.45, 'mx-1962': 1.404, 'br-1940': 1.15, 'us-2023': 1.185, 'qa-2004': 1.369, 'ae-2009': 1.45, 'bh-2002': 0.6}
out={}
for k,(L,s1,s2,det,act,trap,sm,pit,tl) in D.items():
    T=TR[k];f=T['len']/L;tn={l:x*T['len'] for x,l in (T.get('tn') or [])}
    def m(e):
        if e is None: return None
        if not isinstance(e,str): return round(e*f)
        g=re.match(r'T(\d+A?)([EX]?)([+-]\d+)?$',e);return round((tn[g.group(1)]+{'E':-30,'X':25,'':0}[g.group(2)]+int(g.group(3) or 0))%T['len'])
    o={'pit':pit}
    if s1:o['s']=[round(s1*f),round((s1+s2)*f)]
    if det is not None:o['det'],o['act']=m(det),m(act)
    if trap:o['trap']=m(trap)
    if sm is not None:o['sm']=[m(z) for z in sm]
    if tl:o['tl']=tl
    if k in Q and k!='br-1940':# the 2026 Interlagos session was about 17 s off a dry lap, so its times are no guide
        o['pole'],o['by'],o['q']=Q[k]
    if k in GS:o['gs']=GS[k]
    out[k]=o
# real starting grids: second argument = folder of "final starting grid" PDFs as text. Events are told apart by the race date. Pit lane starters go last;
# a stand-in's slot goes to the regular driver they replaced, and a regular who did not start at all goes to the back
if len(sys.argv)>2:
    NUM={12:'ANT',63:'RUS',1:'NOR',44:'HAM',16:'LEC',81:'PIA',3:'VER',6:'HAD',30:'LAW',10:'GAS',41:'LIN',43:'COL',87:'BEA',5:'BOR',27:'HUL',55:'SAI',31:'OCO',14:'ALO',23:'ALB',18:'STR',77:'BOT',11:'PER'}
    EV=dict(AUS='au-1953',CHN='cn-2004',JPN='jp-1962',MIA='us-2022',CAN='ca-1978',MON='mc-1929',BCN='es-1991',AUT='at-1969',GBR='gb-1948',BEL='be-1925',HUN='hu-1986',NED='nl-1948',ITA='it-1922',ESP='es-2026',AZE='az-2016',SGP='sg-2008',USA='us-2012',MEX='mx-1962',BRA='br-1940',LAS='us-2023',QAT='qa-2004',UAE='ae-2009')
    AV={c:[] for c in NUM.values()};seen=set()
    for f in sorted(glob.glob(sys.argv[2]+'/*.txt')):
        t=open(f,encoding='latin1').read();k=EV[re.search(r'Enclosed\s+(\w+)',t)[1]];assert k not in seen,k;seen.add(k);g={};pit=[];inpit=False
        for l in t.splitlines():
            if re.search(r'P\s*IT\s+LANE',l):inpit=True;continue
            if inpit:
                m=re.match(r'\s*(\d{1,2})\s+[A-Z][a-z\x80-\xff]+ [A-Z]',l)
                if m:pit.append(int(m[1]))
            else:
                for m in re.finditer(r'(?:^|\s{2,})(\d{1,2})\s+(\d{1,2})\s+[A-Z][\w\x80-\xff\'-]+ [A-Z]',l):g[int(m[1])]=int(m[2])
        assert sorted(g)==list(range(1,len(g)+1)),(k,sorted(g))
        o=[NUM.get(n) for n in [g[i] for i in sorted(g)]+pit];miss=[c for c in NUM.values() if c not in o]
        assert o.count(None)<=1,(k,o)
        o=[c or miss[0] for c in o];o+=[c for c in NUM.values() if c not in o];assert len(set(o))==22,(k,o)
        out[k]['g']=' '.join(o)
        for i,c in enumerate(o):AV[c].append(i)
    assert len(seen)==22,seen
    GRID=' '.join(sorted(AV,key=lambda c:statistics.mean(AV[c])))# season average, for circuits without a 2026 race
med={a:round(statistics.median(Q[k][2].get(a,9) for k in Q),2) for _,a in TM}
sys.path.insert(0,os.path.join(R,'tools'));import tyre_data;tyre_data.add(out)  # tyre life per circuit
open(R+'/fia.js','w',encoding='utf-8').write('// generated by tools/fia_data.py from FIA 2026 event documents: lap distances in metres from the line; q = team gap (%) to the fastest car, in the last part of qualifying the team reached\nwindow.F1FIA='+json.dumps(out,separators=(',',':'))+';\nwindow.F1FIAMED='+json.dumps(med,separators=(',',':'))+(';\nwindow.F1GRID='+json.dumps(GRID) if len(sys.argv)>2 else '')+';\n')
print(len(Q),med)
for k,o in out.items():print(k,o)
