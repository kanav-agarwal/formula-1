# tilt steering delay: python ttilt.py id [page]  the phone is turned 15 degrees at once at 200 km/h: ms until the car and the chase view turn at 63% and 90% of their final rate, and the shake left from a trembling sensor
import sys;from h import *
JS=r"""()=>__t.ev(`(()=>{SET.steer='tilt';SET.sens=30;tilt.on=true;tilt.blocked=false;tilt.got=true;tilt.center=0;const o={},put=()=>{const i=START_I;car.x=PX[i];car.z=PZ[i];car.h=HD[i];car.idx=car.prev=i;car.lat=0;car.v=55;tilt.raw=0;tilt.val=0;car.stL=0;car.camH=car.h;camInit=false};
 for(const cam of['car','chase']){SET.cam='chase';put();sync(1/120,time);let r=[],p=cam==='car'?car.h:car.camH;tilt.raw=15;for(let k=0;k<72;k++){car.v=55;step(1/120);sync(1/120,time);const q=cam==='car'?car.h:car.camH;r.push((q-p)*120);p=q}const f=r[71];o[cam]=[.63,.9].map(z=>Math.round((r.findIndex(x=>x>=f*z)+1)/120*1000))}
 put();let m=0;for(let k=0;k<240;k++){tilt.raw=(Math.random()-.5)*1.2;step(1/120);m=Math.max(m,Math.abs(car.stShow))}o.tremble=+m.toFixed(4);return JSON.stringify(o)})()`)"""
async def main(b):
    pg=await load(b,sys.argv[1],'practice',{'steer':'touch'});print(await pg.evaluate(JS),pg.errs[:2])
run(main)
