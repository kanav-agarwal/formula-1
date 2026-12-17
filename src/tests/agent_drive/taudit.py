# every contact in real racing, with what both cars were doing and what the stewards decided: python taudit.py ids laps auto|bot [verbose]
# auto: the player has automatic pedals and only steers (a phone player); bot: the player's car is driven like an AI car
import sys,json;from h import *
JS=r"""([secs,mode])=>{const T=__t;window.__BOT=mode==='bot';
 T.ev(`(()=>{car.pref=car.pref||0;car.skill=.95;car.lane=car.lane||0;window.__C=[];window.__D=[];const j0=judge,o0=openInc,d0=decide;
  let cur=null;judge=function(a,b,J){if(J<2.5||a.incT>time||b.incT>time)return;const P=c=>c.pre||c,H=c=>(c.lh||[]).slice(-14).filter((_,i)=>i%3==0).map(h=>+(h.l).toFixed(1)).join('/');let d=((b.idx-a.idx+N)%N)*DS;if(d>N*DS/2)d-=N*DS;
   cur={t:+raceT.toFixed(1),lap:car.lap,a:nm(a),b:nm(b),me:a===car||b===car,J:+J.toFixed(1),d:+d.toFixed(1),a_:[+P(a).lat.toFixed(1),Math.round(P(a).v*3.6),+P(a).latV.toFixed(1)],b_:[+P(b).lat.toFixed(1),Math.round(P(b).v*3.6),+P(b).latV.toFixed(1)],ha:H(a),hb:H(b),vp:Math.round(VP[a.idx]*3.6),k:+(1/(Math.abs(KA[a.idx])+1e-5)).toFixed(0),at:'-',note:''};__C.push(cur);j0(a,b,J);cur=null};
  openInc=function(a,b,at,sev,why,note){if(cur){cur.at=at?nm(at):'none';cur.sev=sev;cur.note=why||note}return o0(a,b,at,sev,why,note)};
  const g0=givePen;givePen=function(c,k,s,w){if(c===car)__D.push('  PEN '+k+' '+s+' '+w+' @'+raceT.toFixed(1)+' L'+car.lap);return g0(c,k,s,w)};
  decide=function(at,v,s,w){__D.push(nm(at)+' ['+s+'] '+(w||'')+nm(v)+' @'+raceT.toFixed(1));d0(at,v,s,w)}})()`);
 const all=[T.car,...T.ai],L=2.55,W=.95;const S={ov:0,ovMax:0,ovMe:0,ex:[]};
 const pen=(a,b)=>{let m=9;const ca=Math.cos(a.h),sa=Math.sin(a.h),cb=Math.cos(b.h),sb=Math.sin(b.h),dx=b.x-a.x,dz=b.z-a.z;for(const [x,z] of[[ca,sa],[-sa,ca],[cb,sb],[-sb,cb]]){const r=L*Math.abs(ca*x+sa*z)+W*Math.abs(-sa*x+ca*z)+L*Math.abs(cb*x+sb*z)+W*Math.abs(-sb*x+cb*z);m=Math.min(m,r-Math.abs(dx*x+dz*z));if(m<=0)return 0}return m};
 const RL=T.ev('RLO');
 T.drive(secs,{line:(c,j)=>RL[j],rec:()=>{for(let i=0;i<all.length;i++)for(let j=i+1;j<all.length;j++){const a=all[i],b=all[j];if(a.out||b.out||Math.abs(a.x-b.x)>6||Math.abs(a.z-b.z)>6)continue;const p=pen(a,b);if(p>.25){S.ov++;if(i===0)S.ovMe++;if(p>S.ovMax){S.ovMax=p;S.w=[a.code||'VER',b.code,a.pit,b.pit,a.idx]}}}}});
 return{S,C:__C,D:__D,pen:T.car.pen,warn:T.car.warn,out:all.filter(c=>c.out).length,rc:T.rcAll.length,errs:0,hit:T.car.dmg}}"""
async def main(b):
    ids=IDS if sys.argv[1]=='all' else sys.argv[1].split(',');laps=int(sys.argv[2]);mode=sys.argv[3];vb=len(sys.argv)>4
    for t in ids:
        pg=await load(b,t,'race',{'gridN':21,'laps':laps,'rules':'standard','stewards':True,'dmg':'light','vsc':True,'fails':False,'slot':'mid','aiLevel':'mid','form':False})
        r=await pg.evaluate(JS,[laps*95,mode]);C=r['C'];me=[c for c in C if c['me']]
        print('=====',t,mode,'contacts',len(C),'player',len(me),'| overlap frames',r['S']['ov'],'max %.2f m'%r['S']['ovMax'],r['S'].get('w'),'| player pen',r['pen'],'warn',r['warn'],'| out',r['out'],pg.errs[:1])
        for c in (C if vb else me):print('  ',c['t'],'L%d'%c['lap'],c['a'],c['a_'],c['ha'],'|',c['b'],c['b_'],c['hb'],'| d',c['d'],'J',c['J'],'vp',c['vp'],'R',c['k'],'=>',c['at'],c.get('sev',''),c['note'])
        for d in r['D']:print('    DEC',d)
        await pg.close()
run(main)
