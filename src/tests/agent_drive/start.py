import sys,json;from h import *
JS=r"""(o)=>{const T=__t;const all=[T.car,...T.ai];const ev=[];const wallRun=new Map();const L0=T.rcAll.length;let tt=0;const pv=new Map();
 if(o.noPlayer){T.car.x+=5000;}
 T.drive(o.secs,{rec:(c0)=>{tt+=1/120;
  for(const c of all){const k=c.code||'VER';const v0=pv.get(c);pv.set(c,c.v);
   if(v0!=null&&v0-c.v>4&&!c.wall&&T.rs==='race'&&ev.length<60)ev.push(['dv',k,+tt.toFixed(2),Math.round(v0*3.6),Math.round(c.v*3.6),c.idx,+c.lat.toFixed(1)]);
   if(c.wall){const r=wallRun.get(c)||{t0:tt,n:0,i0:c.idx};r.n++;r.i=c.idx;r.v=Math.round(c.v*3.6);r.lat=+c.lat.toFixed(1);r.dh=+(((c.h-T.HD[c.idx]+9*Math.PI)%(2*Math.PI))-Math.PI).toFixed(2);r.pit=c.pit;r.dmg=c.dmg;r.br=JSON.stringify(c.broken||{})+JSON.stringify(c.bent||{})+(c.punct||'');wallRun.set(c,r)}
   else if(wallRun.has(c)){const r=wallRun.get(c);if(tt-r.t0>.5&&ev.length<60)ev.push(['wallrun',k,+r.t0.toFixed(1),+(tt-r.t0).toFixed(1),r.n,r.i0,r.i,r.v,r.lat,r.dh,r.pit,r.br]);wallRun.delete(c)}}}});
 for(const [c,r] of wallRun)ev.push(['wallrun-open',c.code||'VER',+r.t0.toFixed(1),+(tt-r.t0).toFixed(1),r.n,r.i0,r.i,r.v,r.lat,r.dh,r.pit,r.br,c.out,c.stuck]);
 return {ev,rc:T.rcAll.slice(0,T.rcAll.length-L0).reverse().slice(0,30),N:T.N,turns:T.turnIdx.slice(0,4)}}"""
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':3,'rules':'standard','stewards':True,'dmg':'light','vsc':True,'fails':False,'slot':'back','aiLevel':'mid','form':False})
        s=await pg.evaluate(JS,{'secs':float(sys.argv[2]),'noPlayer':False})
        print('=====',t,s['N'],s['turns'])
        for e in s['ev']:print(' ',e)
        for e in s['rc']:print('  rc',e)
        await pg.close()
run(main)
