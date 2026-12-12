# full AI race: python race.py ids laps
import sys,json;from h import *
JS=r"""(maxT)=>{const T=__t;const all=[T.car,...T.ai];const S={wall:{},wallHard:[],off:{},overlapTrack:0,overlapPit:0,ovEx:[],tele:[],stuckRes:0,lap1:null,start:[],rc:[],maxLatAI:0,offEx:[]};
 const prevPos=new Map();let tt=0;const L0=T.rcAll.length;
 // grid order
 S.grid=all.map(c=>[c.code||'VER',c.idx]).sort((a,b)=>0);
 const ovSeen=new Set();
 for(let chunk=0;chunk<maxT/5;chunk++){
  T.drive(5,{rec:(c0,v0,h0,t)=>{tt+=1/120;
   for(const c of all){if(c.out)continue;const key=c.code||'VER';const p=prevPos.get(c);if(p){const d=Math.hypot(c.x-p[0],c.z-p[1]);if(d>c.v/120+2.5&&T.rs==='race')S.tele.push([key,+d.toFixed(1),c.idx,+tt.toFixed(1)])}prevPos.set(c,[c.x,c.z]);
     if(c.wall&&c.wallV>3){S.wall[key]=(S.wall[key]||0)+1;if(c.wallV>12&&S.wallHard.length<25)S.wallHard.push([key,Math.round(c.wallV*3.6),c.idx,+c.lat.toFixed(1),+tt.toFixed(1),c.pit||''])}
     if(!c.pit&&Math.abs(c.lat)>T.HW+1&&c!==T.car){S.off[key]=(S.off[key]||0)+1;if(S.offEx.length<15&&Math.random()<.01)S.offEx.push([key,c.idx,+c.lat.toFixed(1),Math.round(c.v*3.6)])}
     if(c!==T.car)S.maxLatAI=Math.max(S.maxLatAI,Math.abs(c.lat)*(c.pit?0:1))}
   for(let i=0;i<all.length;i++)for(let j=i+1;j<all.length;j++){const a=all[i],b=all[j];if(a.out||b.out)continue;const d=Math.hypot(a.x-b.x,a.z-b.z);if(d<1.6){const pit=a.pit||b.pit;const k=(a.code||'VER')+'/'+(b.code||'VER');if(pit)S.overlapPit++;else S.overlapTrack++;if(!ovSeen.has(k)&&S.ovEx.length<12){ovSeen.add(k);S.ovEx.push([k,+d.toFixed(2),a.pit||'',b.pit||'',a.idx,+tt.toFixed(1),Math.round(a.v*3.6),Math.round(b.v*3.6)])}}}
  }});
  if(S.lap1==null&&T.car.lap>=1){S.lap1=all.map(c=>[c.code||'VER',c.lap,c.idx])}
  if(T.rs==='done'&&all.every(c=>c.out||c.finish))break}
 S.res=all.map(c=>({c:c.code||'VER',fin:c.finish?+c.finish.toFixed(1):null,best:isFinite(c.best)?+c.best.toFixed(2):null,stops:c.stops,out:c.out,dmg:+(c.dmg||0).toFixed(2),pen:c.pen+(c.post||0),log:(c.log||[]).join('; '),lap:c.lap})).sort((a,b)=>(a.fin??1e9)-(b.fin??1e9));
 S.rc=T.rcAll.slice(0,T.rcAll.length-L0).reverse();S.simT=+tt.toFixed(0);S.state=T.rs;return S}"""
async def main(b):
    laps=int(sys.argv[2]) if len(sys.argv)>2 else 3
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':laps,'rules':'standard','stewards':True,'dmg':'light','vsc':True,'fails':True,'slot':'mid','aiLevel':'mid','form':False})
        s=await pg.evaluate(JS,laps*130+60)
        print('=====',t,'state',s['state'],'simT',s['simT'])
        for k in ['wall','wallHard','off','offEx','maxLatAI','overlapTrack','overlapPit','ovEx','tele','lap1']:print(' ',k,json.dumps(s[k]))
        print('  results');[print('   ',json.dumps(r)) for r in s['res']]
        print('  rc');[print('   ',x) for x in s['rc'][:60]]
        print('  errs',pg.errs[:2])
        await pg.close()
run(main)
