# where the pit autopilot touches walls: python tpitwall.py ids
import sys;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'gridN':3,'laps':6,'form':False,'vsc':False,'fails':False})
        r=await pg.evaluate("""()=>{const T=__t;T.ev("raceState='race';car.lap=1;car.box=true;car.next='S';{const i=(PE0-90+N)%N;putCar(car,i,0,Math.min(60,VP[i]));car.prev=i}ai.forEach((c,k)=>putCar(c,(N/2|0)+k*20,0,0))");const L=[];let w=false;
          T.drive(40,{line:(c,j)=>T.PS*(T.ev('HWI['+j+']')-1.5),rec:(c,v0,h0,t)=>{if(c.wall&&!w)L.push(T.ev('[car.pit,pOff(car.idx),pOff(PE1),pOff(PX0),pOff(PX2),+(car.lat*PS).toFixed(2),+PRC[car.idx].toFixed(2),+PWI[car.idx].toFixed(2),+PWO[car.idx].toFixed(2),+car.v.toFixed(1),+(car.h-HD[car.idx]).toFixed(2)]'));w=c.wall}});return L}""")
        print(t);[print(' ',x) for x in r[:14]];await pg.close()
run(main)
