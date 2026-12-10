import json,math,sys
D='/home/claude/assets_dl/f1-circuits/circuits/'
# id: (grand prix, short name, country code, type, default time of day, laps, first-turn hint)
CAL=[('au-1953','Australian Grand Prix','Melbourne','AU','park','day'),
('cn-2004','Chinese Grand Prix','Shanghai','CN','perm','day'),
('jp-1962','Japanese Grand Prix','Suzuka','JP','perm','day'),
('us-2022','Miami Grand Prix','Miami','US','park','day'),
('ca-1978','Canadian Grand Prix','Montréal','CA','park','day'),
('mc-1929','Monaco Grand Prix','Monaco','MC','street','day'),
('es-1991','Barcelona-Catalunya Grand Prix','Barcelona','ES','perm','day'),
('at-1969','Austrian Grand Prix','Spielberg','AT','perm','day'),
('gb-1948','British Grand Prix','Silverstone','GB','perm','day'),
('be-1925','Belgian Grand Prix','Spa','BE','perm','day'),
('hu-1986','Hungarian Grand Prix','Hungaroring','HU','perm','day'),
('nl-1948','Dutch Grand Prix','Zandvoort','NL','perm','day'),
('it-1922','Italian Grand Prix','Monza','IT','perm','day'),
('es-2026','Spanish Grand Prix','Madring','ES','street','day'),
('az-2016','Azerbaijan Grand Prix','Baku','AZ','street','day'),
('sg-2008','Singapore Grand Prix','Marina Bay','SG','street','night'),
('us-2012','United States Grand Prix','Austin','US','perm','day'),
('mx-1962','Mexico City Grand Prix','Mexico City','MX','perm','day'),
('br-1940','São Paulo Grand Prix','Interlagos','BR','perm','day'),
('us-2023','Las Vegas Grand Prix','Las Vegas','US','street','night'),
('qa-2004','Qatar Grand Prix','Lusail','QA','perm','night'),
('ae-2009','Abu Dhabi Grand Prix','Yas Marina','AE','perm','sunset'),
('bh-2002','Bahrain Grand Prix','Sakhir','BH','perm','night'),
('sa-2021','Saudi Arabian Grand Prix','Jeddah','SA','street','night')]
REAL={'au-1953':14,'cn-2004':16,'jp-1962':18,'us-2022':19,'ca-1978':14,'mc-1929':19,'es-1991':14,'at-1969':10,'gb-1948':18,'be-1925':19,'hu-1986':14,'nl-1948':14,'it-1922':11,'es-2026':22,'az-2016':20,'sg-2008':19,'us-2012':20,'mx-1962':17,'br-1940':15,'qa-2004':16,'ae-2009':16,'bh-2002':15,'sa-2021':27,'us-2023':17}
REVERSE={'sg-2008'}  # dataset is drawn the wrong way round for Singapore (it runs anticlockwise)
out=[]
for rnd,(i,gp,short,cc,typ,tod) in enumerate(CAL):
    f=json.load(open(D+i+'.geojson'))['features'][0];c=f['geometry']['coordinates'];p=f['properties']
    if c[0]==c[-1]:c=c[:-1]
    if i in REVERSE:c=[c[0]]+c[1:][::-1]
    la0=sum(y for x,y in c)/len(c);lo0=sum(x for x,y in c)/len(c)
    pts=[[round((x-lo0)*111320*math.cos(math.radians(la0)),1),round((y-la0)*110540,1)] for x,y in c]
    L=p['length'];laps=78 if i=='mc-1929' else math.ceil(305000/L)
    out.append(dict(id=i,gp=gp,n=short,full=p['Name'],cc=cc,type=typ,tod=tod,len=L,laps=laps,year=p['firstgp'],turns=REAL[i],cal=rnd+1 if rnd<22 else 0,o=[round(lo0,6),round(la0,6)],pts=pts))
open('/home/claude/tracks.js','w').write('// Circuit outlines from bacinger/f1-circuits (MIT licence, Copyright (c) 2019-2025 Tomislav Bacinger)\nwindow.F1TRACKS='+json.dumps(out,separators=(',',':'),ensure_ascii=False)+';\n')
print(len(out),'tracks',sum(len(o['pts']) for o in out),'pts')
