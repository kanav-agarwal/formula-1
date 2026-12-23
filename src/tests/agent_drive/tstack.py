# double stacks: two team-mates into the pits nose to tail at several gaps: python tstack.py ids   -> closest they come at the box (metres between the bodies; below 0 = overlap)
import sys;from h import *
JS=r"""gap=>{const T=__t,out=[];window.__BOT=true;return T.ev(`(()=>{const by={};for(const c of ai)(by[c.boxAt]=by[c.boxAt]||[]).push(c);const P=Object.values(by).filter(l=>l.length>1);const p=P[P.length-1];window.__p=p;
 raceState='race';[car,...ai].forEach((c,k)=>{c.lap=1;if(!p.includes(c))c.out=true});
 p.forEach((c,k)=>{const q=Math.max(2,Math.round(QL0-4-k*(${gap}/DS)));c.x=QX[q];c.z=QZ[q];c.h=QH[q];c.v=PIT_V;c.pit='in';c.q=c.pq=q;c.ql=0;c.box=true;c.idx=QI[q];c.stops=0;c.lap=1});return 1})()`),(()=>{
 const [a,b]=T.ev('__p');let m=99,w=null;const pen=()=>{const L=2.6,W=1,dx=b.x-a.x,dz=b.z-a.z;let s=-99;for(const h of[a.h,a.h+Math.PI/2,b.h,b.h+Math.PI/2]){const x=Math.cos(h),z=Math.sin(h),r=q=>L*Math.abs(Math.cos(q)*x+Math.sin(q)*z)+W*Math.abs(-Math.sin(q)*x+Math.cos(q)*z);s=Math.max(s,Math.abs(dx*x+dz*z)-r(a.h)-r(b.h))}return s};
 T.drive(60,{rec:()=>{if(!a.pit||!b.pit)return;const s=pen();if(s<m){m=s;const D=T.ev('DS');w=[a.pit,b.pit,+(((b.boxAt-b.q)*D).toFixed(1)),+a.ql.toFixed(1),+b.ql.toFixed(1),+b.v.toFixed(1)]}}});return[+m.toFixed(2),w,a.stops,b.stops]})()}"""
async def main(b):
    for t in sys.argv[1].split(','):
        for g in(7,10,16,26):
            pg=await load(b,t,'race',{'gridN':21,'laps':10,'fails':False,'vsc':False,'form':False});print(t,'gap',g,await pg.evaluate(JS,g),pg.errs[:1],flush=True);await pg.close()
run(main)
