# tyre smoke, lock-ups, dust and marks: python tsmoke.py id -> shots/smoke_<id>.png (race start, a lock-up, gravel, a spin; real frames in slow motion)
import sys,io;from h import *
from PIL import Image
async def main(b):
    t=sys.argv[1];pg=await b.new_page(viewport={'width':960,'height':540});pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)));pg.on('console',lambda m:'tyreFx' in m.text and pg.errs.append(m.text))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'));pg.set_default_timeout(120000)
    await pg.add_init_script("localStorage.setItem('lvf1set',"+json.dumps(json.dumps({'track':t,'gfx':'bal','tod':'day','steer':'touch','assist':'full','voice':False,'eng':False,'cam':'chase','gridN':21,'laps':5,'form':False}))+");window.__FREEZE=true")
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_function("()=>__t.state==='play'");sheet=Image.new('RGB',(1920,1080))
    # each case: how the car is held while __t.drive steps the game and draws the particles
    cases=[("race start","const i=(N-120)%N;car.v=9;","car.spin=true;for(const c of ai)c.spin=true"),("lock-up","putCarT(Math.round(N*.3),0,45)","car.brkA=1;car.lk=.5;car.lkS=1"),("gravel","putCarT(Math.round(N*.3),HWI[Math.round(N*.3)]+4,32);GRS[1][car.idx]=1;PAV[1][car.idx]=2.4","car.spin=false;for(let k=-5;k<30;k++)GRV[(car.idx+k+N)%N]=1"),("spin","putCarT(Math.round(N*.5),0,30)","car.yaw=1.6")]
    await pg.evaluate("()=>__t.ev(`window.putCarT=(i,l,v)=>{car.idx=i;car.x=PX[i]-Math.sin(HD[i])*l;car.z=PZ[i]+Math.cos(HD[i])*l;car.h=HD[i];car.lat=l;car.v=v;car.yaw=0;camInit=false}`)")
    for k,(n,a,hold) in enumerate(cases):
        await pg.evaluate("a=>__t.ev(a)",a)
        r=await pg.evaluate("""h=>__t.ev(`(()=>{const v=car.v,dt=1/60;for(let f=0;f<55;f++){car.x+=Math.cos(car.h)*v*dt;car.z+=Math.sin(car.h)*v*dt;car.idx=near(car.x,car.z);if(f%2===0)camera.position.set(car.x-8*Math.cos(car.h),2.4,car.z-8*Math.sin(car.h));car.v=v;${h};tyreFx(dt)}camInit=false;return JSON.stringify([tsL.filter(q=>q>0).length,skI])})()`)""",hold) if False else await pg.evaluate("h=>__t.ev(`(()=>{const v=car.v,dt=1/60,l=car.lat||0;for(let f=0;f<55;f++){car.x+=Math.cos(car.h)*v*dt;car.z+=Math.sin(car.h)*v*dt;car.idx=(car.idx+(f%2&&v>20?Math.round(v*dt*2/DS):0))%N;camera.position.set(car.x-8*Math.cos(car.h),2.4,car.z-8*Math.sin(car.h));car.v=v;car.lat=l;`+h+`;tyreFx(dt)}camInit=false;return JSON.stringify([tsL.filter(q=>q>0).length,skI])})()`)",hold)
        await pg.evaluate("()=>__t.ev(`window.CAMFIX=[car.x+Math.cos(car.h-.55)*9,2.2,car.z+Math.sin(car.h-.55)*9,car.x-Math.cos(car.h)*3,.6,car.z-Math.sin(car.h)*3]`)");await pg.evaluate("()=>{window.TSC=.001;window.__FREEZE=false;window.__DRAW=true}");await pg.wait_for_timeout(600);await pg.evaluate("()=>{window.__FREEZE=true}")
        sheet.paste(Image.open(io.BytesIO(await pg.screenshot())),((k%2)*960,(k//2)*540));print(t,n,r)
    sheet.save(R+f'/shots/smoke_{t}.png');print(pg.errs[:3]);await pg.close()
run(main)
