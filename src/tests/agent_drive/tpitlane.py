# drive the player through the pit lane (Box called, and by steering into the entry road): python tpitlane.py ids|all
import sys;from h import *
from tids import ALL
async def main(b):
    ids=ALL if sys.argv[1]=='all' else sys.argv[1]
    for t in ids.split(','):
        pg=await load(b,t,'race',{'gridN':3,'laps':6,'form':False,'vsc':False,'fails':False})
        await pg.evaluate("()=>__t.drive(1)")
        for mode in (('box','steer') if len(sys.argv)<3 else (sys.argv[2],)):
            r=await pg.evaluate("""m=>{const T=__t;T.ev("raceState='race';car.lap=1;car.box="+(m==='box')+";car.next='S';car.pit=null;{const i=(PE0-90+N)%N;putCar(car,i,0,Math.min(60,VP[i]));car.prev=i}ai.forEach((c,k)=>putCar(c,(N/2|0)+k*20,0,0));lapOn=true;lapValid=true;car.strikes=0");
              const L={walls:0,maxErr:0,commit:null,exitAt:null,stopped:false,t:0,inv:null,lims:[]};let wasWall=false;
              T.drive(62,{line:(c,j)=>{const e=T.ev('PRC['+j+']'),h=T.ev('HWI['+j+']'),ps=T.PS;if(m==='steer'&&e>0)return ps*Math.max(e,0);return T.ev('car.box')?ps*(h-1.5):0},
                rec:(c,v0,h0,t)=>{const s=T.ev('[car.pit,car.q,0,lapValid,car.wall,car.plim]');if(s[0]&&L.commit===null)L.commit=+t.toFixed(1);if(s[0]==='stop')L.stopped=true;
                  if(s[4]&&!wasWall){L.walls++;if(L.lims.length<8)L.lims.push(T.ev('Math.round((car.idx>N/2?car.idx-N:car.idx)*DS)+":"+(car.lat*PS).toFixed(1)+" q "+car.q+"/"+(QN-1)+" off "+car.ql.toFixed(1)+" in "+QL[car.q].toFixed(1)+" out "+QO[car.q].toFixed(1)+" v"+Math.round(car.v*3.6)+" "+(car.pit||"track")'))}wasWall=s[4];if(!s[3]&&L.inv===null)L.inv=+t.toFixed(1);if(s[0]==='out'&&!c.outBox||s[0]==='in'&&s[1]>6&&s[1]<c.boxAt-8){const e=Math.abs(c.ql);if(e>L.maxErr)L.maxErr=+e.toFixed(2)}
                  if(L.commit!==null&&!s[0]&&L.exitAt===null)L.exitAt=+t.toFixed(1)}});
              L.end=T.ev('[lapValid,car.pit,+car.v.toFixed(1),+car.lat.toFixed(1),HWI[car.idx].toFixed(1)]');return L}""",mode)
            print(t,mode,r)
        print('  errs',pg.errs[:3]);await pg.close()
run(main)
