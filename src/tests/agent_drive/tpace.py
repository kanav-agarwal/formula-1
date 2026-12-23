# solo flying lap of one car per team (spread round the lap): gap to the fastest, next to the real 2026 qualifying gap: python tpace.py ids
import sys,json;from h import *
from tids import ALL
JS=r"""()=>{const T=__t,E=T.ev;E("raceState='race'");const seen={},cs=[];for(const c of T.ai){if(seen[c.team]){c.out=true;c.x=1e5;continue}seen[c.team]=1;cs.push(c)}
 E("car.out=true");const R={};cs.forEach((c,k)=>{c.skill=.97*E("teamForm")(c.team);c.pref=0;E("window.__pc=(c,i)=>putCar(c,i,0,VP[i])");window.__pc(c,Math.floor(T.N*(.02+k/cs.length*.9)))});
 const t0=new Map();let tt=0;T.drive(+(window.__TS||230),{ap:false,rec:()=>{tt+=1/120;T.car.lat=60;for(const o of T.ai)if(o.out)o.lat=60;for(const c of cs){c.box=false;c.wear=0;c.temp=95;c.failAt=0;c.dmg=0;c.pen=0;c.stopLap=0;c.bat=.6;c.ovt=false;const L=c.lap;if(c._l===undefined)c._l=L;if(L!==c._l){if(t0.has(c)&&!R[c.team])R[c.team]=tt-t0.get(c);if(!t0.has(c))t0.set(c,tt);c._l=L}}}});
 return [R,E('FIA.q||null'),E('ZONES.map(z=>[Math.round(z[0]*DS),Math.round(z[1]*DS)])'),cs.map(c=>[c.team,c.lap,Math.round(c.v)])]}"""
async def main(b):
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1]).split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':30,'rules':'casual','stewards':False,'dmg':'off','vsc':False,'fails':False,'aiLevel':'mid','form':False})
        R,q,z,cs=await pg.evaluate(JS);q=q or {}
        if not R: print(t,'no laps',cs,pg.errs[:2]);continue
        m=min(R.values());print(t,'best %.2f'%m,' '.join('%s %.2f/%s'%(a,(v/m-1)*100,q.get(a)) for a,v in sorted(R.items(),key=lambda x:x[1])),'zones',z,pg.errs[:2],flush=True);await pg.close()
run(main)
