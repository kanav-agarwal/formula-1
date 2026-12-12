# one practice lap per circuit with assist full + autopilot: speeds, g, walls, off-track, track-limits banners
import sys,json;from h import *
JS=r"""()=>{const T=__t;const s={vmax:0,dec:0,lat:0,acc:0,wall:0,wallMaxV:0,off:0,surf:0,tl:[],spin:0,slideT:0,mins:[],lapT:null,osc:0};let lastB=null,started=false,pst=0,psgn=0;
 const r=T.drive(150,{rec:(c,v0,h0,t,o)=>{const a=(c.v-v0)*120,yr=((c.h-h0+Math.PI*3)%(2*Math.PI)-Math.PI)*120,al=Math.abs(yr*c.v)/9.81;
   s.vmax=Math.max(s.vmax,c.v*3.6);if(t>1){s.dec=Math.min(s.dec,a/9.81);s.acc=Math.max(s.acc,a/9.81);if(!c.wall)s.lat=Math.max(s.lat,al)}
   if(c.wall){s.wall++;s.wallMaxV=Math.max(s.wallMaxV,c.wallV*3.6);if(s.wall<4||c.wallV>5)s.wl=(s.wl||[]);if(c.wallV>3&&(s.wl||[]).length<6)(s.wl=s.wl||[]).push([c.idx,Math.round(c.wallV*3.6),+c.lat.toFixed(1)])}
   if(Math.abs(c.lat)>T.HW+1)s.off++;if(T.surfAt(c))s.surf++;if(c.slide>.05)s.slideT++;
   const sg=Math.sign(T.P.wheel);if(Math.abs(T.P.wheel)>.5&&sg!==psgn){s.osc++;psgn=sg}
   const b=T.B;if(b&&b!==lastB){s.tl.push([+t.toFixed(1),b.a,b.b,c.idx,+c.lat.toFixed(1)]);}lastB=b;
   if(T.laps.length&&s.lapT==null)s.lapT=T.laps[0].t;}});
 s.lapsDone=T.laps.map(l=>[+l.t.toFixed(2),l.valid]);
 // corner min speeds at official turns
 return s}"""
JS2=r"""()=>{const T=__t;const vs=[];const out=[];T.drive(130,{rec:(c)=>{vs[c.idx]=Math.min(vs[c.idx]??1e9,c.v*3.6)}});
 T.turnIdx.forEach((i,k)=>{let m=1e9;for(let d=-30;d<=30;d++){const v=vs[(i+d+T.N)%T.N];if(v!=null)m=Math.min(m,v)}out.push(T.TLAB[k]+':'+Math.round(m))});let ideal=0,vmin=1e9;for(let i=0;i<T.N;i++){const v=Math.min(T.VP[i],T.VF[i]);ideal+=T.DS/v;vmin=Math.min(vmin,v)}return out.join(' ')+' | idealLap '+ideal.toFixed(1)+' minVP '+Math.round(vmin*3.6)+' type '+T.TRK.type+' HW '+T.HW+' WALL '+T.WALL}"""
async def main(b):
    ids=sys.argv[1].split(',') if len(sys.argv)>1 else IDS
    for t in ids:
        pg=await load(b,t,'practice',{'traffic':'off'})
        s=await pg.evaluate(JS)
        print(t,json.dumps({k:(round(v,2) if isinstance(v,float) else v) for k,v in s.items()}))
        print('   turns',await pg.evaluate(JS2), pg.errs[:1])
        await pg.close()
run(main)
