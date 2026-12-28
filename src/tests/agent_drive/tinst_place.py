# builds every tile and checks where the instances stand: on the road, kerb, paved strip, gravel or pit road
import sys;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'practice',{'gfx':'perf','dens':'high'});
        print(t,await pg.evaluate("""()=>__t.ev(`(()=>{const o={g:0,p:0,road:0,paved:0,pit:0,inwall:0,ms:0,maxT:0,ex:[]};INST.tick();const all=[...INST.GT.map(t=>[t,0]),...INST.PT.values()].map(q=>Array.isArray(q)?q:[q,1]);
         for(const [t,k] of all){camera.position.set(t.x,3,t.z);const T0=performance.now();for(let z=0;z<1;z++){INST.reset&&INST.reset();INST.tick()}const d=performance.now()-T0;o.maxT=Math.max(o.maxT,d);if(!t.m||t.m===1||t.chk)continue;t.chk=1;const a=t.m.geometry.attributes.aP.array;for(let i=0;i<a.length;i+=4){const x=a[i],z=a[i+2],e=trackSide(x,z);k?o.p++:o.g++;
          const w=(e.s>0?WR_:WL_)[e.i],pd=PAV[e.s>0?1:0][e.i];if(e.d<80){if(e.d<HWI[e.i]+.6)o.road++;else if(!k&&e.d<HWI[e.i]+pd-.4)o.paved++;if(k&&e.d<w-.3){o.inwall++;if(o.ex.length<3)o.ex.push([e.i*DS|0,e.s,+e.d.toFixed(1),+w.toFixed(1),t.rows[0][9]||0])}}if((!k||i%40===0)&&onPitRoad(x,z,4.5))o.pit++}}
         o.maxT=Math.round(o.maxT);return JSON.stringify(o)})()`)"""),pg.errs[:2],flush=True);await pg.close()
run(main)
