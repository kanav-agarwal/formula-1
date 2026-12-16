# solo AI lap trace: speed against the racing-line profile, line error, wall and off-track: python ttrace.py id [team index] [step m]
import sys;from h import *
JS=r"""([ti,st])=>{const T=__t,E=T.ev;E("raceState='race'");const c=T.ai[ti];for(const o of T.ai)if(o!==c){o.out=true;o.x=1e5}E("car.out=true");window.__pc=E("(c,i)=>putCar(c,i,0,VP[i])");window.__pc(c,T.N-200);c.skill=.97;c.pref=0;
const V=E("i=>[VPR[i],RLO[i],HWI[i],Math.sqrt(gripOf(ai["+ti+"]))]"),DS=E('DS'),o=[];let lost={},last=-1,t=0,t0=0,tL=0;
T.drive(125,{ap:false,rec:()=>{t+=1/120;T.car.lat=60;for(const o of T.ai)if(o.out)o.lat=60;c.wear=0;c.failAt=0;c.bat=.6;c.ovt=false;c.box=false;c.stopLap=0;if(c.lap===0&&!t0)t0=t;if(c.lap===1&&!tL)tL=t-t0;if(c.lap!==0)return;const i=c.idx,s=Math.floor(i*DS/st);const q=V(i);if(s!==last){last=s;o.push([Math.round(i*DS),Math.round(c.v*3.6),Math.round(q[0]*3.6),+(c.lat-q[1]).toFixed(1),+(q[2]-Math.abs(c.lat)).toFixed(1),+q[3].toFixed(3),c.wall?'W':''].join(' '))}}});return [tL,c.team,o]}"""
async def main(b):
    pg=await load(b,sys.argv[1],'race',{'gridN':21,'laps':30,'rules':'casual','stewards':False,'dmg':'off','vsc':False,'fails':False,'aiLevel':'mid','form':False})
    r=await pg.evaluate(JS,[int(sys.argv[2]) if len(sys.argv)>2 else 0,float(sys.argv[3]) if len(sys.argv)>3 else 50]);print(r[0],r[1]);print('\n'.join(r[2]))
run(main)
